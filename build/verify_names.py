# -*- coding: utf-8 -*-
"""1260 — מדידת הקבלה של שכבת השמות ושל נתיבי המדף הממתינים, בארכיון הבנוי, מול בנייה בלעדיהם על אותו קורפוס.

    python verify_names.py <ארכיון בנוי> <ארכיון בסיס — BLA_NAMES=1 BLA_PENDING=1> [<השוואה main.json> <השוואה pending.json>]

בשני הכיוונים (כלל 10):
 א. **מה נפתר** — רסיסי השם הישנים שנשארו במטען (צריך אפס), וצורות החדשות שנמצאו.
 ב. **מה נסוג** — כותר שנעלם · רשומה שהשתנה בה שדה שאינו שם/נתיב · מילה (אסימון) שנוספה או ירדה ואינה מוצהרת בטבלת הכללים ·
    סימן צבע שנשבר בשם · נתיב שהשתנה לכותר שאינו ברשימת ההעברות של #435.
"""
import collections
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import names_overlay as NO  # noqa: E402
import verify_1260 as V  # noqa: E402

MARKS = re.compile('[⁠-⁤‎‏]')
TOK = re.compile(r'[^\s\[\]]+')


def toks(s):
    return collections.Counter(TOK.findall(MARKS.sub('', s or '')))


def walk_items(o, path=''):
    """(נתיב, מחרוזת) לכל ערך מחרוזת, בלא מפתחות."""
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, list):
        for i, x in enumerate(o):
            yield from walk_items(x, path + '[%d]' % i)
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from walk_items(v, path + '/' + str(k))


def main():
    new, base = V.load(sys.argv[1])[2], V.load(sys.argv[2])[2]
    allowed_add = collections.Counter()
    allowed_drop = collections.Counter()
    for old, nw, who, why in NO.RULES:
        a, b = toks(old), toks(nw)
        for t in (b - a).elements():
            allowed_add[t] += 10 ** 6
        for t in (a - b).elements():
            allowed_drop[t] += 10 ** 6
    print('  ══ שכבת השמות ונתיבי המדף — מדידה בארכיון ══')
    # ── כותרים ──
    tn = {e['title']: e for e in new['entries']}
    tb = {e['title']: e for e in base['entries']}
    print('  כותרים: חדש %d · בסיס %d · נעלמו %d · נוספו %d' % (
        len(new['entries']), len(base['entries']), len(set(tb) - set(tn)), len(set(tn) - set(tb))))
    # ── רסיסים ישנים שנשארו ──
    left = collections.Counter()
    found = collections.Counter()
    for p, s in walk_items(new):
        plain = MARKS.sub('', s)
        for old, nw, who, why in NO.RULES:
            if old in plain:
                left[who] += plain.count(old)
            if nw in plain:
                found[who] += plain.count(nw)
    print('  רסיס ישן שנשאר במטען: %d %s' % (sum(left.values()), dict(left) if left else ''))
    print('  צורה חדשה במטען: %d ב-%d כללים' % (sum(found.values()), len(found)))
    # ── שדות ששונו ברשומות ──
    diff_fields = collections.Counter()
    bad_tok = collections.Counter()
    bad_ex = []
    for t, e in tn.items():
        b = tb.get(t)
        if b is None:
            continue
        for k in set(e) | set(b):
            if e.get(k) != b.get(k):
                diff_fields[k] += 1
                if k in ('author', 'definition', 'toc', 'parts', 'hg', 'sd', 'hafnaya'):
                    ta = toks(' '.join(x for _, x in walk_items(b.get(k))))
                    tb2 = toks(' '.join(x for _, x in walk_items(e.get(k))))
                    for tk, n in (tb2 - ta).items():
                        if allowed_add[tk] < n:
                            bad_tok['נוסף ' + tk] += 1
                            if len(bad_ex) < 8:
                                bad_ex.append((t, k, 'נוסף', tk))
                    for tk, n in (ta - tb2).items():
                        if allowed_drop[tk] < n:
                            bad_tok['ירד ' + tk] += 1
                            if len(bad_ex) < 8:
                                bad_ex.append((t, k, 'ירד', tk))
    print('  שדות ששונו ברשומות (מחוץ לכותר): %s' % dict(diff_fields.most_common()))
    print('  אסימונים שאינם מוצהרים: %d %s' % (sum(bad_tok.values()), bad_ex[:6] if bad_ex else ''))
    # ── נתיבים (pathIdx הוא 1-based אל pathTab; מיושר לפי סדר הרשומות) ──
    def paths(d):
        pt, pi = d.get('pathTab') or [], d.get('pathIdx') or []
        return {e['title']: (pt[pi[i] - 1] if i < len(pi) and pi[i] else None) for i, e in enumerate(d['entries'])}
    pn, pb = paths(new), paths(base)
    chg = [(t, pb[t], pn[t]) for t in pb if t in pn and pb[t] != pn[t]]
    print('  נתיב מדף ששונה: %d רשומות' % len(chg))
    for (a, b), n in collections.Counter((a, b) for _, a, b in chg).most_common(6):
        print('     %3d  %s ← %s' % (n, b, a))
    exp = set()
    if len(sys.argv) > 4:
        # הצפוי: כותרים שנתיב ה-categoryPath שלהם נבדל בין קובץ ההשוואה הממתין ל-main, ועוד ההעברות מנתיב קובץ
        mn = {r['title']: r['categoryPath'] for r in json.load(open(sys.argv[3], encoding='utf-8'))['rows'] if r.get('categoryPath')}
        pd = {r['title']: r['categoryPath'] for r in json.load(open(sys.argv[4], encoding='utf-8'))['rows'] if r.get('categoryPath')}
        exp = {t for t in pd if pd[t] != mn.get(t)}
        meta = os.path.join(os.path.dirname(sys.argv[4]), 'pending_meta.json')
        exp |= set((json.load(open(meta, encoding='utf-8')).get('moves') or {}).keys())
        got = {t for t, _, _ in chg}
        print('  צפוי לפי ההשוואה: %d כותרים · שונו בפועל: %d · צפוי ולא שונה: %s · שונה ולא צפוי: %s' % (
            len(exp), len(got), sorted(exp - got)[:8], sorted(got - exp)[:8]))
    bad_path = bool(exp) and bool({t for t, _, _ in chg} - exp)
    # ── סימני צבע בשם ──
    brk = 0
    for e in new['entries']:
        a = e.get('author') or ''
        if a.count(V.GO) != a.count(V.GC) or a.count(V.HO) != a.count(V.HC):
            brk += 1
    brk_b = sum(1 for e in base['entries'] if (e.get('author') or '').count(V.GO) != (e.get('author') or '').count(V.GC)
                or (e.get('author') or '').count(V.HO) != (e.get('author') or '').count(V.HC))
    print('  שורות מחבר עם סימן צבע לא מאוזן: חדש %d · בסיס %d' % (brk, brk_b))
    ok = not left and not bad_tok and not (set(tb) - set(tn)) and brk <= brk_b and not bad_path
    print('  ' + ('תקין' if ok else '** יש מה לבדוק **'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
