# -*- coding: utf-8 -*-
# מדידה בארכיון הבנוי (כלל 23) לארבעה תיקוני 31.10 מול 0.11.3: מדפי מחבר משותפים · הרמח"ל ← הרשב"א · «דרך עץ חיים» · תקופות · כפל פנימי. מניינים וכותרים בלבד.
import base64, collections, gzip, io, json, re, sys, zipfile
sys.stdout.reconfigure(encoding='utf-8')
NIK = re.compile('[֑-ׇ]')
MK = re.compile('[⁠-⁤]')
nq = lambda s: re.sub(r'\s+', ' ', NIK.sub('', MK.sub('', str(s or ''))).replace('״', '"').replace('׳', "'")).strip()


def load(p):
    z = zipfile.ZipFile(p)
    h = z.read('index.html').decode('utf-8')
    mz = re.search(r'window\.OTZ_Z=("[^"]*");', h)
    return json.loads(gzip.decompress(base64.b64decode(json.loads(mz.group(1)))).decode('utf-8'))


new = load(sys.argv[1])
old = json.load(io.open(sys.argv[2], encoding='utf-8'))
E, A = new['entries'], new['authorShelves']
print('רשומות', len(E), '(0.11.3:', len(old['entries']), ') · מדפי מחבר', len(A), '(', len(old['authorShelves']), ')')
by = collections.defaultdict(set)
for e in E:
    if e.get('ad') is not None:
        by[int(e['ad'])].add(e.get('auKey'))
by0 = collections.defaultdict(set)
for e in old['entries']:
    if e.get('ad') is not None:
        by0[int(e['ad'])].add(e.get('auKey'))
print('מדפי מחבר המשותפים למחברים שונים:', sum(1 for v in by.values() if len(v) > 1), '(0.11.3:', sum(1 for v in by0.values() if len(v) > 1), ')')
for nm in ('הרמח"ל', 'הרשב"א', 'מרן הבית יוסף', 'אור החיים'):
    ads = collections.Counter(A[int(e['ad'])]['n'] for e in E if e.get('ad') is not None and nm in nq(e.get('author')))
    print('  ישויות «%s» ← מדפים:' % nm, dict(ads))
# מדף ללא כפל מחברים: מדף הרשב"א אינו נושא «pr» של הרמח"ל
for a in A:
    if nq(a['n']) == 'רבנו הרשב"א':
        print('  «pr» במדף רבנו הרשב"א — כותרות:', [(p.get('i'), p.get('n')) for p in (a.get('pr') or [])][:6])
for e in E:
    if e['title'] == 'דרך עץ חיים (רמח"ל)':
        print('«דרך עץ חיים (רמח"ל)» — הגדרה', len(e.get('definition') or ''), 'תווים')
for e in E:
    a = nq(e.get('author'))
    if any(x in a for x in ('אמנון ממגנצא', 'משה הדרשן', 'חננאל סקילי')):
        print('  תקופה', e.get('period'), '|', e['title'][:28], '|', a[:30])
print('דיוויס בשורת מחבר:', sum(1 for e in E if 'דיוויס' in nq(e.get('author'))))
# כותרים כפולים: השוואה לפי כותר ומספר הופעתו (מילון לפי כותר בלבד מערבב בין כפילים — «20 ראשים שחורים שונים» כוזבים)
_seen_o, _seen_n = collections.defaultdict(list), collections.Counter()
for e in old['entries']:
    _seen_o[e['title']].append(e)
O, ch, _pairs = {}, [], []
for e in E:
    k = _seen_n[e['title']]
    _seen_n[e['title']] += 1
    if k < len(_seen_o[e['title']]):
        o = _seen_o[e['title']][k]
        _pairs.append((o, e))
        O[(e['title'], k)] = o
        if e.get('definition') != o.get('definition'):
            ch.append((e['title'], k))
g0 = sum(len(re.findall('[⁡⁢]', e.get('definition') or '')) for e in old['entries'])
g1 = sum(len(re.findall('[⁡⁢]', e.get('definition') or '')) for e in E)
print('מקטעי אפור/חום בכל התוסף:', g0, '←', g1, '| הגדרות ששונו מול 0.11.3:', len(ch))
bad = 0
_new_by = {}
for e in E:
    _new_by.setdefault(e['title'], []).append(e)
for t, k in ch:
    a = re.split('[⁡⁢]', O[(t, k)].get('definition') or '')[0]
    b = re.split('[⁡⁢]', _new_by[t][k].get('definition') or '')[0]
    if t != 'דרך עץ חיים (רמח"ל)' and nq(a) != nq(b):
        bad += 1
print('הראש השחור שונה בהגדרות ששונו (אמור 0, מלבד דרך עץ חיים):', bad)
for e in E:
    if e['title'] == 'אבן עזרא':
        d = e.get('definition') or ''
        print('«אבן עזרא»: אורך', len(d), '| מקטעי אפור:', len(re.findall('[⁡⁢]', d)), '| hkV:', e.get('hk') or new.get('hkV'))
print('«»» בטקסט המוצג — לא נבדק כאן')
