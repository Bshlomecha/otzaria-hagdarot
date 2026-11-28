# -*- coding: utf-8 -*-
"""1260 — מדידת הקבלה של שני הרבדים, בארכיון הבנוי (גדר 6ג·ב). מניינים בלבד; אין לשון הגדרות.

    python verify_1260.py <ארכיון בנוי> [<ארכיון בסיס — אותה בנייה בלא הרבדים: BLA_RABADIM=1>]

מה נמדד (בשני הכיוונים, כלל 10): מה נפתר — משפטי מחבר שנותרו בספרים, חלוניות; ומה נסוג — כותר שנעלם, מילה שנוספה לספר,
מילה שירדה ואינה בחלונית המחבר ואינה בשורת המחבר, סימן צבע שנשבר, תו בקרה.
"""
import base64
import collections
import gzip
import json
import os
import re
import sys
import zipfile

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import miyun as M  # noqa: E402

MARKS = re.compile('[⁠-⁤]')
BKR = re.compile('[' + ''.join(chr(c) for c in list(range(0, 9)) + [11, 12] + list(range(14, 32))) + ']')
GO, GC, HO, HC = chr(0x2062), chr(0x2063), chr(0x2061), chr(0x2064)


def load(p):
    z = zipfile.ZipFile(p)
    man = json.loads(z.read('manifest.json').decode('utf-8-sig'))
    h = z.read('index.html').decode('utf-8')
    m = re.search(r'window\.OTZ_HAGDAROT=(\{.*?\});</script>', h, re.S)
    if m:
        return man, h, json.loads(m.group(1))
    mz = re.search(r'window\.OTZ_Z=("[^"]*");', h)
    return man, h, json.loads(gzip.decompress(base64.b64decode(json.loads(mz.group(1)))).decode('utf-8'))


def toks(s):
    return collections.Counter(re.findall('[א-ת]+', MARKS.sub('', s or '')))


def walk(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, list):
        for x in o:
            yield from walk(x)
    elif isinstance(o, dict):
        for v in o.values():
            yield from walk(v)


def author_of(doc, e):
    a = e.get('author') or ''
    return re.sub(r'\s+', ' ', MARKS.sub('', a)).strip()


