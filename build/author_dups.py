# -*- coding: utf-8 -*-
"""מחבר אחד בשתי צורות — מציאה בוודאות, ואיחוד (31.10). הבעלים: «קודם למצוא את כל השמות של מחבר אחד בשתי צורות, או חיבור אחד בשתי צורות [בוודאות שהם אחד,
לא לטעות ברבי יוסף דב סולובייציק — שם הם שני מחברים שונים]. ולאחד אותם.»

**הקלט:** המטען הבנוי של התוסף (`doc_*.json`, מפרוס ארכיון הבדיקה) — **כל שורות המחבר המוצגות**, ולא רק של הקורפוס (שורות מן הספרייה שאינן אצלנו נכנסות מן המסד).
**המפתח — מסודר, ולא כמות תיבות:** רצף התיבות (במפתח ההגייה `hagaya.key`) בלא ברכה, תואר פותח, סוגריים; **סימן «ב"ר/בן» נשמר ברצף** — ולפיכך
«אליקים ב"ר יצחק» ו«יצחק ב"ר אליקים» הם שני אנשים (אב ובן; לא מתאחדים).
**ודאי** — אותו רצף · כינויים זהים או אצל אחד אין · שנים: שוות בשתי הצורות (סטייה עד שנתיים), ואם חסרות — תקופה זהה ושם בן שלוש תיבות לפחות (או כינוי).
**חסר שם האב** — הרצף של אחת הצורות = הצורה השנייה בלי «ב"ר X»: ודאי **רק בשנים שוות**; אחרת ספק.
**ספק** — תקופה שונה (ייתכן שגיאת תקופה בקורפוס) · שנים חסרות והשם קצר. **נפסל** — שנים שונות · כינויים שונים · אותו רצף כשהאב והבן מתחלפים."""
import collections, io, json, os, re, sys
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass
ROOT = 'C:/Users/משתמש/Downloads/ניסוחים לאוצריא/'
sys.path.insert(0, ROOT + 'pipeline')
import hagaya as HG  # noqa: E402
import hyear  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
NIK = re.compile('[\u0591-\u05c7]')
MK = re.compile('[\u2060-\u2064\u200e\u200f]')
BLESS = re.compile(r'(?<![א-ת])(זצ"ל|ז"ל|הי"ד|שליט"א|זצוק"ל|זי"ע|ע"ה|נ"ע|נר"ו|יבדל"א)(?![א-ת])')
TITLE = {'רבי', 'רבנו', 'רב', 'הרב', 'הגאון', 'מרן', 'החסיד', 'הצדיק', 'האדמו"ר', 'אדמו"ר', 'הרה"ג'}
BAR = {'ב"ר', 'בן', 'בר', 'ברבי'}
PERIODS = ['תקופת חז"ל', 'תקופת הגאונים', 'תקופת האחרונים', 'מחברי זמננו', 'תקופת הראשונים']


def clean(a):
    a = MK.sub('', NIK.sub('', str(a or ''))).replace('״', '"').replace('׳', "'")
    return re.sub(r'\s+', ' ', a).strip()


LIVING = re.compile(r'שליט"א|יבדל"א|נר"ו')
DEAD = re.compile(r'(?<![א-ת])(זצ"ל|ז"ל|הי"ד|זצוק"ל|זי"ע|ע"ה|נ"ע)(?![א-ת])')


def vital(a):
    c = clean(a)
    return 'חי' if LIVING.search(c) else ('נפטר' if DEAD.search(c) else '')


def _seq(c):
    c = BLESS.sub(' ', c)
    seq = []
    for t in [t for t in re.split(r'[\s,]+', c) if t]:
        if t in TITLE:
            continue
        if t in BAR:
            seq.append('|')
            continue
        t2 = re.sub(r'[^א-ת]', '', re.sub(r'^ב"ר', '', t))
        if len(t2) >= 2:
            seq.append(HG.key(t2))
    return tuple(seq)


