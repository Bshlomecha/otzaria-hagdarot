# -*- coding: utf-8 -*-
"""1352 — קבלת ארבעת המדפים (משנה · תלמוד בבלי · תלמוד ירושלמי · תוספתא) בארכיון הבנוי, מול שכבת המדפים `data/1008` ומול ארכיון הבסיס.
מניינים ואותיות בלבד; הנוסחים הם נוסח הבעלים והקורפוס שלנו, ואינם ספריא.

    python verify_1352.py <ארכיון בנוי> <ארכיון בסיס>

מה נמדד (בשני הכיוונים, כלל 10): (א) נוסח המדף שבארכיון זהה לשכבה; (ב) ציטוט הרמב"ם כלשונו וברצף, והציון מחוץ למירכאות; (ג) אפס «» בנוסח המדף;
(ד) מה השתנה בכלל המדפים מול הבסיס; (ה) מניינים: רשומות · hk · aq · חלוניות מחבר; (ו) «הדפוס שבידינו» בעגולים או במרובעים."""
import collections
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import verify_1260 as V  # noqa: E402

MARKS = re.compile('[⁡-⁤]')
KEYS = ('משנה', 'תלמוד בבלי', 'תלמוד ירושלמי', 'תוספתא')


def clean(s):
    return re.sub(r'\s+', ' ', MARKS.sub('', s or '')).strip()


def count_all(doc, pat):
    n = 0
    for s in V.walk(doc):
        n += len(re.findall(pat, s))
    return n


def main():
    new_p, base_p = sys.argv[1], sys.argv[2]
    mn, hn, dn = V.load(new_p)
    mb, hb, db = V.load(base_p)
    layer = json.load(io.open(os.path.join(ROOT, 'data', '1008_madafim_muasharot.json'), encoding='utf-8'))
    print('חדש: גרסה %s · חותם %s · %d רשומות | בסיס: גרסה %s · חותם %s · %d רשומות' % (
        mn.get('version'), str(dn.get('corpusHash'))[:12], len(dn.get('entries', [])), mb.get('version'), str(db.get('corpusHash'))[:12], len(db.get('entries', []))))
    md_n, md_b = dn.get('madafDef') or {}, db.get('madafDef') or {}
    bad = 0
    print('— ארבעת המדפים:')
    for k in KEYS:
        want = layer[k]
        vn, vb = md_n.get(k) or {}, md_b.get(k) or {}
        t_ok = clean(vn.get('text')) == clean(want.get('text'))
        s_ok = clean(vn.get('short')) == clean(want.get('short'))
        chg = clean(vn.get('text')) != clean(vb.get('text'))
        quote = re.findall(r'"([^"]{20,}?)"\s*\(([^)]*)\)', want.get('text', ''))
        q_ok = all(('"' + q + '" (' + src + ')') in clean(vn.get('text')) for q, src in quote)
        guil = len(re.findall('[«»]', (vn.get('text') or '') + (vn.get('short') or '')))
        grey = len(MARKS.findall((vn.get('text') or '') + (vn.get('short') or '')))
        aq_n, aq_b = len(vn.get('aq') or []), len(vb.get('aq') or [])
        pr_n, pr_b = len(vn.get('pr') or []), len(vb.get('pr') or [])
        print('  %-14s | ארוך זהה לשכבה: %-5s | קצר זהה: %-5s | השתנה מול הבסיס: %-5s | ציטוטי רמב"ם ברצף עם ציון בחוץ: %d/%d %-5s | «»: %d | סימני צבע: %d | aq %d←%d | pr %d←%d' % (
            k, t_ok, s_ok, chg, sum(1 for q, src in quote if ('"' + q + '" (' + src + ')') in clean(vn.get('text'))), len(quote), q_ok, guil, grey, aq_n, aq_b, pr_n, pr_b))
        bad += (not t_ok) + (not s_ok) + (not q_ok) + guil
    print('— כלל המדפים: %d מפתחות חדש מול %d בסיס' % (len(md_n), len(md_b)))
    diff = [k for k in md_n if k in md_b and clean((md_n[k] or {}).get('text')) != clean((md_b[k] or {}).get('text'))]
    only_n = [k for k in md_n if k not in md_b]
    only_b = [k for k in md_b if k not in md_n]
    print('  נוסח שהשתנה: %d | מפתח חדש: %d | מפתח שנעלם: %d' % (len(diff), len(only_n), len(only_b)))
    print('  המשתנים:', ' · '.join(sorted(diff)[:20]), '…' if len(diff) > 20 else '')
    ntext_b = sum(1 for k, v in md_b.items() if (v or {}).get('text'))
    ntext_n = sum(1 for k, v in md_n.items() if (v or {}).get('text'))
    print('  מדפים עם נוסח: %d ← %d' % (ntext_b, ntext_n))
    print('— מניינים (חדש ← בסיס):')

    def tot(doc, fld):
        return sum(1 for e in doc.get('entries', []) if e.get(fld))
    for fld in ('aq', 'hk', 'pr', 'ln', 'oz'):
        print('  רשומות עם %-3s %d ← %d' % (fld, tot(dn, fld), tot(db, fld)))
    print('  חלוניות מחבר: %d ← %d' % (len(dn.get('authorShelves') or {}), len(db.get('authorShelves') or {})))
    print('— «הדפוס שבידינו»: עגולים %d ← %d | מרובעים %d ← %d' % (
        count_all(dn, r'\(הדפוס שבידינו'), count_all(db, r'\(הדפוס שבידינו'), count_all(dn, r'\[הדפוס שבידינו'), count_all(db, r'\[הדפוס שבידינו')))
    print('— סימנים: «» במטען %d ← %d (הסימן הפנימי נשאר; ההמרה בשעת ההצגה) | תווי בקרה %d ← %d' % (
        count_all(dn, '[«»]'), count_all(db, '[«»]'), count_all(dn, V.BKR.pattern), count_all(db, V.BKR.pattern)))
    print('חריגות בארבעת המדפים:', bad)


if __name__ == '__main__':
    main()
