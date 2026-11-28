# -*- coding: utf-8 -*-
"""ייצוא «מחבר אחד בשתי צורות» (31.10): גליון לבעלים + `names_unify.json` לתוסף. ברירת הצורה העיקרית — כלל 474: הנושאת כינוי · הנושאת ברכה · בעלת שנים · השכיחה · הארוכה."""
import io, json, os, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = 'C:/Users/משתמש/Downloads/ניסוחים לאוצריא/'
sys.path.insert(0, ROOT + 'pipeline')
sys.path.insert(0, HERE)
import author_dups as AD
import sheets as SH
import openpyxl
from openpyxl.styles import Font, PatternFill
doc = sys.argv[1] if len(sys.argv) > 1 else 'C:/Users/משתמש/AppData/Local/Temp/doc_t31f.json'
res = AD.run(doc)
info, forms = AD.LAST['info'], AD.LAST['forms']


def score(a):
    i, f = info[a], forms[a]
    return (bool(i['nick']), bool(AD.BLESS.search(AD.clean(a)) is None and False) or bool(re.search(r'זצ"ל|ז"ל|שליט"א|הי"ד', a)), bool(f['years']), i['n'], len(a))


# רכיבי קשירות של זוגות «ודאי» → צורה עיקרית אחת לכל רכיב
par = {}
def find(x):
    while par.setdefault(x, x) != x:
        par[x] = par[par[x]]
        x = par[x]
    return x
for g in res['ודאי']:
    par[find(g['a'])] = find(g['b'])
comp = collections.defaultdict(list)
for x in list(par):
    comp[find(x)].append(x)
unify, rows_ok = [], []
for r, mem in comp.items():
    mem.sort(key=score, reverse=True)
    canon = mem[0]
    for a in mem[1:]:
        unify.append({'from': a, 'to': canon, 'records_from': info[a]['n'], 'records_to': info[canon]['n']})
        why = next((g['why'] for g in res['ודאי'] if {g['a'], g['b']} & {a, canon}), '')
        rows_ok.append([a, canon, info[a]['n'], info[canon]['n'], why])
json.dump({'הערה': 'צורה ← הצורה העיקרית; ללא סימני צבע (הצורה המוצגת נשלפת בשעת הבנייה); ודאי בלבד', 'unify': unify}, io.open(HERE + '/names_unify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('נכתב names_unify.json —', len(unify), 'צורות יאוחדו')
wb = openpyxl.Workbook()
def sheet(title, header, rows, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = title[:31]
    ws.append(header)
    for r in rows:
        ws.append(r)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill('solid', fgColor='E8DCC0')
    ws.sheet_view.rightToLeft = True
    SH.rtl(ws)
    return ws
sheet('ודאי — לאיחוד (%d)' % len(rows_ok), ['הצורה שתאוחד', 'הצורה העיקרית', 'ספרים בצורה', 'ספרים בעיקרית', 'הראיה'], rows_ok, True)
sheet('ספק — להכרעתך (%d)' % len(res['ספק']), ['צורה א', 'צורה ב', 'ספרים בא', 'ספרים בב', 'שנים א', 'שנים ב', 'מה הספק', 'סוג'],
      [[g['a'], g['b'], g['na'], g['nb'], g['ya'], g['yb'], g['why'], g['kind']] for g in res['ספק']])
sheet('נפסל — אנשים שונים (%d)' % len(res['נפסל']), ['צורה א', 'צורה ב', 'ספרים בא', 'ספרים בב', 'שנים א', 'שנים ב', 'למה', 'סוג'],
      [[g['a'], g['b'], g['na'], g['nb'], g['ya'], g['yb'], g['why'], g['kind']] for g in res['נפסל']])
# ── חיבור אחד בשתי צורות (כותר) — מפתח קפדני: ללא ניקוד/מירכאות, בלא «ספר» פותח, «שות»=«שו"ת»; **בלא מפתח ההגייה** (מילה ← מעילה, שבועות ← שבת)
d = json.load(io.open(doc, encoding='utf-8'))
E = d['entries']
NIK = re.compile('[֑-ׇ]')
MKS = re.compile('[⁠-⁤]')
def tkey(t):
    t = MKS.sub('', NIK.sub('', str(t or ''))).replace('״', '"').replace('׳', "'")
    t = re.sub(r'(?<![א-ת])שות(?![א-ת])|(?<![א-ת])שו"ת(?![א-ת])', 'שות', t)
    t = re.sub(r'^ספר ', '', t.strip())
    return tuple(w for w in (re.sub(r'[^א-ת]', '', x) for x in re.split(r'[\s\-־:;,.()\[\]]+', t)) if w)
by = collections.defaultdict(list)
for i, e in enumerate(E):
    by[tkey(e['title'])].append(i)
brow = []
for k, v in by.items():
    if len(v) < 2 or not k:
        continue
    for x in range(len(v)):
        for y in range(x + 1, len(v)):
            a, b = E[v[x]], E[v[y]]
            sa = AD.parse(a.get('author'))[0] if a.get('author') else None
            sb = AD.parse(b.get('author'))[0] if b.get('author') else None
            if sa and sb and sa != sb:
                continue
            same_title = a['title'] == b['title']
            if same_title:
                kind, ver = 'כותר זהה, מחבר זהה — כפילות או שני כרכים', 'ספק'
            elif sa and sb:
                kind, ver = 'צורת כותר (ספר · מירכאות · שו"ת), מחבר זהה', 'ודאי'
            else:
                kind, ver = 'צורת כותר, מחבר חסר באחד', 'ספק'
            brow.append([a['title'], b['title'], AD.clean(a.get('author'))[:46], AD.clean(b.get('author'))[:46], kind, ver])
brow.sort(key=lambda r: (r[5] != 'ודאי', r[4]))
sheet('חיבורים בשתי צורות (%d)' % len(brow), ['כותר א', 'כותר ב', 'מחבר א', 'מחבר ב', 'מה הדמיון', 'וודאות'], brow)
print('חיבורים בשתי צורות:', len(brow), '· ודאי:', sum(1 for r in brow if r[5] == 'ודאי'))
SH.style(wb)
for ws in wb.worksheets:
    SH.fit(ws)
out = ROOT + 'גירסת ביקורת/מחבר אחד בשתי צורות — לאיחוד (31.10).xlsx'
wb.save(out)
print('נכתב:', out)