def parse(a, alt=False):
    """alt — רצף חלופי: תוכן הסוגריים המרובעים במקומו (למשל «הרב [שמריהו יוסף] חיים» ← «שמריהו יוסף חיים»)."""
    c = clean(a)
    nick = frozenset(re.sub(r'^ה', '', re.sub(r'[^א-ת"\' ]', '', n)).strip() for n in re.findall(r'\[([^\]]*)\]', c))
    if alt:
        return _seq(re.sub(r'\[([^\]]*)\]', r' \1 ', re.sub(r'\([^)]*\)', ' ', c))), nick
    return _seq(re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', c)), nick


def years_of(s):
    if not s:
        return None
    try:
        ys = [v for v in hyear.years(str(s)) if v]
    except Exception:
        return None
    return (min(ys), max(ys)) if ys else None


def father_less(seq):
    """רצף בלא «ב"ר X» — ← (רצף, האם הוסר). האב: התיבה (או התיבות) שאחרי «|», בלא תיבת המשפחה האחרונה."""
    if '|' not in seq:
        return seq, False
    i = seq.index('|')
    after = seq[i + 1:]
    if len(after) < 2:
        return seq[:i], True
    return seq[:i] + (after[-1],), True


def run(docpath, out_json=None):
    d = json.load(io.open(docpath, encoding='utf-8'))
    E, T = d['entries'], d['tabs']
    forms = {}
    for e in E:
        a = clean(e.get('author'))
        if not a or 'אינו ידוע' in a or 'לא נודע' in a:
            continue
        f = forms.setdefault(a, {'n': 0, 'years': collections.Counter(), 'per': collections.Counter(), 'raw': collections.Counter(), 'titles': [], 'auKey': set()})
        f['n'] += 1
        f['raw'][e.get('author')] += 1
        if e.get('years') not in (None, '') and str(e['years']).isdigit():
            f['years'][T['years'][int(e['years']) - 1]] += 1
        f['per'][e.get('period')] += 1
        f['auKey'].add(e.get('auKey'))
        if len(f['titles']) < 3:
            f['titles'].append(e['title'])
    info = {}
    for a, f in forms.items():
        seq, nick = parse(a)
        info[a] = {'seq': seq, 'nick': nick, 'yrs': years_of(next(iter(f['years']), None)), 'per': f['per'].most_common(1)[0][0], 'n': f['n'], 'f': f}
    print('שורות מחבר שונות (בלא סימנים):', len(forms))
    bykey = collections.defaultdict(set)
    for a, i in info.items():
        i['alt'] = parse(a, alt=True)[0]
        for key in {i['seq'], i['alt']}:
            if len([t for t in key if t != '|']) >= 2:
                bykey[key].add(a)
    pairs, seen = [], set()
    for seq, v in bykey.items():
        v = sorted(v)
        for x in range(len(v)):
            for y in range(x + 1, len(v)):
                if (v[x], v[y]) not in seen:
                    seen.add((v[x], v[y]))
                    pairs.append((v[x], v[y], 'אותו רצף'))
    # חסר שם האב
    nf = collections.defaultdict(list)
    for a, i in info.items():
        s, rem = father_less(i['seq'])
        if len(s) >= 2:
            nf[s].append((a, rem))
    for s, v in nf.items():
        with_f = [a for a, r in v if r]
        without = [a for a, r in v if not r]
        for a in without:
            for b in with_f:
                if info[a]['seq'] != info[b]['seq']:
                    pairs.append((a, b, 'חסר שם האב'))
    # כינוי בלבד («המאירי») ← הצורה המלאה שהכינוי בסוגריים שלה — רק כשהכינוי מזהה אדם אחד בלבד בכל המטען
    nickmap = collections.defaultdict(set)
    for a in info:
        for n in re.findall(r'\[([^\]]*)\]', a):
            k = re.sub(r'^ה', '', re.sub(r'[^א-ת"\']', '', n)).strip()
            if k:
                nickmap[k].add(a)
    for a in info:
        core = BLESS.sub(' ', re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', a))
        k = re.sub(r'^ה', '', re.sub(r'[^א-ת"\']', '', ' '.join(t for t in re.split(r'[\s,]+', core) if t and t not in TITLE))).strip()
        if '[' not in a and k in nickmap and len({info[x]['seq'] for x in nickmap[k]}) == 1:
            for full in nickmap[k]:
                pairs.append((a, full, 'כינוי בלבד'))
    res = {'ודאי': [], 'ספק': [], 'נפסל': []}
    for a, b, kind in pairs:
        A, B = info[a], info[b]
        why = []
        verdict = 'ודאי'
        if kind == 'כינוי בלבד':
            v2 = 'ודאי' if not (A['per'] and B['per'] and A['per'] != B['per']) else 'ספק'
            res[v2].append({'kind': kind, 'why': 'הכינוי מזהה אדם אחד בכל המטען' + ('' if v2 == 'ודאי' else '; תקופה שונה'), 'a': a, 'b': b, 'na': A['n'], 'nb': B['n'], 'ya': '', 'yb': next(iter(forms[b]['years']), ''),
                            'ta': forms[a]['titles'], 'tb': forms[b]['titles'], 'ka': sorted(map(str, forms[a]['auKey'])), 'kb': sorted(map(str, forms[b]['auKey']))})
            continue
        if A['nick'] and B['nick'] and A['nick'] != B['nick']:
            verdict, why = 'נפסל', ['כינויים שונים']
        ya, yb = A['yrs'], B['yrs']
        if verdict == 'ודאי' and ya and yb:
            dm = max(abs(ya[0] - yb[0]), abs(ya[1] - yb[1]))
            if dm > 5:
                verdict, why = 'נפסל', ['שנות מחבר שונות']
            elif dm > 2:
                verdict, why = 'ספק', ['שנים קרובות אך לא שוות (%d שנים)' % dm]
            else:
                why = ['שנים שוות']
        if verdict == 'ודאי' and vital(a) and vital(b) and vital(a) != vital(b):
            verdict, why = 'ספק', ['ברכה שונה: חי / נפטר']
        # תקופה חסרה בצורה אחת (שורה מן הספרייה) — אינה סתירה; תקופה שונה בשתיהן — סתירה
        if verdict == 'ודאי' and A['per'] and B['per'] and A['per'] != B['per']:
            verdict, why = 'ספק', ['תקופה שונה: %s / %s' % (PERIODS[A['per'] - 1], PERIODS[B['per'] - 1])]
        if verdict == 'ודאי' and not (ya and yb):
            ntok = len([t for t in A['seq'] if t != '|'])
            if kind == 'חסר שם האב':
                verdict, why = 'ספק', ['חסר שם האב ושנים חסרות']
            elif '|' in A['seq'] and (ntok >= 3 or A['nick'] or B['nick']):
                why = ['שנים חסרות; אין סתירת תקופה, ושלוש תיבות (או כינוי) ושם אב']
            else:
                verdict, why = 'ספק', ['שם בן שתי תיבות ושנים חסרות']
        if verdict == 'ודאי' and kind == 'חסר שם האב' and not (ya and yb):
            verdict = 'ספק'
        res[verdict].append({'kind': kind, 'why': '; '.join(why), 'a': a, 'b': b, 'na': A['n'], 'nb': B['n'], 'ya': next(iter(forms[a]['years']), ''), 'yb': next(iter(forms[b]['years']), ''),
                             'ta': forms[a]['titles'], 'tb': forms[b]['titles'], 'ka': sorted(map(str, forms[a]['auKey'])), 'kb': sorted(map(str, forms[b]['auKey']))})
    for c, l in res.items():
        print('  %-5s %3d זוגות' % (c, len(l)))
    # אב ובן שהתחלפו — נפסל מפורש (אותו מפתח בלא סדר, רצף שונה)
    unordered = collections.defaultdict(list)
    for a, i in info.items():
        k = tuple(sorted(i['seq']))
        if len([t for t in k if t != '|']) >= 3:
            unordered[k].append(a)
    def _roles(seq):
        if '|' not in seq:
            return None
        i = seq.index('|')
        return frozenset(seq[:i]), frozenset(seq[i + 1:])
    sw, moved = [], []
    for v in unordered.values():
        for x in range(len(v)):
            for y in range(x + 1, len(v)):
                a, b = v[x], v[y]
                if info[a]['seq'] == info[b]['seq']:
                    continue
                ra, rb = _roles(info[a]['seq']), _roles(info[b]['seq'])
                # אב ובן: השמות שלפני הסימן «ב"ר» אצל זה — אצל זה אחריו, ולהפך, ואין שם פרטי משותף לשניהם
                if ra and rb and not (ra[0] & rb[0]) and ra[0] <= rb[1] and rb[0] <= ra[1]:
                    sw.append((a, b))
                else:
                    moved.append((a, b))
    res['נפסל'] += [{'kind': 'אב ובן שהתחלפו (אותן תיבות, סדר אחר)', 'why': 'שני אנשים', 'a': a, 'b': b, 'na': info[a]['n'], 'nb': info[b]['n'], 'ya': '', 'yb': '', 'ta': forms[a]['titles'], 'tb': forms[b]['titles'], 'ka': [], 'kb': []} for a, b in sw]
    res['ספק'] += [{'kind': 'תיבה במקום אחר (ליב/לייב…)', 'why': 'אותן תיבות בסדר אחר; לא אב ובן שהתחלפו — ייתכן שם פרטי בשני חלקיו', 'a': a, 'b': b, 'na': info[a]['n'], 'nb': info[b]['n'], 'ya': '', 'yb': '', 'ta': forms[a]['titles'], 'tb': forms[b]['titles'], 'ka': [], 'kb': []} for a, b in moved]
    print('  אב ובן שהתחלפו (נפסל):', len(sw), '· תיבה במקום אחר (ספק):', len(moved))
    out = out_json or os.path.join(HERE, '_author_dups.json')
    json.dump(res, io.open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    LAST['info'], LAST['forms'] = info, forms
    return res


LAST = {}


if __name__ == '__main__':
    r = run(sys.argv[1] if len(sys.argv) > 1 else 'C:/Users/משתמש/AppData/Local/Temp/doc_t31f.json')
    for c in ('ודאי', 'ספק', 'נפסל'):
        print('##', c)
        for g in r[c]:
            print('  [%s] %s | %s (%d, %s) ⟷ %s (%d, %s)' % (g['kind'], g['why'], g['a'][:44], g['na'], g['ya'], g['b'][:44], g['nb'], g['yb']))