def main():
    arc = sys.argv[1]
    man, h, doc = load(arc)
    E = doc['entries']
    AS = doc.get('authorShelves') or []
    st = json.load(open(os.path.join(ROOT, 'גירסת ביקורת', 'חותם הגירסה.json'), encoding='utf-8'))
    print('גירסה במניפסט:', man['version'], '· בדף:', doc.get('version'), '· תיבות:', len(E), '· רשומות קורפוס:', doc.get('corpusRecords'))
    print('חותם הקורפוס בארכיון:', str(doc.get('corpusHash'))[:16], '· בחותם הגירסה:', st['גיבוב הקורפוס'][:16],
          '· שווים' if str(doc.get('corpusHash')) == st['גיבוב הקורפוס'] else '· ** נבדלים **')
    print('תווי בקרה במטען:', sum(len(BKR.findall(s)) for s in walk(doc)))
    http = [x for x in walk({'a': AS, 'e': [dict((k, v) for k, v in e.items() if k in ('definition', 'parts', 'fx', 'aq')) for e in E]}) if 'http' in x]
    print('כתובות מקוונות במטען החלוניות והכרטיסים:', len(http))
    bad_rows = 0
    for a in AS:
        for x in a.get('s') or []:
            if x[1] or (not x[2] and x[3] not in (0, 1)):
                bad_rows += 1
        for x in a.get('o') or []:
            if not isinstance(x[2], int) or x[2] <= 0:
                bad_rows += 1
        for x in a.get('bk') or []:
            if not isinstance(x[1], int) or x[1] <= 0:
                bad_rows += 1
    for e in E:
        for x in e.get('fx') or []:
            if not isinstance(x[1], int) or x[1] <= 0:
                bad_rows += 1
    print('חלוניות: עם מקורות', sum(1 for a in AS if a.get('s')), '· עם עובדות אוצר', sum(1 for a in AS if a.get('o')), '· עם קרדיט', sum(1 for a in AS if a.get('c')),
          '· עם ספרים', sum(1 for a in AS if a.get('bk')), '· תיבות עם fx', sum(1 for e in E if e.get('fx')), '· שורות מקור פגומות', bad_rows)
    # ── חלוניות ──
    bad_ad = sum(1 for e in E if e.get('ad') is not None and not (isinstance(e['ad'], int) and 0 <= e['ad'] < len(AS)))
    lay = [a for a in AS if a.get('l')]
    only = [a for a in AS if a.get('k')]
    unb = 0
    for a in lay:
        for ln in a['l'].split(chr(10)):
            if ln.count(GO) != ln.count(GC) or ln.count(HO) != ln.count(HC):
                unb += 1
    print('מדפי מחבר/חלוניות:', len(AS), '· עם רובד מחבר:', len(lay), '· חלוניות בלא מדף משלנו (k):', len(only),
          '· תיבות עם ad:', sum(1 for e in E if e.get('ad') is not None), '· ad שגוי:', bad_ad, '· פסקאות עם סימן שבור:', unb)
    # ── מה שנותר בספרים ──
    left = collections.Counter()
    for e in E:
        a = author_of(doc, e)
        if not a or 'אינו ידוע' in a:
            continue
        texts = [e.get('definition') or ''] + [x.get('d') or '' for x in (e.get('parts') or [])]
        for t in texts:
            if not t:
                continue
            for x in M.analyze({'definition': t, 'author': a, 'path': '', 'otzaria_book_id': 0}):
                if x['cls'] == 'מחבר':
                    s = x['text']
                    if s.startswith('«'):
                        left['מובאת מחבר שנותרה בספר' + (' (קטועה)' if s.count('«') != s.count('»') else '')] += 1
                    elif s.split()[0].rstrip(':,') in ('מרבותיו', 'מתלמידיו', 'רבותיו', 'תלמידיו', 'רבו', 'שימש', 'נולד', 'נפטר', 'נסתלק', 'המחבר'):
                        left['משפט מחבר מובהק שנותר בספר'] += 1
                    else:
                        left['משפט «מחבר» לא מובהק (נשאר בכוונה)'] += 1
    for k, v in sorted(left.items(), key=lambda z: -z[1]):
        print('  נותר:', v, k)
    # ── מול הבסיס ──
    if len(sys.argv) > 2:
        man0, h0, doc0 = load(sys.argv[2])
        E0 = {(e['title'], i): e for i, e in enumerate(E)}
        t1 = [e['title'] for e in E]
        t0 = [e['title'] for e in doc0['entries']]
        print('תיבות בבסיס:', len(t0), '· בחדש:', len(t1), '· כותרים שנעלמו:', len(set(t0) - set(t1)), '· שנוספו:', len(set(t1) - set(t0)))
        b0 = {}
        for e in doc0['entries']:
            b0.setdefault(e['title'], []).append(e)
        AS0 = doc0.get('authorShelves') or []
        changed = newword = marks = fxn = 0
        lost_author = lost_other = shelf_cov = 0
        examples = []
        CITE = collections.Counter({'נתינת': 9, 'הדורות': 9, 'הערה': 9, 'עמוד': 9, 'דורות': 9, 'הע': 9, 'עמ': 9,
                                    'רבותיו': 9, 'מרבותיו': 9, 'תלמידיו': 9, 'מתלמידיו': 9, 'רבו': 9})
        for e in E:
            cands = b0.get(e['title']) or []
            if len(cands) != 1:
                continue
            o = cands[0]
            texts_o = [o.get('definition') or ''] + [x.get('d') or '' for x in (o.get('parts') or [])]
            texts_n = [e.get('definition') or ''] + [x.get('d') or '' for x in (e.get('parts') or [])]
            if texts_o == texts_n:
                continue
            changed += 1
            a = author_of(doc, e)
            to, tn = toks(' '.join(texts_o)), toks(' '.join(texts_n))
            ad = e.get('ad')
            panel = collections.Counter()
            if isinstance(ad, int) and ad < len(AS):
                panel = toks((AS[ad].get('l') or '') + ' ' + (AS[ad].get('t') or ''))
            # מילה חדשה בספר: מותרת רק מה שבשורת המחבר (כינוי שבא במקום שם)
            extra = collections.Counter({w: c for w, c in (tn - to).items() if w not in toks(a)})
            if e.get('fx') and +extra:
                gtxt = ' '.join(re.findall(GO + '(.*?)' + GC, ' '.join(texts_n), re.S))
                gt = toks(gtxt)
                extra = collections.Counter({w: c for w, c in extra.items() if w not in gt})
                fxn += 1
            if +extra:
                newword += 1
                if len(examples) < 5:
                    examples.append(('מילה חדשה', e['title'], dict(list(extra.items())[:4])))
            new_joined = ' '.join(texts_n)
            for t in texts_o:
                if not t:
                    continue
                for x in M.analyze({'definition': t, 'author': a, 'path': '', 'otzaria_book_id': 0}):
                    sx = x['text']
                    if sx in new_joined:
                        continue
                    tw = toks(sx)
                    if x['cls'] == 'מחבר':
                        # הועבר: כל מילותיו (פרט למילות הציון) בחלונית המחבר או בנוסח המדף
                        miss = [w for w in tw if w not in panel and w not in CITE]
                        if len(miss) > 0.15 * max(1, len(tw)):
                            if isinstance(ad, int) and ad < len(AS) and (AS[ad].get('t') or '').strip():
                                shelf_cov += 1                      # מכוסה בנוסח המדף שלנו, בצורת כתיב אחרת
                            else:
                                lost_author += 1
                                if len(examples) < 10:
                                    examples.append(('משפט מחבר שאינו בחלונית', e['title'], miss[:4]))
                    else:
                        # שונה או קוצר: כל מילה שירדה — בשורת המחבר או בחלונית
                        miss = [w for w in tw if w not in tn and w not in toks(a) and w not in panel]
                        if miss and x['cls'] in ('ייחוס', 'מפוצל'):
                            lost_other += 1
                            if len(examples) < 10:
                                examples.append(('ירד בלא מקום', e['title'], miss[:4]))
            for t in texts_n:
                if t.count(GO) != t.count(GC) or t.count(HO) != t.count(HC):
                    marks += 1
                    print('   סימן צבע שבור:', e['title'], repr(t[:60]))
                    break
        print('תיבות שנוסחן נבדל מן הבסיס:', changed, '· עם עובדת 1255 (אפורה):', fxn, '· עם מילה חדשה בספר:', newword,
              '· משפטי מחבר שאינם בחלונית ואין מדף:', lost_author, '· ומכוסים במדף בכתיב אחר:', shelf_cov, '· ייחוס/פיצול שאבד בו דבר:', lost_other, '· סימן צבע שבור:', marks)
        for ex in examples:
            print('   ', ex[0], '·', ex[1], '·', ex[2])
        # תיבות שלא נגענו בהן — זהות
        same = sum(1 for e in E if len(b0.get(e['title']) or []) == 1 and
                   [(b0[e['title']][0].get('definition') or '')] == [(e.get('definition') or '')])
        print('תיבות שהגדרת הראש שלהן זהה לבסיס:', same)
        print('חלוניות בבסיס:', len(AS0), '· בחדש:', len(AS))


if __name__ == '__main__':
    main()
