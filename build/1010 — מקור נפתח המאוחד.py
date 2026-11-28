# -*- coding: utf-8 -*-
"""«מקור נפתח» המאוחד — שלוש הגירסאות בתוסף אחד, ומול הספרייה של היום. ופריט 1010.

## בלשון הבעלים, ט' באוקטובר 2026

«יש למזג את שלושת הגירסאות, בצורה זהירה. יופיע בשחור כל מה שאומת ואושר. באפור כל מה
שנראה נכון, והנוסח שבו תקין. ובחום בהיר — מה שצריך עיון. כמובן — אין להכניס שום דבר
פסול ובלתי ראוי. גם אין להכניס כל דבר שברור שהוא שגוי. את כל אלה יש להוציא לגליון
מסודר, מחולק וממודר מה דרגת הבעיה, מה מקור המידע, ומה הסימוכין לדחייה.»

ובתיקונו: «אל תסקור את הרשומות רק לפי מצבן בתוספים. הרי כל הספרייה התחדשה בימים
האחרונים לבלי הכר. וגם הנתונים שלנו התעדכנו והוגהו נוסחו. צריך מערכה רוחבית מקיפה.»

## המקורות — והם של היום

| המקור | ומה ממנו |
| ---: | ---: |
| `data/records_final.json` | הנוסח, המחבר, הנתיב — מה שהוכרע והוגה |
| `data/triage_state.json` | מצב ההגהה לכל כותר (8 באוקטובר) |
| `גירסת ביקורת/גירסה 0.4.json` | השכבה (`tier` 0.3 / 0.4), מתצלום 239 |
| `172` · `quote_verdicts()` | פסקי המובאות |
| `data/1010_hashvaat_176.json` | ההשוואה מול ספרייה 176 (החלון הראשי) |
| `ForDB/sefaria_metadata_changes.csv` ב-`_ol` | הנוסח שבספרייה 176, לספרים שאינם אצלנו |

**ואינם מקור עוד:** `tekken_bilti_mevorar.json` (22 בספטמבר) ונוסחי אלול (6 באוקטובר).

## הדרגות

| הדרגה | ומה בה |
| ---: | ---: |
| **שחור** | שכבה 0.3 — שהוכרעה ואומתה; והאפור שבתוכה נשאר אפור |
| **אפור** | שכבה 0.4 — «טרם הוכרע, וסביר»; ו-260 מכבד את האפור המלא |
| **חום — ובאזהרה** | «טעון הגהה» — וכהכרעת 825: הנוסח נמסר, ואזהרה בחום |
| **חום בהיר** | מה שאינו בשום שכבה ואינו נגרע · וספרי 176 שאינם אצלנו (בלא שורת מחבר) |
| **יוצא לגליון** | אינו לבית המדרש · ייחוס שגוי · הגדרה של חיבור אחר · מובאה שאינה כמקורה · מוסגר |

**והנתיב — מן הספרייה 176**, שהעץ בתוסף יהיה העץ שהלומד רואה באוצריא; ומה שאינו
ב-176 — נתיבו שבקורפוס. **והקורפוס אינו משתנה** — זו הצגה, בשעת הבנייה.

## הדרך — ובלא נגיעה ב-`pipeline/`

הבסיס הוא 260 במסלול 0.4. האורז מפנה אותו אל קובץ גירסה מאוחד שבתיקיית עבודה, ומחליף
בזמן ריצה: `musgar` (507 בלבד) · `_triage` (מוסגר שאינו 507 — «ההגדרה מוסגרת») ·
`grey_spans` (חום · הגדרה ריקה) · `refresh` (הנתיב מ-176) · `freshness` (ההבדל המכוון
מסומן «נגזר» בעותק שהמדידה קוראת).

    python "גירסת ביקורת/1010 — מקור נפתח המאוחד.py"            # מסווג, כותב את הגליון, ומודד
    python "גירסת ביקורת/1010 — מקור נפתח המאוחד.py" --apply    # ואורז — אל «חבילת המאוחד»

**ההשבה:** האורז כותב אל תיקיית העבודה, אל «חבילת המאוחד» ואל הגליון; ו-`תוסף/manifest.json`
מקבל את `GIRSA` ב-`--apply` — ולהשבה, להחזיר בו את הגירסה הקודמת.
"""
import collections
import csv
import importlib.util as iu
import io
import json
import os
import re
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WORK = os.path.join(HERE, '_מאוחד — עבודה')
# ** והוא הרשמית מעתה ** — ובהכרעת הבעלים: «כן להחליף בו את שלוש הגירסאות».
OUTM = os.path.join(ROOT, 'תוסף — החבילה')
SHEET = os.path.join(HERE, '1010 — מה שלא נכנס למקור נפתח המאוחד.xlsx')
RABSHEET = os.path.join(HERE, '1260 — מה עבר לרובד המחבר.xlsx')   # ** הדוח של שני הרבדים — פריט 1260 **
PLG = os.path.join(ROOT, 'תוסף')
OL = os.path.join(ROOT, 'PR למאגר אוצריא', '_ol')
GIRSA = '0.11.43'
sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import hebrew  # noqa: E402
# ** «משנת ארץ ישראל» — בחום, ובציון «ספר זה צ"ע» ** — ובהכרעת הבעלים, ט' באוקטובר.
TZA = 'ספר זה צ"ע.'


def mishpacha_tza(t):
    return t == 'משנת ארץ ישראל' or t.startswith('משנת ארץ ישראל ')
APPLY = '--apply' in sys.argv
GO, GC = chr(0x2062), chr(0x2063)
HO, HC = chr(0x2061), chr(0x2064)

# ══ ** ספרות מודרנית — נכנסת, ומסומנת ** ══ — ופריט 1017.
#    ובלשון הבעלים, ט' באוקטובר: «את כל ה'מודרני' תכליל בתוסף. תוסיף לו זיהוי במסד.
#    בתוסף עצמו תהיה אפשרות לצד הבחירה אם להציג ספרים אישיים — גם 'הצגת ספרות
#    מודרנית'.» — ולפיכך כל ספר שמדפו בספרייה 176 «מודרני» (ספרות מודרנית · פירושים
#    מודרניים · טקסטים מודרניים) נכנס, ונושא `mod`; והמתג בדף מסתירו.
#    **ומפריט 507 — רק ספר שהוצא מפני שהוא מודרני**: לא צומת, לא לשון לועזית, ולא
#    «אינו ספר» — שאלו הוצאו מטעם אחר, ונשארים בחוץ.
MODERNI = 'מודרני'


def moderni(path):
    return MODERNI in str(path or '')


def _rosh(d):
    """הראש השחור של ההגדרה, בלא הזנב האפור ובלא תווי סימון — למפתח השוואה בלבד."""
    d = re.sub('⁢[^⁣]*⁣', '', str(d or ''))
    return re.sub(r'\s+', ' ', re.sub('[⁠-⁤‎‏]', '', d)).strip()


def _mafteach_sidra(t):
    """הכותר עד «על» האחרונה: «הערות על חברותא על ברכות» ← «הערות על חברותא»."""
    t = re.sub(r'\s+', ' ', str(t or '')).strip().replace('״', '"')
    i = t.rfind(' על ')
    return t[:i] if i > 0 else t


def hagdara_zara(recs):
    """{כותר: הסדרה שההגדרה שלה} — הגדרה של סדרה שנדבקה לספרים שחולקים איתה שם סוג בלבד.

    ══ ופריט 1024 ══ — ובלשון הבעלים, על «הערות על חכמת שלמה» שבספרים החיצוניים, ובה
    הגדרת «הערות על ביאור חברותא»: «איך עדיין השטות הזו קיימת — 'הערות על X' מתחלף בין
    ספרים שאינם שייכים זה לזה כלל, לא בשם ולא בתקופה ולא במדף?»

    **והמבחן:** ההגדרה זהה (בראשה השחור) בכמה רשומות; ובהן סדרה מסוימת («הערות על
    חברותא») לצד כותרים שחולקים איתה רק את שם הסוג («הערות על X»). **הסדרה השכיחה
    שבקבוצה היא בעלת ההגדרה**, וכל השאר — הגדרה של חיבור אחר. ונמדד (י' באוקטובר):
    93 רשומות בהגדרה אחת, 38 «הערות על חברותא», ו-55 אחרים; ועוד 3 בהגדרת «הערות על
    פירוש הגר"א על מגלת אסתר». **וסדרה שכל כרכיה בשמה (רש"ש · גליוני הש"ס) אינה נתפסת.**
    """
    by = collections.defaultdict(list)
    for r in recs:
        if isinstance(r, dict) and _rosh(r.get('definition')):
            by[_rosh(r.get('definition'))].append(nz(r.get('title')))
    out = {}
    for ts in by.values():
        if len(ts) < 2:
            continue
        ks = collections.Counter(_mafteach_sidra(t) for t in ts)
        sug = {k for k in ks if len(k.split()) == 1}
        sidra = {k: v for k, v in ks.items() if len(k.split()) > 1 and k.split()[0] in sug}
        if not (sug and sidra):
            continue
        baal = max(sidra.items(), key=lambda z: (z[1], z[0]))[0]
        for t in ts:
            if _mafteach_sidra(t) != baal and ' על ' in t:
                out[t] = baal
    return out


def tkey(s):
    """מפתח כותר כ-`tkey` שבדף: בלא ניקוד, ורק אותיות ורווח."""
    s = re.sub('[֑-ֽֿ-ׇ]', '', str(s or ''))
    return re.sub(r'\s+', ' ', re.sub('[^א-ת ]', '', s)).strip()


def moderni507(why):
    w = str(why or '')
    return (MODERNI in w and 'צומת' not in w and 'לועזית' not in w
            and 'אינו ספר' not in w)


def load_mod(name, path, argv):
    saved = sys.argv
    sys.argv = argv
    try:
        sp = iu.spec_from_file_location(name, path)
        mm = iu.module_from_spec(sp)
        try:
            sp.loader.exec_module(mm)
        except SystemExit:
            pass
    finally:
        sys.argv = saved
    return mm


ARGV = (['260_arizat_hatosaf.py', '--girsa', '0.4', '--plg', 'תוסף']
        + (['--apply'] if APPLY else []))
m = load_mod('m260_meuchad', os.path.join(ROOT, 'pipeline', '260_arizat_hatosaf.py'), ARGV)
ns0 = m.load239()
nz9, bare9 = ns0['nz'], ns0['bare']
GOOD = set(ns0['GOOD'])
QV, _ = ns0['load172']()['quote_verdicts']()
SHAGUY = set(ns0.get('SHAGUY') or ())
MUS507 = set(m.musgar(only507=True))
SHELF = set(m.shelf_nodes())
TAME = m.TAME
# ** והיוצא המוצהר מן התואר** — 876 (`BLA_TOAR`), ובהכרעת הבעלים על ליברמן.
BLA_TOAR = set(getattr(load_mod('m876', os.path.join(ROOT, 'pipeline', '876_maavar_darga_alef.py'),
                                ['876']), 'BLA_TOAR', ()) or ())
LO_SHEM = getattr(load_mod('m319', os.path.join(ROOT, 'pipeline', '319_veeino_shem_adam.py'),
                           ['319']), 'lo_shem', lambda a: '')


def nz(s):
    return re.sub(r'\s+', ' ', str(s or '')).strip()


def netiv(p):
    """נתיב בצורת התוסף — '/' בין מקטעים, ובלא רווח סביבו."""
    return '/'.join(x.strip() for x in re.split(r'\s*[/>]\s*', str(p or '')) if x.strip())


# ══ ** ומשפט שחור — לכפילות שבין ראש התיבה לכרך ** ══
_SOF = re.compile(r'((?<=[.!?])\s+)')
_SIMAN = re.compile('[⁠-⁤‎‏]')
_PATUACH, _SAGUR = '⁡⁢', '⁣⁤'


def _galuach(s):
    """המשפט להשוואה — בלא תווי הסימון, והרווחים מכווצים."""
    return re.sub(r'\s+', ' ', _SIMAN.sub('', str(s or ''))).strip()


def _ketaim(d):
    """הנוסח לקטעים (שחור?, טקסט) — והאפור והחום עם סימניהם, כמות שהם."""
    out, shachor, buf = [], True, ''
    for ch in str(d or ''):
        if ch in _PATUACH:
            if buf:
                out.append((shachor, buf))
            shachor, buf = False, ch
        elif ch in _SAGUR:
            buf += ch
            out.append((shachor, buf))
            shachor, buf = True, ''
        else:
            buf += ch
    if buf:
        out.append((shachor, buf))
    return out


def _mishpatim(d):
    """(משפט, כשר) לכל משפט שחור — כשר: מחוץ למובאה, ובן 25 אותיות לפחות."""
    omek = 0
    for shachor, t in _ketaim(d):
        if not shachor:
            continue
        for x in _SOF.split(t):
            if not x or x.isspace():
                continue
            kasher = omek == 0 and '«' not in x and '»' not in x and len(_galuach(x)) >= 25
            omek = max(0, omek + x.count('«') - x.count('»'))
            yield x, kasher


def _mishpatim_shchorim(d):
    return [_galuach(x) for x, k in _mishpatim(d) if k]


def _bli_kfulim(d, hs):
    """הנוסח בלא המשפטים השחורים שב-`hs` — ומניינם. האפור והחום אינם נוגעים."""
    out, n, omek = [], 0, 0
    for shachor, t in _ketaim(d):
        if not shachor:
            out.append(t)
            continue
        ch = _SOF.split(t)
        keep, i = [], 0
        while i < len(ch):
            x = ch[i]
            sep = ch[i + 1] if i + 1 < len(ch) else ''
            if x and not x.isspace():
                kasher = omek == 0 and '«' not in x and '»' not in x and len(_galuach(x)) >= 25
                omek = max(0, omek + x.count('«') - x.count('»'))
                if kasher and _galuach(x) in hs:
                    n += 1
                    i += 2
                    continue
            keep.append(x + sep)
            i += 2
        out.append(''.join(keep))
    d1 = ''.join(out).strip()
    if not re.search('[א-ת0-9]', _SIMAN.sub('', d1)):
        d1 = ''
    return d1, n


def jload(p):
    return json.load(io.open(p, encoding='utf-8'))


# ── הנתונים ──
R = jload(os.path.join(ROOT, 'data', 'records_final.json'))
RECS = R['records'] if isinstance(R, dict) else R
# ** והמפתח מנורמל, כ-260 ** — ופריט 1017: מפתח שבו רווח קשיח (U+00A0) לא נמצא,
#    והרשומה נחשבה «בלא מצב» ונצבעה בחום — ו-260, שמנרמל, השמיטה כולה כמוסגרת.
TRI = {nz(k): v for k, v in jload(os.path.join(ROOT, 'data', 'triage_state.json')).items()}
D4 = jload(os.path.join(HERE, 'גירסה 0.4.json'))
V4 = {nz(r.get('title')): r for r in D4['records']}
# ** ההשוואה מול הספרייה — ובהכרעת הבעלים, 25.10 («לרענן לפי main הנוכחי»): הקובץ הטרי שבתיקיית 1260 (`1010_hashvaat_176.py --rev <main>`,
#    ובלא כתיבה ל-`data/`) קודם לקובץ שב-`data/` (9.10, `049e6410`); ו-`BLA_HASHVAA_176` — נתיב אחר ** (כלל 23: `BLA_HASHVAA_OLD=1` מחזיר את הישן).
_HV_DATA = os.path.join(ROOT, 'data', '1010_hashvaat_176.json')
_HV_FRESH = os.path.join(HERE, '1260 — רבדי החיבור והמחבר', 'ספרייה', '1010_hashvaat_176_main.json')
# ** ושינויי ספרייה שהוכרעו ועוד לא מוזגו ** (הבעלים, 25.10: «התיקונים בתוסף לא צריכים להמתין לקבלת ה-PR») — `1260 …/pending.py` מיזג מלאכותית את ענף
#    מדף החסידות (#435) על `main` והריץ את ההשוואה: `…/ספרייה/1010_hashvaat_176_pending.json`; `BLA_PENDING=1` מחזיר את `main` כמות שהוא (כלל 23).
_HV_PEND = os.path.join(HERE, '1260 — רבדי החיבור והמחבר', 'ספרייה', '1010_hashvaat_176_pending.json')
_HV_PMETA = os.path.join(HERE, '1260 — רבדי החיבור והמחבר', 'ספרייה', 'pending_meta.json')
_PEND_ON = os.environ.get('BLA_PENDING') != '1' and os.path.exists(_HV_PEND) and os.path.exists(_HV_PMETA)
_HV = (os.environ.get('BLA_HASHVAA_176')
       or (_HV_PEND if _PEND_ON and os.environ.get('BLA_HASHVAA_OLD') != '1' else None)
       or (_HV_FRESH if os.path.exists(_HV_FRESH) and os.environ.get('BLA_HASHVAA_OLD') != '1' else _HV_DATA))
CMP = jload(_HV)
print('  ההשוואה מול הספרייה:', os.path.relpath(_HV, ROOT), '· ForDB', str(CMP.get('ForDB'))[:8])
TEMPLATE = dict(D4['records'][0])
RAK176 = [r for r in CMP['rows'] if r.get('zihuy') == 'ב-176 בלבד']


def git176(f):
    """קובץ מן ForDB — מן הקומיט שההשוואה נמדדה בו, ובקריאה בלבד."""
    sha = str(CMP.get('ForDB') or 'origin/main')
    return subprocess.run(['git', '-C', OL, 'show', sha + ':' + f],
                          capture_output=True, check=True).stdout.decode('utf-8-sig')


# ══ ** וצורה אחת לכל מדף ** ══
#    נתיבי הספרים ב-176 כותבים את אותו מדף בכמה צורות — «תנ"ך» · «תנ״ך» · «תנך»,
#    «שו"ת» · «שו״ת» · «שות» — והעץ בתוסף היה מתפצל לשורשים נפרדים. ולפיכך לכל
#    קידומת צורה אחת: זו שברשימת המדפים של 176 (`sefaria_category_changes.csv`),
#    ואם אינה שם — השכיחה בנתיבי הספרים. והמפתח: הנתיב בלא גרשיים, מירכאות ורווח.
def _mafteach(p):
    return re.sub('[״׳"\'\\s]', '', p)


_CAT = [netiv(x.get('categoryPath')) for x in csv.DictReader(io.StringIO(git176('ForDB/sefaria_category_changes.csv')))]
_SUR = collections.defaultdict(collections.Counter)
for _p, _w in [(p, 100000) for p in _CAT] + [(netiv(r.get('categoryPath')), 1)
                                             for r in CMP['rows'] if r.get('categoryPath')]:
    _s = _p.split('/')
    for _i in range(len(_s)):
        _q = '/'.join(_s[:_i + 1])
        _SUR[_mafteach(_q)][_q] += _w
KANON = {k: max(v.items(), key=lambda z: (z[1], z[0]))[0] for k, v in _SUR.items()}


def netiv176(p):
    s = netiv(p).split('/')
    out = []
    for i in range(len(s)):
        q = '/'.join(out + [s[i]])
        c = KANON.get(_mafteach(q))
        out.append(c.split('/')[-1] if c else s[i])
    return '/'.join(out)


P176 = {}
ADD176 = set()   # ** 1420: כותרי ספרי 176 שנוספו לתוסף ואינם בקורפוס (לשלב ו10ש2) **
for _r in CMP['rows']:
    if _r.get('zihuy') in ('נתיב וכותר', 'כותר בלבד', 'שם שהוחלף') and _r.get('categoryPath'):
        P176[nz(_r.get('title'))] = netiv176(_r['categoryPath'])
# ** וספרים שקובצם הועבר ב-PR פתוח ואינם ב-CSV ** (ספרי דיקטה, למשל «דרכי צדק») — נתיב המדף החדש; ורק לכותר שאין לו נתיב מן ההשוואה.
PEND_MOVES = {}
if _PEND_ON and _HV == _HV_PEND:
    for _t, _p in (jload(_HV_PMETA).get('moves') or {}).items():
        if nz(_t) not in P176:
            P176[nz(_t)] = netiv176(_p)
            PEND_MOVES[nz(_t)] = P176[nz(_t)]
    print('  ספרים שהועברו ב-PR פתוח (מנתיב קובץ):', len(PEND_MOVES))


def csv176():
    """הנוסח שבספרייה 176 — מן הקומיט שההשוואה נמדדה בו, ובקריאה בלבד."""
    raw = git176('ForDB/sefaria_metadata_changes.csv')
    return {nz(x.get('title')): x for x in csv.DictReader(io.StringIO(raw))}


# ══ ** שורת המחבר לספרי 176 שאינם אצלנו ** ══ — ובהכרעת הבעלים, ט' באוקטובר:
#    «שם המחבר בלי תואר — כדי שלא יעלם מעיני הלומד תכתוב אותו בחום בהיר מאוד.
#    במידה והוא שם תקני תוסיף לפניו ר' ואחריו זצ"ל.»
#
#    וארבע מדרגות, והראשונה גוברת:
#    א · מחבר שמוכר בקורפוס (כינוי, או גרעין השם ואימות שער השמות) — שורתנו שהוכרעה
#    ב · יוצא מוצהר מן התואר (876) · ושם שכבר נושא תואר — כמות שהוא
#    ג · שם אישי עברי, בן שתיים עד ארבע תיבות, ואינו ראשי תיבות — «ר' … זצ"ל»
#    ד · השאר — כמות שהוא; ומה שאינו שם אדם (319) — אינו נמסר
#    ובכולן — בחום בהיר מאוד, ובגליון לעיון.
_IDX_KEY = collections.defaultdict(collections.Counter)
_IDX_KIN = collections.defaultdict(collections.Counter)
_GERSH = re.compile('["״\'׳]')
for _r in RECS:
    _a = nz((_r or {}).get('author')) if isinstance(_r, dict) else ''
    if not _a:
        continue
    _k = tuple(hebrew.name_key(x) for x in hebrew.name_toks(_a, drop_paren=True, drop_brack=True))
    if len(_k) >= 2:
        _IDX_KEY[_k][_a] += 1
    for _kin in re.findall(r'\[([^\]]+)\]', _a):
        _kk = _GERSH.sub('', nz(_kin))
        _kk = _kk[1:] if _kk.startswith('ה') else _kk
        if len(_kk) >= 3:
            _IDX_KIN[_kk][_a] += 1
# ** ומדרגה א2 — כל תיבות השם שבספרייה בתוך שורת מחבר אחת אצלנו, ובכינוי שבסוגריים **
#    («עדין שטיינזלץ» בתוך «הרב עדין אבן־ישראל [שטיינזלץ] זצ"ל»). ו«בן» ו«ב"ר» אינם נמנים.
_KESHER = {'בן', 'בר', 'ברבי', 'בת', 'ב"ר', 'ב״ר'}


def _keyset(s, brack):
    return frozenset(hebrew.name_key(x) for x in hebrew.name_toks(s, drop_paren=True, drop_brack=not brack)
                     if x not in _KESHER and hebrew.name_key(x))


_SETS = collections.defaultdict(collections.Counter)
for _r in RECS:
    _a = nz((_r or {}).get('author')) if isinstance(_r, dict) else ''
    if _a:
        _SETS[_keyset(_a, True)][_a] += 1
_TOAR = re.compile('^(?:ר[\'׳]|רבי|רב|הרב|רבנו|רבינו|מרן|הגאון|הג"מ|האדמו"ר)(?![א-ת])')
_TEIVA = re.compile('^[א-ת]+$')


def mechaber176(a):
    """(השורה, והדרך) — לשורת מחבר של ספר שאינו אצלנו."""
    a = nz(a)
    if not a:
        return '', 'אין מחבר בספרייה'
    ls = LO_SHEM(a)
    if ls:
        return '', 'אינו שם אדם (319) — ' + str(ls)[:40]
    if _GERSH.search(a) and ' ' not in a.strip():
        kk = _GERSH.sub('', a)
        kk = kk[1:] if kk.startswith('ה') else kk
        if _IDX_KIN.get(kk):
            return _IDX_KIN[kk].most_common(1)[0][0], 'כינוי מוכר בקורפוס'
    k = tuple(hebrew.name_key(x) for x in hebrew.name_toks(a, drop_paren=True, drop_brack=True))
    if len(k) >= 2 and _IDX_KEY.get(k):
        d = _IDX_KEY[k].most_common(1)[0][0]
        try:
            ok = hebrew.name_verified(d, a)[0]
        except Exception:
            ok = False
        if ok:
            return d, 'מחבר מוכר בקורפוס (שער השמות)'
    ks = _keyset(a, False)
    if len(ks) >= 2:
        cand = collections.Counter()
        for s, cc in _SETS.items():
            if ks <= s:
                cand.update(cc)
        shonim = {d for d in cand}
        if len(shonim) == 1:
            d = next(iter(shonim))
            try:
                ok = hebrew.name_verified(d, a)[0]
            except Exception:
                ok = False
            if ok:
                return d, 'מחבר מוכר בקורפוס (תיבות השם בשורתנו)'
    if a in BLA_TOAR:
        return a, 'יוצא מוצהר מן התואר (876)'
    if _TOAR.match(a):
        return a, 'נושא תואר'
    toks = a.split()
    if 2 <= len(toks) <= 4 and all(_TEIVA.match(x) for x in toks):
        return "ר' " + a + ' זצ"ל', 'שם תקני — ר\' וזצ"ל, בהכרעת הבעלים'
    return a, 'כמות שהוא'


def mekor(r):
    """מקור המידע — מן שדות הרשומה, ובלא לשון ההגדרה."""
    v = []
    for k in ('definition_source', 'source_type', 'origin', 'basis'):
        x = nz(r.get(k))
        if x and x not in v:
            v.append(x)
    if r.get('sefaria_url') and 'ספריא' not in ' '.join(v):
        v.append('ספריא')
    return ' · '.join(v)[:120]


def shura(t, author='', st='', pth='', he='', tier='חום', r=None):
    """שורת גירסה חדשה — כצורת שורות 0.4; ואם יש רשומה בקורפוס, הרענון ממלא ממנה."""
    r = r or {}
    x = {k: TEMPLATE[k] for k in ('greySpans', 'inOtzaria')}
    x.update({'title': t, 'author': author,
              'author_years': nz(r.get('author_years')),
              'period': nz(r.get('period')), 'state': st,
              'heDesc': he, 'grey': '', 'ref': t,
              'link': 'otzaria://open/detection?q=' + t,
              'nsearch': str(r.get('nsearch') or t),
              'aliases': r.get('aliases') if isinstance(r.get('aliases'), list) else [],
              'fam_id': r.get('fam_id'), 'note': '', 'tier': tier,
              'pth': pth, 'path': pth})
    return x


def main():
    n = collections.Counter()
    OUT, LAIYUN, MODERNI, STATE_FIX, ADD = [], [], [], {}, []
    # ** והסימון לפי הכותר, ולא לפי הנוסח ** — 516 נוסחים משותפים ל-5,971 רשומות
    #    (כרכי חיבור אחד), ומפתח לפי הנוסח היה מרוקן כרך שלא הוסגר.
    BLANK, BROWN = set(), set()
    INT_T = set()      # כותרים שנוסחם נבדל מן הקורפוס בכוונה
    TZA_T = set()      # «משנת ארץ ישראל» — בחום, ובציון «ספר זה צ"ע»
    REC_OUT = set()    # כותרים שיוצאים כולם
    MOD, MOD507 = set(), set()   # ספרות מודרנית — ופריט 1017
    ZARA = hagdara_zara(RECS)    # הגדרה של סדרה אחרת — ופריט 1024
    print('  ** הגדרה של חיבור אחר, בשם סוג בלבד (1024): %d **' % len(ZARA))
    seen = set()

    def yotze(t, r, ma, darga, sug, simuchin, st='', draw=''):
        OUT.append({'הכותר': t, 'מה יצא': ma, 'דרגת הבעיה': darga,
                    'הסוג': sug, 'הסימוכין לדחייה': simuchin,
                    'מקור המידע': mekor(r) if r else 'ספרייה 176',
                    'המחבר': nz((r or {}).get('author')), 'מצב ההגהה': st,
                    'מזהה': (r or {}).get('id'), 'הנוסח שיצא': draw})
        n['** יוצא — %s · %s **' % (darga, ma.split(' — ')[0])] += 1

    # ══ א · רשומות הקורפוס ══
    for r in RECS:
        if not isinstance(r, dict):
            continue
        t = nz(r.get('title'))
        if not t or t in seen:
            continue
        seen.add(t)
        if t in SHELF:
            n['צומת מבנה — מדף, ואינו ספר'] += 1
            continue
        tv = TRI.get(t) if isinstance(TRI.get(t), dict) else {}
        st, why = nz(tv.get('state')), nz(tv.get('why'))
        draw = nz9(r.get('definition'))
        dk = TAME.sub('', draw)
        # ── הרשומה כולה ──
        if t in SHAGUY:
            yotze(t, r, 'הרשומה כולה', 'ב · שגוי', 'ייחוס שהוכרע כשגוי',
                  'פריט 231 (SHAGUY ב-239). השם השגוי גם בגוף ההגדרה, ואינו ניתן לתיקון מכני — כלל 11',
                  st, draw)
            REC_OUT.add(t)
            continue
        if mishpacha_tza(t):
            TZA_T.add(t)
            INT_T.add(t)
            n['נכנס — «משנת ארץ ישראל», בחום ובציון «ספר זה צ"ע»'] += 1
        elif t in MUS507 and moderni507(why):
            # ** ומודרני שהוצא בפריט 507 — נכנס, ומסומן ** — ופריט 1017. והמוסגר
            #    היה מפני שהוא מודרני בלבד, ולפיכך הנוסח נמסר (בחום — שאינו בשום שכבה).
            MOD.add(t)
            MOD507.add(t)
            STATE_FIX[t] = ''
            MODERNI.append({'הכותר': t, 'המדף בספרייה 176': '', 'הנתיב אצלנו': nz(r.get('path')),
                            'השכבה': 'אין', 'מצב ההגהה': st,
                            'מה בתוסף': 'נכנס בחום, ומסומן «מודרני» (היה בחוץ — פריט 507)', 'הכרעתך': ''})
            n['נכנס — מודרני שהוצא בפריט 507 (1017)'] += 1
            st = ''
        elif t in MUS507:
            yotze(t, r, 'הרשומה כולה', 'א · אינו לבית המדרש', 'פריט 507',
                  'פריט 507, ונגרע בכל הגירסאות — ' + why, st, draw)
            REC_OUT.add(t)
            continue
        # ** ומדף מודרני בספרייה 176 — נשאר, ומסומן ** — ופריט 1017.
        if moderni(P176.get(t)):
            MOD.add(t)
            MODERNI.append({'הכותר': t, 'המדף בספרייה 176': P176[t],
                            'הנתיב אצלנו': nz(r.get('path')), 'השכבה': str((V4.get(t) or {}).get('tier') or 'אין'),
                            'מצב ההגהה': st, 'מה בתוסף': 'כדרגתו, ומסומן «מודרני»', 'הכרעתך': ''})
            n['   ומדף מודרני ב-176 — מסומן «מודרני»'] += 1
        # ── ההגדרה בלבד ──
        sibba = None
        if st == 'מוסגר':
            if 'פריט 296' in why or 'פריט 304' in why:
                sibba = ('ב · שגוי', 'ההגדרה נוקבת בחיבור אחר', why)
            elif 'פריט 622' in why:
                sibba = ('ג · הוסגר בהכרעת הבעלים', 'נצבע באדום בגליון «בדק הבית»', why)
            else:
                sibba = ('ג · הוסגר בהכרעת העורך', 'מוסגר', why or 'הכרעת העורך')
            STATE_FIX[t] = 'ההגדרה מוסגרת'
        elif st == 'טעון הגהה' and (why.startswith('ההגדרה היא של')
                                     or 'פריט 591' in why or 'פריט 587' in why):
            sibba = ('ב · שגוי', 'ההגדרה של חיבור אחר', why)
        if sibba is None and t in ZARA:
            sibba = ('ב · שגוי', 'ההגדרה של חיבור אחר',
                     'פריט 1024 — ההגדרה של «%s», ונדבקה בשם הסוג «%s» בלבד'
                     % (ZARA[t], ZARA[t].split()[0]))
        muvaa = bool(dk) and 'מתוך הקדמת המחבר' not in dk and bool(
            [b for b, vs in QV.items() if b and b in bare9(dk) and not vs <= GOOD])
        if muvaa:
            # ** והרענון של 260 מכריע בה כבאורז הרשמי ** — טעון הגהה: שורת
            #    המחבר לבדה; ושאינו — הרשומה יוצאת.
            if st == 'טעון הגהה':
                ma = 'ההגדרה בלבד — הכותר ושורת המחבר נכנסים'
            else:
                ma = 'הרשומה כולה — כבאורז הרשמי'
                REC_OUT.add(t)
            yotze(t, r, ma, 'ב · שגוי', 'מובאה שאינה כמקורה',
                  'גדר 7 — מבחן המובאות (172), והוא שער הרשמית'
                  + ('; ועוד: ' + sibba[1] if sibba else ''), st, draw)
            if t in REC_OUT:
                continue
        elif sibba and dk:
            BLANK.add(t)
            INT_T.add(t)
            yotze(t, r, 'ההגדרה בלבד — הכותר ושורת המחבר נכנסים', *sibba, st=st, draw=draw)
        # ── הדרגה ──
        v4 = V4.get(t)
        if v4 is not None:
            tier = str(v4.get('tier'))
            if st == 'טעון הגהה':
                n['נכנס — חום באזהרה («טעון הגהה», 825)'] += 1
            else:
                n['נכנס — %s' % ('שחור (0.3)' if tier == '0.3' else 'אפור (0.4)')] += 1
        else:
            ADD.append(shura(t, nz(r.get('author')), st, '', '', 'חום', r))
            if dk and t not in BLANK and not muvaa:
                BROWN.add(t)
                INT_T.add(t)
                n['נכנס — חום בהיר (מן הקורפוס, ואינו בשום שכבה)'] += 1
            else:
                n['נכנס — כותר ושורת מחבר בלבד'] += 1
        if t in P176:
            n['   והנתיב מן הספרייה 176'] += 1

    # ══ ב · ספרי 176 שאינם בקורפוס ══
    C176 = csv176()
    # ══ ** נוסח הספרייה בחום בהיר — רק כשהנוסח שבספרייה שלנו ** ══ — ופריט 1054.
    #    ובלשון הבעלים: «אפשרות 2 — רק בארבעה שהנוסח בהם שלנו. את נוסח ספרייא לא
    #    מכניסים אלא אם כן אימתנו אותו ממקורות מהימנים, וגם ניסחנו מחדש כראוי לבית המדרש.»
    #    ארבעתם — ראשם רוקן ב-1052; ובספרייה אין להם נוסח ספריא (heDesc ריק), ו-heDescNew
    #    שלהם הוא נוסח הקטלוג 02 שלנו (PR 95, ושולב ב-3bb5b694). רשימה מוצהרת — וגדר 2.
    #    ושני תנאים בשעת הבנייה, ואם אחד נכשל — אינו נכנס, ומדווח: הראש שבקורפוס ריק
    #    עדיין, ואין לו נוסח ספריא בספרייה.
    SHELANU = ('סדר הלכה', 'סדר תשעה באב', 'שער רוח הקודש', 'שושנת העמקים')
    _byt = {nz(r.get('title')): r for r in RECS if isinstance(r, dict)}
    LIB_SHELANU = {}
    for t in SHELANU:
        row = C176.get(nz(t)) or {}
        rosh = re.split('[⁡⁢]', str((_byt.get(t) or {}).get('definition') or ''))[0]
        rosh = re.sub('[⁠-⁤‎‏]', '', rosh).strip()
        if rosh or nz(row.get('heDesc')) or not nz(row.get('heDescNew')):
            print('  ** 1054 · «%s» אינו נכנס: ראש בקורפוס %d · נוסח ספריא %d · נוסח הספרייה %d **'
                  % (t, len(rosh), len(nz(row.get('heDesc'))), len(nz(row.get('heDescNew')))))
            continue
        LIB_SHELANU[t] = nz(row.get('heDescNew'))
        INT_T.add(t)   # ** ונבדל מן הקורפוס בכוונה, ואינו ישן **
    print('  ** 1054 · נוסח הספרייה בחום בהיר, ורק שלנו: %d מ-%d **' % (len(LIB_SHELANU), len(SHELANU)))
    # ** וספר שבקורפוס בכתיב אחר — אינו נוסף שנית ** — ופריט 1024. ההשוואה כ-`tkey`
    #    שבדף (בלא ניקוד ובלא סימנים): «שער הגמול - רמב''ן» הוא «שער הגמול – רמב"ן».
    #    ונמדד: 25 מ-437 «ב-176 בלבד» היו ספר שבקורפוס, וכל אחד הוצג פעמיים.
    CORP_TK = {tkey(t) for t in seen}
    # ** והגדרה של חיבור אחר — אף בנוסח הספרייה ** — ופריט 1024: 11 מספרי 176 נשאו
    #    את הגדרת «הערות על חברותא», ועקפו את הכלל שעל הקורפוס.
    ZARA176 = hagdara_zara([{'title': k, 'definition': v.get('heDescNew') or v.get('heDesc')}
                            for k, v in C176.items()])
    for x in RAK176:
        t = nz(x.get('title176') or x.get('title'))
        if not t or t in seen:
            continue
        seen.add(t)
        if tkey(t) in CORP_TK:
            n['   ספרי 176 שהם ספר שבקורפוס בכתיב אחר — אינם נוספים (1024)'] += 1
            continue
        p = netiv176(x.get('categoryPath'))
        row = C176.get(t) or {}
        he = nz(row.get('heDescNew') or row.get('heDesc'))
        if he and t in ZARA176:
            yotze(t, None, 'ההגדרה בלבד — הכותר והמדף נכנסים', 'ב · שגוי', 'ההגדרה של חיבור אחר',
                  'פריט 1024 — בנוסח הספרייה 176: ההגדרה של «%s»' % ZARA176[t], '', he)
            he = ''
        # ** ומדף מודרני — נכנס כשאר ספרי 176, ומסומן ** — ופריט 1017.
        if moderni(p):
            MOD.add(t)
            MODERNI.append({'הכותר': t, 'המדף בספרייה 176': p, 'הנתיב אצלנו': '',
                            'השכבה': 'ספרייה 176', 'מצב ההגהה': '',
                            'מה בתוסף': 'נכנס בחום, ומסומן «מודרני» (ספרי 176)', 'הכרעתך': ''})
            n['   ומודרני מספרי 176 — נכנס ומסומן (1017)'] += 1
        au, derech = mechaber176(row.get('author'))
        LAIYUN.append({'הכותר': t, 'המדף בספרייה 176': p,
                       'המחבר בספרייה 176': nz(row.get('author')),
                       'המחבר בתוסף (בחום בהיר מאוד)': au, 'הדרך': derech,
                       'יש נוסח': 'כן' if he else 'לא',
                       'מה בתוסף': 'הכותר והמדף, והנוסח בחום' if he else 'הכותר והמדף',
                       'הנוסח שבספרייה': he, 'הכרעתך': ''})
        n['   ושורת המחבר: %s' % derech.split(' — ')[0]] += 1
        ADD.append(shura(t, (HO + au + HC) if au else '', '', p,
                         (HO + he + HC) if he else '', 'ספרייה 176'))
        P176[t] = p
        ADD176.add(t)   # ** 1420: לשלב ו10ש2 — המירכאות בנוסח הספרייה, בתוסף בלבד **
        n['נכנס — חום בהיר (ספרי 176 שאינם אצלנו)' if he else 'נכנס — ספרי 176, כותר ומדף בלבד'] += 1

    print()
    print('  ══ «השמועה ממקורה» (לשעבר «מקור נפתח») המאוחד — פריט 1010 ══')
    for k in sorted(n, key=lambda z: (not z.startswith('נכנס'), z)):
        print('  %6d  %s' % (n[k], k))
    print('  %6d  שורות שנוספו לקובץ הגירסה' % len(ADD))

    # ── הגליון ──
    try:
        kotev_gilayon(OUT, LAIYUN, MODERNI, n)
        print('  נכתב:', os.path.relpath(SHEET, ROOT), '·', len(OUT), 'שלא נכנסו ·',
              len(LAIYUN), 'מ-176 לעיון')
    except Exception as e:
        print('  ** הגליון לא נכתב — %s **' % e)

    # ── קובץ הגירסה המאוחד ──
    os.makedirs(WORK, exist_ok=True)
    D = dict(D4)
    D['records'] = [x for x in D4['records'] if nz(x.get('title')) not in REC_OUT] + ADD
    D['n'] = len(D['records'])
    D['_המאוחד'] = 'פריט 1010 — 0.4 ועליה רשומות החום וספרי 176; ונבנה בכל הרצה, ואינו מקור'
    io.open(os.path.join(WORK, 'גירסה 0.4.json'), 'w', encoding='utf-8').write(
        json.dumps(D, ensure_ascii=False))

    # ══ ההחלפות בזמן ריצה ══
    m.SRC = WORK
    m.OUTD = OUTM
    _mus = m.musgar
    m.musgar = lambda only507=False: (_mus(only507=True) | REC_OUT) - TZA_T - MOD507
    # ══ ** «פתח באוצר החכמה» — ופריט 1179 ** ══ — *«לצד 'פתח באוצריא' יהיה כפתור 'פתח באוצר החכמה'»* (הבעלים, 17.10).
    #    **המזהה `oz` — `book_id` בקטלוג אוצר החכמה, מן הגשר שאומת (`data/gesher_otzar.json`, בידי הראשי; נקרא בלבד).**
    #    **ורק לתיבה שכותרה יחיד, ובלא סתירה** — ומוטב שלא ייפתח כלום מלייפתח ספר אחר.
    _be = m.build_entries
    OZ_1329 = {}                        # ** כרכי 1329: כותר ← מזהה — ממלא `build_entries`, וקורא `shnim_kfulot` **

    def build_entries(lab='0.3'):
        doc, n = _be(lab)
        G = json.load(io.open(os.path.join(ROOT, 'data', 'gesher_otzar.json'), encoding='utf-8'))
        rows = (G.get('rows') if isinstance(G, dict) else G) or []
        # ** והמהדורה החדשה — ובהוראת הבעלים, 17.10: «אם יש כותר שמכיל "חדש"/"חדשה", ואם לא — לפי תאריך ההוצאה» **
        #    **הכלל וההגנות — `1101 — אימות הגשר…/כלים/oz_mahadura.py`**; הבחירה סביב ה-`bid` שאומת בגשר, ואינה מחליפה אותו בספר אחר.
        _tk = os.path.join(ROOT, 'גירסת ביקורת', '1101 — אימות הגשר אל אוצר החכמה', 'כלים')
        if _tk not in sys.path:
            sys.path.insert(0, _tk)
        import oz_mahadura
        _ch = oz_mahadura.choose_all(rows)
        oz = {}
        for r in rows:
            if isinstance(r, dict) and r.get('title') and str(r.get('bid') or '').isdigit():
                v = _ch.get(r['title'])
                oz.setdefault(r['title'], int(v[0]) if v else int(r['bid']))
        cnt = collections.Counter(e.get('title') for e in doc['entries'])
        k = 0
        for e in doc['entries']:
            b = oz.get(e.get('title'))
            if b and cnt[e.get('title')] == 1:
                e['oz'] = b
                k += 1
        # ** כרכי 1329 (הראשי, 29.10 ערב: «oz מאושר») — שורת גשר שעברה מן המזהה הכולל אל הכרך (`bid_prev_1329`) היא הכרך הנכון:
        #    מזהה שכל נושאיו כאלה — נמסר אף כשהוא משותף (`shnim_kfulot` להלן), **וגם לחלק הכרך** (`parts[].oz`), לכותר חלק יחיד
        #    בחבילה. `BLA_OZ_1329=1` מכבה. **
        #    **החלקים — ב-`shnim_kfulot`, כשהכרכים כבר אוחדו בכרטיס הסדרה** (כאן עוד 1,157 תיבות נפרדות).
        OZ_1329.clear()
        if os.environ.get('BLA_OZ_1329') != '1':
            OZ_1329.update({r['title']: oz[r['title']] for r in rows
                            if isinstance(r, dict) and r.get('title') and r.get('bid_prev_1329') and oz.get(r['title'])})
        _sw = sum(1 for v in _ch.values() if len(v) > 3 and v[0] != v[1])
        print('  %6d  ** תיבות שנושאות מזהה אוצר החכמה — «פתח באוצר החכמה» **' % k)
        print('  %6d  ** ומהן מהדורה חדשה יותר מזו שבגשר — «חדש» או לפי תאריך **' % _sw)
        return doc, n
    m.build_entries = build_entries
    # ══ ** ה-`oz` נבדק אחר כל הכותבים ** ══ — **ובשורש `shnim_kfulot` (1193) תוקנה ב-260 עצמה** (e2b4da8e, 17.10:
    #    `ytab` — אחר הטבלאות `years` הוא אינדקס), ולפיכך **העקיפה שלי הוסרה.** *וכאן נשאר הוו שלי בלבד:*
    #    **כותר שנעשה כפול, או מזהה שיותר מתיבה אחת נושאת — אינו נמסר** (1179): *«מוטב שלא ייפתח כלום מלייפתח ספר אחר.»*
    _sk1193 = m.shnim_kfulot

    def shnim_kfulot(entries, *a, **kw):
        _ct = collections.Counter(e.get('title') for e in entries)
        _co = collections.Counter(e.get('oz') for e in entries if e.get('oz'))
        # ** מזהה משותף שכל נושאיו כרכי 1329 — הכרך הנכון, ונמסר (ראו `OZ_1329`) **
        _k29 = {o for o in _co if all(x.get('title') in OZ_1329 for x in entries if x.get('oz') == o)}
        _dr = 0
        for e in entries:
            if e.get('oz') and (_ct[e.get('title')] > 1 or (_co[e['oz']] > 1 and e['oz'] not in _k29)):
                del e['oz']
                _dr += 1
        if _dr:
            print('  %6d  ** ותיבות שנגרע מהן מזהה אוצר החכמה — כותר כפול או מזהה משותף **' % _dr)
        # ** חלק כרך מכרכי 1329 — `parts[].oz`, לכותר חלק יחיד שאינו כרטיס בפני עצמו **
        if OZ_1329:
            _pc = collections.Counter(p.get('t') for e in entries for p in e.get('parts') or [] if isinstance(p, dict))
            _kp = 0
            for e in entries:
                for p in e.get('parts') or []:
                    if isinstance(p, dict) and OZ_1329.get(p.get('t')) and _pc[p['t']] == 1 and not _ct[p['t']]:
                        p['oz'] = OZ_1329[p['t']]
                        _kp += 1
            print('  %6d  ** חלקי כרך שנושאים מזהה אוצר החכמה — כרכי 1329 **' % _kp)
        return _sk1193(entries, *a, **kw)
    m.shnim_kfulot = shnim_kfulot
    _tri = m._triage

    def _triage():
        d = dict(_tri())
        d.update(STATE_FIX)
        return d
    m._triage = _triage
    # ** ולא לטעון את 239 שוב ** — שכל טעינה מריצה אותו מחדש, ונופלת בפלט.
    m.load239 = lambda: ns0
    _rf = m.refresh

    def refresh(rows, lab='0.3'):
        """ואחר הרענון — לפי הכותר: הגדרה שיוצאת · חום · והנתיב מ-176."""
        nn, keep = _rf(rows, lab)
        kk = {nz(e.get('title')) for e in keep}
        nn['** ומודרני מפריט 507 — נשאר אחר הרענון, מ-%d (1017) **' % len(MOD507)] = len(MOD507 & kk)
        for e in keep:
            t = nz(e.get('title'))
            if t in BLANK:
                # ** ההגדרה יוצאת, והזנב (שנות החיבור והדפוס) נשאר **
                e['heDesc'] = str(e.get('zanav') or '')
                e['bsis'] = ''
                e['grey'] = 'חלקי' if e['heDesc'] else ''
                nn['** ורשומה שהגדרתה יצאה לגליון — ופריט 1010 **'] += 1
            if t in TZA_T:
                body = re.sub('[⁡⁤]', '', str(e.get('heDesc') or '')).strip()
                e['heDesc'] = HO + TZA + (' ' + body if body else '') + HC
                b2 = re.sub('[⁡⁤]', '', str(e.get('bsis') or '')).strip()
                e['bsis'] = HO + TZA + (' ' + b2 if b2 else '') + HC
                nn['** «משנת ארץ ישראל» — בחום ובציון — ופריט 1010 **'] += 1
            elif t in BROWN:
                for f in ('heDesc', 'bsis'):
                    v = str(e.get(f) or '')
                    if v and not v.startswith(HO):
                        e[f] = HO + v + HC
                nn['** ורשומה בחום — ופריט 1010 **'] += 1
            if t in LIB_SHELANU:
                # ** נוסח הספרייה בראש, בחום בהיר, והזנב שלנו (האפור) אחריו — ופריט 1054 **
                for f in ('heDesc', 'bsis'):
                    v = str(e.get(f) or '').strip()
                    e[f] = HO + LIB_SHELANU[t] + HC + (' ' + v if v else '')
                # ** ודגל האפור — שהזנב כבר אינו בראש, ו-260 קבע את הדגל לפני הראש (1060) **
                if '⁢' in str(e.get('heDesc') or '') and e.get('grey') != 'הכל':
                    e['grey'] = 'חלקי'
                nn['** ונוסח הספרייה בחום בהיר, ורק שלנו — ופריט 1054 **'] += 1
            p = P176.get(t)
            if p:
                e['pth'] = p
        return nn, keep
    m.refresh = refresh
    _fr = m.freshness

    def freshness(doc, lab='0.3'):
        d2 = dict(doc)
        d2['entries'] = [dict(e, note=(str(e.get('note') or '') + ' נגזר'))
                         if nz(e.get('title')) in INT_T else e
                         for e in doc['entries']]
        return _fr(d2, lab)
    m.freshness = freshness
    # ** והאיחוד גוזר את החלקים מחדש, ובלא העטיפה ** — ולפיכך אחריו: חלק או
    #    תיבה שכותרם בחום, או בסדרת «ספר זה צ"ע», נעטפים שנית אם הוסרה מהם.
    _ich = m.ichud_doc

    def ichud_doc(doc):
        doc, kn = _ich(doc)
        k = 0
        for e in doc['entries']:
            if nz(e.get('title')) in (BROWN | TZA_T):
                v = str(e.get('definition') or '')
                if v and HO not in v:
                    e['definition'] = HO + v + HC
                    k += 1
            for x in e.get('parts') or []:
                if nz(x.get('t')) not in (BROWN | TZA_T):
                    continue
                for f in ('d', 's'):
                    v = str(x.get(f) or '')
                    if v and HO not in v:
                        x[f] = HO + v + HC
                        k += 1
        kn['** וחום שהאיחוד הסיר — ונעטף שנית, ופריט 1010 **'] = k
        # ** ודגל האפור של התיבה — ומכרכיה ** — שהכרך אינו נושא דגל, והדף מונה תיבות.
        #    ונמדד ב-0.10.12: «פני יהושע» — הגדרת התיבה ריקה, והאפור בכרך שבשמה בלבד.
        kd = 0
        for e in doc['entries']:
            if e.get('grey'):
                continue
            if any('⁢' in str(x.get('d') or '') + str(x.get('s') or '') for x in e.get('parts') or []):
                e['grey'] = 'חלקי'
                kd += 1
        kn['** ותיבה שהאפור בכרכיה בלבד — ודגלה מהם **'] = kd
        # ** וכפילות בין ראש התיבה לכרך ** — הכרטיס מציג את הגוף המשותף למעלה, ואת `d` של
        #    כל כרך מתחתיו; ומשפט שחור שחוזר כלשונו בשניהם נראה פעמיים בכרטיס אחד.
        #    בהוראת הבעלים: «אי אפשר שתהיה כפילות, אבל אין לאבד מידע» — והמשפט נשאר למעלה.
        #    רק משפט שחור שלם, מחוץ למובאה, וזהה (בלא תווי הסימון והרווחים) למשפט שחור
        #    שבראש התיבה. ונמדד ב-0.10.12: 20 תיבות, 54 כרכים («אבן עזרא» 23 מ-28).
        #    `BLA_KFILUT=1` מכבה.
        kk = ks = 0
        if os.environ.get('BLA_KFILUT') != '1':
            for e in doc['entries']:
                hs = set(_mishpatim_shchorim(e.get('definition')))
                if not hs:
                    continue
                for x in e.get('parts') or []:
                    d0 = str(x.get('d') or '')
                    if not d0:
                        continue
                    d1, n1 = _bli_kfulim(d0, hs)
                    if n1:
                        x['d'] = d1
                        kk += 1
                        ks += n1
        kn['** וכרכים שחזרו על משפט מראש התיבה — והמשפט נשאר למעלה **'] = kk
        kn['** ומשפטים כפולים שירדו מן הכרך **'] = ks
        # ══ ** וסימן «מודרני» בתיבה ** ══ — ופריט 1017. תיבה מודרנית: כותרה מודרני,
        #    או שרוב כרכיה מודרניים — שהתיבה חיבור אחד, והמתג מסתירה או מציגה כולה.
        #    ונמדד: «ביאור שטיינזלץ» 34 מ-39 · «אור לישרים» 11 מ-12 · «שערי תורת בבל»
        #    25 מ-71 (ונתיבה מודרני, והדף מזהה בו). ותיבה שמיעוט כרכיה מודרניים — נמנית.
        km = kerev = 0
        for e in doc['entries']:
            pts = [nz(x.get('t')) for x in (e.get('parts') or [])]
            k = sum(1 for p in pts if p in MOD)
            if nz(e.get('title')) in MOD or (pts and 2 * k >= len(pts)):
                e['mod'] = 1
                km += 1
            elif k:
                kerev += 1
        kn['** ותיבות שסומנו «מודרני» — ופריט 1017 **'] = km
        kn['** ותיבות שמיעוט כרכיהן מודרניים, ואינן מסומנות **'] = kerev
        # ══ ** וספר היסוד בפרטות — ופריט 1036 ** ══ — ובלשון הבעלים: «לקשר כל 'הערות על'
        #    לתיבת הספר שעליו, בפרטות [ולא רק למדף ולמשפחה]». הקורפוס נושא `base_book_id`
        #    (החלון הראשי); והתיבה מקבלת `baseT` — כותר רשומת ספר היסוד כלשונו — והדף
        #    מוצא את התיבה שהוא בה (כספר או ככרך), ולא כל תיבה ששמה דומה.
        byid = {r.get('id'): r for r in RECS if isinstance(r, dict)}
        BASE = {}
        for r in RECS:
            if isinstance(r, dict) and r.get('base_book_id') is not None:
                b = byid.get(r.get('base_book_id')) or {}
                bt = nz(b.get('title')) or nz(r.get('base_book_title'))
                if bt:
                    BASE[nz(r.get('title'))] = bt
        kb = 0
        for e in doc['entries']:
            pts = [nz(x.get('t')) for x in (e.get('parts') or [])]
            bt = BASE.get(nz(e.get('title'))) or next((BASE[p] for p in pts if p in BASE), '')
            if bt:
                e['baseT'] = bt
                kb += 1
        kn['** ותיבות שספר היסוד שלהן בפרטות (baseT) — ופריט 1036 **'] = kb
        # ══ ** «נכתב עליו» — מובאות «פליטת ספרים» שהוסרו מן הספרייה ** ══ — פריטים 1175 · 1213.
        #    **הוראת הבעלים, 18.10 (דרך חלון ה-PR-ים):** *«את כל מה שהוסר — תשמור אצלנו ותדאג שייכלל בתוסף, בכפתור
        #    הנפתח "נכתב עליו" המקביל ל"מן ההקדמה"»*. **הנתון בקורפוס (`about_quotes`) ו-239 מעבירו ל-0.4** — וכאן
        #    הוא נארז: לתיבה — מכותרה ומכותרי כרכיה, **ללא כפילות** (מובאת «חומת אנך» זהה ב-35 כרכים, ונאמרת פעם
        #    אחת). **והצורה כמות שהיא** — `{text, cite}` למובאה · `{kind:'see_also', cite}` להפניית «וע"ע» —
        #    **והצבע והעיצוב בדף.** ואין נגיעה בנוסח: הציטוט כלשונו.
        import urllib.parse as _up

        def _dl2arr(u):
            """קישור `otzaria://open/book/B?index=L&m=…` ← `[B, L, m]` — צורת המטען (שלב 2 בודק ומתקן לפיה)."""
            mo = re.match(r'otzaria://open/book/(\d+)\?index=(\d+)(?:&m=(.*))?$', str(u or ''))
            return [int(mo.group(1)), int(mo.group(2)), _up.unquote(mo.group(3) or '')] if mo else None
        ka = 0
        for e in doc['entries']:
            seen, keys = [], set()
            for t in [nz(e.get('title'))] + [nz(x.get('t')) for x in (e.get('parts') or [])]:
                for q in (V4.get(t) or {}).get('about_quotes') or []:
                    k = (q.get('kind') or 'quote', q.get('text') or '', q.get('cite') or '')
                    if k in keys:
                        continue
                    keys.add(k)
                    o = {'cite': q.get('cite') or ''}
                    if q.get('kind') == 'see_also':
                        o['kind'] = 'see_also'
                    elif q.get('kind') == 'link_only' and q.get('u'):
                        o['kind'] = 'link'            # ** 1348: הציון הפעיל לבדו (`fillAq` מכיר `link`) **
                    else:
                        o['text'] = q.get('text') or ''
                        if q.get('more') and o['text']:
                            o['text'] = o['text'].rstrip() + ' …'      # ** 1348: ייתכן שנמשך מעבר למובאה **
                    # ** 1348: הקישור הפעיל והמקבילות עוברים; מקור ראשוני מהימן (`grade: black`) — בשחור (`l: b`) **
                    _u3 = _dl2arr(q.get('u'))
                    if _u3 and o.get('kind') != 'see_also':
                        o['u'] = _u3
                        _p3 = [[x[0], _dl2arr(x[1])] for x in (q.get('p') or []) if _dl2arr(x[1])]
                        if _p3:
                            o['p'] = _p3
                    if q.get('grade') == 'black':
                        o['l'] = 'b'
                    seen.append(o)
            if seen:
                e['aq'] = seen
                ka += 1
        kn['** ותיבות שנושאות «נכתב עליו» — ופריטים 1175 · 1213 **'] = ka
        # ══ ** «מדף המחבר» — מחבר גדול שאין לו מדף בספרייה ** ══ — הכרעת הבעלים, 18.10:
        #    *«אצלנו ודאי צריך להיות להם מדף, גם אם בספרייה הספרים שלהם מחולקים בפרישה רוחבית בגלל שהם מפרשים על התורה ועל
        #    הנ"ך ועל המשנה ועל התלמוד.»* **הנתון — `data/author_madaf.json` (הראשי כותבו, אחר אישור גליון ריכוז המידע):**
        #    רשימה של `{author, name, text}`; **`author` — שורת המחבר כלשונה בקורפוס.** והתיבה נושאת `ad` (אינדקס), והמסמך
        #    `authorShelves` (`[{n, t}]`). **אין הקובץ — אין דבר, והמניין אפס.** `BLA_AUTHOR_MADAF` — נתיב אחר (לבדיקה).
        #    **והכרעת הבעלים, 19.10:** *«קודם כל תבנה את המדפים. אחר כך יש לסדר בהם את המידע מנוסח היטב.»* **והנתונים בתיקיית ההחלה
        #    `גירסת ביקורת/מדפי מחברים — להחלה (19.10)/`** (החלון הראשי יעתיקם אל `data/`; **ועד אז — משם, וקובץ ב-`data/` גובר**).
        #    **ו-`also` — צורות נוספות של שורת המחבר** (הראשל"צ: «שליט"א» בקורפוס כיום, ו«זצ"ל» אחר תיקון הראשי).
        kas = 0
        _stage = os.path.join(ROOT, 'גירסת ביקורת', 'מדפי מחברים — להחלה (19.10)')
        _am = os.environ.get('BLA_AUTHOR_MADAF')
        if not _am:
            _am = os.path.join(ROOT, 'data', 'author_madaf.json')
            if not os.path.exists(_am):
                _am = os.path.join(_stage, 'author_madaf.json')
        if os.path.exists(_am):
            _amd = json.load(io.open(_am, encoding='utf-8'))
            if isinstance(_amd, dict):
                _amd = _amd.get('shelves') or []
            _mk = re.compile('[' + chr(0x2060) + '-' + chr(0x2064) + ']')
            _kk = lambda s: nz(_mk.sub('', str(s or '')))
            _ai, _as = {}, []
            for x in _amd:
                if x.get('author') and x.get('text'):
                    for _au in [x['author']] + list(x.get('also') or []):
                        _ai[_kk(_au)] = len(_as)
                    _as.append({'n': nz(x.get('name')), 't': str(x['text'])})
            for e in doc['entries']:
                i = _ai.get(_kk(e.get('author')))
                if i is not None:
                    e['ad'] = i
                    kas += 1
            if _as:
                doc['authorShelves'] = _as
        kn['** ותיבות שנושאות «מדף מחבר» משלנו — הכרעת הבעלים, 18.10 **'] = kas
        kn['** ומדפי מחבר חדשים בנתון — ולא רק התיבות **'] = len(doc.get('authorShelves') or [])
        # ══ ** רשת העמודים — «פתח באוצר החכמה» בעמוד המתאים ** ══ — ופריט 1179. **הבעלים, 19.10:** *«לאחר שהתקבל ב-PR על הקישור
        #    לעמוד באוצר החכמה — אפשר להתקדם עם הכללתו בתוסף.»* **(PR #2689 מוזג ב-`dev`, 19.10 04:45 UTC: `reader.openBook` עם
        #    `external: {provider:'otzar', id}` ו-`index` חיובי = מספר העמוד, מבוסס-1.)** **הנתון — בסיס רשת העמודים
        #    (`גירסת ביקורת/1179 — רשת עמודים — בסיס/books/<oz>.json`, 275 ספרים ברורים), בצורה דחוסה: לכל ספר
        #    `[שורה₀, עמוד₀, שורה₁, עמוד₁, …]` — תחילת כל ריצת עמוד («העמוד המומלץ לפתיחה»).** **ורק לתיבה שמזהה האוצר שלה
        #    (`oz`) זהה למזהה שבבסיס** — שהעמוד נקוב לפי המהדורה שנמדדה, ולא לפי מהדורה חדשה יותר. `BLA_PGNET` — תיקייה אחרת.
        kpg = kpg_skip = 0
        _bd = os.environ.get('BLA_PGNET') or os.path.join(ROOT, 'גירסת ביקורת', '1179 — רשת עמודים — בסיס', 'books')
        if os.path.isdir(_bd):
            _ozs = {e.get('oz') for e in doc['entries'] if e.get('oz')}
            _net = {}
            for _fn in sorted(os.listdir(_bd)):
                if not _fn.endswith('.json'):
                    continue
                _d = json.load(io.open(os.path.join(_bd, _fn), encoding='utf-8'))
                _oz = _d.get('oz')
                if _oz not in _ozs:
                    kpg_skip += 1
                    continue
                _runs, _last = [], None
                for _ln in sorted(_d.get('lines') or [], key=lambda z: z[0]):
                    if _ln[6] != _last:
                        _runs.extend([int(_ln[0]), int(_ln[6])])
                        _last = _ln[6]
                if _runs:
                    _net[str(_oz)] = _runs
            if _net:
                doc['pgNet'] = _net
                kpg = len(_net)
        kn['** ספרים נושאי רשת עמודים לפי מזהה אוצר החכמה שבתוסף — ופריט 1179 **'] = kpg
        kn['** ספרי הבסיס שמזהה האוצר שלהם אינו בתוסף (נשארים בלא עמוד) **'] = kpg_skip
        # ══ ** ורווח בין מקטעי השחור · האפור · החום ** ══ — הוראת הבעלים, 18.10:
        #    *«הידבקות הנקודה היא בגלל הצירוף בין השחור — אפור — חום. כנראה חסר בהדבקה שם תו ריווח.»*
        #    **ונמדד בארכיון 0.10.28:** 340 «.(» בתוך 326 תיבות — **ולא בקורפוס** (אפס בהגדרות); המקור: `harkava.mumar()`
        #    מחזיר `(הדפוס שבידינו …)` ו-260 · 239 · 260b מצמידים אותו בלא רווח (`_sfx += harkava.mumar(…)`).
        #    **והראשי תיקן את השורש (18.10, קומיט 364e7bf5: 260 מצמיד עם רווח, `_sof` מדלג על סימוני האפור).** ונמדד בבניית בדיקה
        #    בלא התיקון שלי (`BLA_RIVUCH=1`): «.(» ← 0 · «..» ← 1 (בנוסח הקורפוס עצמו) — **ונשארו 24 הדבקות אחרות ב-20 תיבות**
        #    (מקטע «אין לנו הגדרה שלמה…» 11 · «חובר…» · «נדפס בחיי…» · פתיחת מובאה) — **ולפיכך התיקון שלי נשאר כרשת ביטחון**,
        #    והמניין למטה מראה כמה הוא תפס (אמור להצטמק ל-0 כשהראשי יתקן גם אותן). תיקון בשעת האריזה, ובלא נגיעה בנוסח:
        #    רווח אחד בין סוף משפט (או סוגר מקטע) לבין פותח המקטע הבא, ובין סוגר מקטע לפותח מקטע.
        #    `BLA_RIVUCH=1` מכבה.
        _opn = chr(0x2061) + chr(0x2062)
        _cls = chr(0x2063) + chr(0x2064)
        _g1 = re.compile('([.!?)\\]»"\'][' + _cls + ']*)([' + _opn + '])')
        _g2 = re.compile('([' + _cls + '])([' + _opn + '])')
        # ** ונקודה כפולה בין מקטעים ** — `.⁣.⁣` (נקודה, סוגר מקטע, נקודה): `harkava._sof` בודק את התו האחרון של
        #    מקטע שכבר נסגר ב-⁣ (ואינו בפיסוק), ומוסיף נקודה שנייה — ונמדד: «..» גלוי ב-475 תיבות בארכיון 0.10.28 (בקורפוס: 1).
        #    **והשורש ב-`_sof` (הראשי)**; וכאן — מסירים את השנייה, ובלא לגעת בסוגרי המקטע (נשארים כמות שהם).
        _g3 = re.compile('(?<![.])(\\.[' + _cls + ']+)\\.(?=[' + _cls + '])')
        # ** ושתי נקודות בתוך מקטע ** — `ועוד..⁣` ו-`..(הדפוס`: רק כשאחריהן סוגר מקטע, פותח מקטע או «(» — מן ההרכבה.
        #    **ושתי נקודות בלב הנוסח עצמו** (אחת בקורפוס: «הוא.. נחל») — אינן שלי, ונמסרות לראשי.
        _g4 = re.compile('(?<![.])\\.\\.(?=[' + _opn + _cls + '(])')
        # ** והציון «(הדפוס שבידינו …)» הצמוד לנקודה שלפניו גם בלא סימון מקטע ביניהם **
        _g5 = re.compile('(?<=[.!?])\\((?=הדפוס שבידינו)')
        kr = 0
        if os.environ.get('BLA_RIVUCH') != '1':
            def _rv(s):
                s2 = _g4.sub('.', _g3.sub(r'\1', s))
                s2 = _g2.sub(r'\1 \2', _g1.sub(r'\1 \2', s2))
                return _g5.sub(' (', s2)
            for e in doc['entries']:
                for f in ('definition',):
                    v = e.get(f)
                    if isinstance(v, str) and v:
                        w = _rv(v)
                        if w != v:
                            e[f] = w
                            kr += 1
                for x in e.get('parts') or []:
                    for f in ('d', 's'):
                        v = x.get(f)
                        if isinstance(v, str) and v:
                            w = _rv(v)
                            if w != v:
                                x[f] = w
                                kr += 1
        kn['** ומקטעים שהודבקו בלא רווח ונוסף להם — הוראת הבעלים, 18.10 **'] = kr
        # ══ ** שני פגמים שנתפסו בכרטיס «כתבי האר"י וחיים ויטאל» ** ══ — הבעלים, 19.10: *«איך נשארה החרפה הזאת? לאן היא מיוחסת?»*
        #    **א · «( [האריז"ל)]»** — תוצר `197_kinuy_besograyim` (סימון `_תוקן_197`) על כינוי שכבר בסוגריים עגולים: הכינוי נכנס ל«[…» והסוגר העגול
        #    נשאר אחריו. **ונמדד: רשומה אחת בלבד בקורפוס (7543; `definition` ו-`short_definition`)** ← «[האריז"ל]». **התיקון בקורפוס — בידי הראשי; וכאן רשת.**
        #    **ב · «וכתבים הוא.»** — משפט אפור של `402_mah_hu` (`data/mah_hu_afor.json`, `'ו%s הוא.' % צורה`): **101 רשומות, וכולן «ופסקים הוא.» ·
        #    «וחידושים הוא.» ·…** — ריבוי + «הוא» אינו עברית, והבעלים לא אישר את התבנית (402 מנה רשומות ולא בדק את המשפט). **הוסרו מן התוסף עד
        #    שיכריע בנוסח** (אפור ממילא — אינו מאומת); `BLA_MAHHU=1` מחזיר.
        _brk = re.compile(r'\(\s*\[([^\[\]()]{1,50})\)\]')
        _forms = set()
        try:
            _mhd = json.load(io.open(os.path.join(ROOT, 'data', 'mah_hu_afor.json'), encoding='utf-8')).get('rows') or {}
            for _x in (_mhd.values() if isinstance(_mhd, dict) else _mhd):
                # הערך — מחרוזת «⁢ו<צורה> הוא.⁣» (בסימוני אפור); מוצאים את הצורה
                _s = str(_x).strip(chr(0x2062) + chr(0x2063) + ' ')
                if _s.startswith('ו'):
                    _s = _s[1:]
                if _s.endswith(' הוא.') and 2 <= len(_s) - len(' הוא.') <= 30:
                    _forms.add(_s[:-len(' הוא.')])
        except Exception:
            _forms = set()
        _mh = None
        if _forms and os.environ.get('BLA_MAHHU') != '1':
            _mh = re.compile('\\s?' + chr(0x2062) + 'ו?(?:' + '|'.join(re.escape(f) for f in sorted(_forms, key=len, reverse=True))
                             + ') הוא\\.' + chr(0x2063))
        kb = kh = 0

        def _fix2(s):
            nonlocal kb, kh
            s1, nb = _brk.subn(r'[\1]', s)
            kb += nb
            if _mh is not None:
                s1, nh = _mh.subn('', s1)
                kh += nh
            return s1
        for e in doc['entries']:
            for f in ('definition', 'sd'):
                v = e.get(f)
                if isinstance(v, str) and v:
                    w = _fix2(v)
                    if w != v:
                        e[f] = w
            for x in e.get('parts') or []:
                for f in ('d', 's'):
                    v = x.get(f)
                    if isinstance(v, str) and v:
                        w = _fix2(v)
                        if w != v:
                            x[f] = w
        kn['** וסוגריים משובשים «( [X)]» שתוקנו — 197 **'] = kb
        kn['** ומשפטי «צורה הוא.» שהוסרו — 402, ותבנית אינה עברית **'] = kh
        # ══ ** גרש בודד — מובאה שראשה נמחק ** ══ — הבעלים, 19.10: *«כל מקום שנמחקה תחילת המשפט… נשאר רק גרש מסיים. בהשערה אפשר להשלים — פשוט להוסיף גרש.»*
        #    **נמדד: 89 רשומות בקורפוס (definition; ו-119 short_definition), 42 שורות בקובץ הספרייה, 22 תיבות בתוסף 0.10.29.** **ונבדק במקור («שם הגדולים» ו«סדר הדורות»,
        #    `data/shem_hagedolim.json`, שדה `first`): ב-48 מ-89 המקור נפתח בגרש צמוד לקטע — והשלמה = «'» בלבד (שחזור מדויק); ב-37 הקטע מתחיל בעומק מובאה — «'... »; ב-4 הקטע
        #    אינו נמצא — «'... » (ברירת מחדל זהירה).** **התיקון בקורפוס ובספרייה — בידי הראשי וחלון ה-PR-ים (`orphan_fixes.json`); וכאן — רשת.** `BLA_ORPHAN=1` מחזיר.
        kor = 0
        if os.environ.get('BLA_ORPHAN') != '1':
            _niq = re.compile('[' + chr(0x591) + '-' + chr(0x5c7) + ']')
            _nqo = lambda s: re.sub(r'\s+', ' ', _niq.sub('', str(s or '')).replace(chr(0x5f4), '"').replace(chr(0x201d), '"').replace(chr(0x201c), '"').replace(chr(0x5f3), "'").replace(chr(0x2019), "'")).strip()
            _srows = []
            try:
                for _x in json.load(io.open(os.path.join(ROOT, 'data', 'shem_hagedolim.json'), encoding='utf-8')).get('rows') or []:
                    _srows.append((_nqo(_x.get('first')), _nqo(_x.get('body'))))
            except Exception:
                _srows = []
            _SRCP = r"(?:שם הגדולים|סדר הדורות|פליטת ספרים|פליטת סופרים|נתינת הדורות|שנות דור|המכלול|מערכת|הקדמת|שער|מבוא)"
            _ORPH = re.compile(r"(?<=[א-ת])['’]\s*\((?=" + _SRCP + ")")
            _OPN = re.compile(r"(?:(?<=[\s(\[{«])|^)['’‘](?=[א-תA-Za-z\"])")
            _MK3 = re.compile('[' + chr(0x2060) + '-' + chr(0x2064) + ']')

            def _prefix(seg):
                frag = _nqo(seg)[:30]
                for f, b in _srows:
                    i = f.find(frag)
                    if i >= 0:
                        return "'" if (i == 1 and f[:1] == "'") else "'... "
                    if frag in b:
                        return "'... "
                return "'... "

            def _fix_orph(s):
                nonlocal kor
                t = _MK3.sub('', s)
                segs = []
                for m_ in _ORPH.finditer(t):
                    head = t[:m_.start() + 1]
                    starts = [x.end() for x in re.finditer(r'(?:[.!?]|#)\s+', head)]
                    seg = head[(starts[-1] if starts else 0):]
                    if '«' in seg or _OPN.search(seg):
                        continue
                    segs.append(seg)
                pos = 0
                for seg in segs:
                    i = s.find(seg[:25], pos)
                    if i < 0:
                        continue
                    pre = _prefix(seg)
                    s = s[:i] + pre + s[i:]
                    pos = i + len(pre) + len(seg[:25])
                    kor += 1
                return s
            for e in doc['entries']:
                for f in ('definition', 'sd'):
                    v = e.get(f)
                    if isinstance(v, str) and v:
                        w = _fix_orph(v)
                        if w != v:
                            e[f] = w
                for x in e.get('parts') or []:
                    for f in ('d', 's'):
                        v = x.get(f)
                        if isinstance(v, str) and v:
                            w = _fix_orph(v)
                            if w != v:
                                x[f] = w
        kn['** וגרשים בודדים — מובאה שראשה נמחק, והושלם גרש פותח **'] = kor
        return doc, kn
    m.ichud_doc = ichud_doc

    # ══ ** ריכוז המידע על המחבר — נוסף לנוסח המדפים הקיימים ** ══ — הכרעת הבעלים, 19.10: *«במקום שלא כתבתי נוסח ולא הערה — אני
    #    מאשר את הצעתך בטור ההצעה»* (ורמב"ם — נוסחו שלו). **הנתון — `madaf_kayamim_additions.json` בתיקיית ההחלה, `[{path, name,
    #    addition}]`; ו`BLA_MADAF_ADD` — נתיב אחר (לבדיקה).** **ונעשה אחר `madaf_shel`** — שבו נבנה `madafDef` (אחר `ichud_doc`).
    #    **הוספה — אחרי נוסח המדף, בפיסקה חדשה (`\n`); ואם כבר כלולה בו (שהראשי החיל בשכבת המדפים) — אינה נוספת שנית; ונתיב שאינו
    #    במטען — נמנה ומודפס.** **ואינו נוגע בשכבת המדפים שבנתונים.**
    _msh = m.madaf_shel

    def madaf_shel(doc):
        n = _msh(doc)
        # ══ ** ארבעת מדפי העל — שכבת המדפים שאושרה (1008) גוברת על שכבת השיחה הישנה (1003)** ══ — פריט 1352, 3.11. **השורש:** `260` נוטל את שכבת
        #    השיחה (`1003`, הגבוהה) מעל `1008`; והראשי החיל את נוסח PR 740 ב-`1008` בלבד (`1343_madafim_mirror.py`) — ושלושה מארבעת המדפים (משנה ·
        #    תלמוד בבלי · תוספתא) הוסתרו בידי הנוסח הישן שב-`1003`. **כאן, על ארבעת המפתחות בלבד:** `text` ו-`short` מן `1008`. הרצה שנייה — אפס, וכשהראשי
        #    יתקן את `1003` — יוצא אפס מעצמו. **`BLA_MADAF_1352=1` מחזיר.** שאר המפתחות שבהם `1003` שונה מ-`1008` (120) — כמות שהם: נבדק בהיסטוריית הגית (`1352 — היסטוריית שתי השכבות — מי מאוחר.json`) ו-`1003` שונה בכולם מאוחר מ-`1008` — הכרעות שיחה מכוונות.
        _k52 = {'הוחלף': 0, 'כבר זהה': 0, 'נתיב שאינו במטען': 0}
        if os.environ.get('BLA_MADAF_1352') != '1' and doc.get('madafDef'):
            _l52 = json.load(io.open(os.path.join(ROOT, 'data', '1008_madafim_muasharot.json'), encoding='utf-8'))
            _b52 = {m._madaf_norm(k): k for k in doc['madafDef']}
            _c52 = lambda s: re.sub(r'\s+', ' ', re.sub('[⁡-⁤]', '', str(s or ''))).strip()
            for _n52 in ('משנה', 'תלמוד בבלי', 'תלמוד ירושלמי', 'תוספתא'):
                _w52 = _l52.get(_n52) or {}
                _kk52 = _b52.get(m._madaf_norm(_n52))
                if not _w52.get('text') or _kk52 is None:
                    _k52['נתיב שאינו במטען'] += 1
                    continue
                _v52 = doc['madafDef'][_kk52]
                _cur52 = {'text': _v52, 'short': ''} if isinstance(_v52, str) else _v52
                if _c52(_cur52.get('text')) == _c52(_w52.get('text')) and _c52(_cur52.get('short')) == _c52(_w52.get('short')):
                    _k52['כבר זהה'] += 1
                    continue
                _cur52['text'] = str(_w52['text']).strip()
                _cur52['short'] = str(_w52.get('short') or '').strip()
                doc['madafDef'][_kk52] = _cur52
                _k52['הוחלף'] += 1
        for _a52, _b52n in _k52.items():
            print('  %6d  ** ארבעת מדפי העל (1352) — %s **' % (_b52n, _a52))
        kad = {'נוספו': 0, 'כבר כלולים': 0, 'נתיב שאינו במטען': 0}
        _aa = os.environ.get('BLA_MADAF_ADD') or os.path.join(
            ROOT, 'גירסת ביקורת', 'מדפי מחברים — להחלה (19.10)', 'madaf_kayamim_additions.json')
        if os.path.exists(_aa) and doc.get('madafDef'):
            _byn = {m._madaf_norm(k): k for k in doc['madafDef']}
            for x in json.load(io.open(_aa, encoding='utf-8')):
                k = _byn.get(m._madaf_norm(x.get('path')))
                if k is None:
                    kad['נתיב שאינו במטען'] += 1
                    print('   ** נתיב שאינו במטען: ' + str(x.get('path')) + ' **')
                    continue
                _v = doc['madafDef'][k]
                cur = _v if isinstance(_v, str) else (_v.get('text') or '')
                add = str(x.get('addition') or '').strip()
                if not add:
                    continue
                if add in cur:
                    kad['כבר כלולים'] += 1
                    continue
                _new = (cur + chr(10) + add).strip()
                if isinstance(_v, str):
                    doc['madafDef'][k] = _new
                else:
                    _v['text'] = _new
                kad['נוספו'] += 1
        for _k, _v in kad.items():
            print('  %6d  ** מדפים קיימים שנוסף להם ריכוז המידע — %s **' % (_v, _k))
        # ══ ** נוסח ספריא שנותר בקורפוס — אינו מוצג בתוסף ** ══ — הבעלים, 19.10, על כרטיס «כתבי האר"י וחיים ויטאל»: *«החרפה היא שנשאר כתוב הנוסח
        #    המקולקל של ספרייא… וכל הנוסח משלהם, בסגנונו ובמהותו. והרי השמות האלה והמדפים האלה עצמם הוגהו על ידינו.»* **הוראה קבועה (15.10): «לא להשאיר
        #    שום נוסח ספרייא».** **נמדד: 29 רשומות בקורפוס נושאות `source_type` «תיאור קטלוג אוצריא/ספריא (מלוטש)»** — 18 מהן «לא הורכב» (בלא מחבר מזוהה: צמתי
        #    קטגוריה ישנים כ«אחרונים» · «ברסלב» · «ספרות עזר»), ו-6 מוחזקות (נדה). **צומת «כתבי האר"י וחיים ויטאל» הוא העתק ישן של המדף «כתבי האר״י ורבי חיים ויטאל»
        #    (שהוגה) — בשם הקודם, ונוסחו נוסח הקטלוג; ולפיכך נוסח המדף שלנו (1008) תחתיו.** **ואחרות — ללא הגדרה עד שיורכב נוסח (הראשי).** `BLA_SEFARIA_HIDE=1` מחזיר.
        ks = kh2 = 0
        hidden_titles = []
        if os.environ.get('BLA_SEFARIA_HIDE') != '1':
            _nq = lambda s: re.sub(r'\s+', ' ', str(s or '').replace('״', '"').replace('”', '"').replace('“', '"').replace('׳', "'")).strip()
            _mk2 = re.compile('[' + chr(0x2060) + '-' + chr(0x2064) + ']')
            _rc = json.load(io.open(os.path.join(ROOT, 'data', 'records_final.json'), encoding='utf-8'))
            _rc = (_rc.get('records') or list(_rc.values())) if isinstance(_rc, dict) else _rc
            _sef = {}
            for _r in _rc:
                if 'ספריא' in str(_r.get('source_type')) and _r.get('definition'):
                    _sef.setdefault(_nq(_r.get('title')), []).append(_nq(_mk2.sub('', _r['definition']))[:20])
            _bn = {m._madaf_norm(k): k for k in (doc.get('madafDef') or {})}
            _own = {'כתבי האר"י וחיים ויטאל': 'קבלה/כתבי האר״י ורבי חיים ויטאל'}   # צומת ישן של מדף שהוגה — נוסח המדף שלנו
            for e in doc['entries']:
                heads = _sef.get(_nq(e.get('title')))
                d0 = e.get('definition')
                if not heads or not isinstance(d0, str) or not d0:
                    continue
                if _nq(_mk2.sub('', d0))[:20] not in heads:
                    continue
                kk = _bn.get(m._madaf_norm(_own.get(_nq(e['title']), '')))
                if kk:
                    _vv = doc['madafDef'][kk]
                    e['definition'] = _vv if isinstance(_vv, str) else (_vv.get('text') or '')
                    ks += 1
                else:
                    e['definition'] = ''
                    kh2 += 1
                    hidden_titles.append(e['title'])
        print('  %6d  ** נוסח ספריא שנותר — הוחלף בנוסח המדף שלנו **' % ks)
        print('  %6d  ** נוסח ספריא שנותר — הוסתר עד שיורכב נוסח **' % kh2)
        if hidden_titles:
            print('         ' + ' · '.join(hidden_titles))
        # ══ ** שלוש רשתות הצגה — 20.10, מצילומי המסך של הבעלים ** ══ (הקורפוס בידי הראשי; וכאן — בשעת ההצגה בלבד, ועם דגל השבה)
        #    א · **צומת ישן של מדף — כותרו כשם המדף הנוכחי** (`BLA_GHOST=1` מחזיר): «כתבי האר"י וחיים ויטאל» ← «כתבי האר״י ורבי חיים ויטאל».
        #    ב · **מקטע אפור/חום שרובו כפל של מדף המחבר — יורד מן הספר** (`BLA_AUDUP=1` מחזיר): הבעלים, 19.10: «פרטים כלליים שאינם חשובים
        #        לעצם הלימוד בספר — שייכים רק למדף המחבר»; **המידע אינו אובד — הוא במדף המחבר** (נמדד בתוסף 0.10.30: 158 מקטעים ב-111 רשומות).
        #    ג · **«שות פרי עץ חיים» — ייחוסו הידוע: «רבני בית המדרש הגדול עץ חיים באמשטרדם», ולא רבי חיים ויטאל** (`BLA_PEC=1` מחזיר) — הבעלים, 20.10;
        #        והתיקון בקורפוס (רשומה 4243) — בידי הראשי.
        _n3 = {'צומת מדף שונה': 0, 'כפל מדף מחבר — מקטעים': 0, 'כפל מדף מחבר — רשומות': 0, 'ייחוס שו"ת פרי עץ חיים': 0}
        _nz = lambda x: re.sub(r'\s+', ' ', re.sub('[\u0591-\u05c7\u2060-\u2064]', '', str(x or '')).replace('״', '"').replace('׳', "'")).strip()
        if os.environ.get('BLA_GHOST') != '1':
            _gh = {'כתבי האר"י וחיים ויטאל': 'כתבי האר״י ורבי חיים ויטאל'}
            for e in doc['entries']:
                if _nz(e.get('title')) in _gh and not e.get('author'):
                    e['title'] = _gh[_nz(e['title'])]
                    _n3['צומת מדף שונה'] += 1
        if os.environ.get('BLA_AUDUP') != '1':
            import difflib
            _au = doc.get('authorShelves') or []
            _ss = lambda t: [x.strip() for x in re.split(r'(?<=[.!?])\s+', _nz(t)) if len(x.strip()) >= 25]
            _cache = {}
            for e in doc['entries']:
                ad, d = e.get('ad'), e.get('definition')
                if ad is None or not isinstance(d, str) or not re.search('[\u2061\u2062]', d):
                    continue
                try:
                    ad = int(ad)
                except Exception:
                    continue
                if not (0 <= ad < len(_au)):
                    continue
                st = _cache.get(ad)
                if st is None:
                    st = _cache[ad] = _ss(_au[ad].get('t') or '')
                if not st:
                    continue

                def _rep(mo, st=st):
                    gs = _ss(mo.group(1))
                    if gs and sum(1 for g in gs if max(difflib.SequenceMatcher(None, g, x, autojunk=False).ratio() for x in st) >= 0.9) * 2 >= len(gs):
                        _n3['כפל מדף מחבר — מקטעים'] += 1
                        return ''
                    return mo.group(0)
                nd = re.sub('[\u2062\u2061](.*?)[\u2063\u2064]', _rep, d, flags=re.S)
                if nd != d:
                    e['definition'] = re.sub(r' {2,}', ' ', nd).strip()
                    _n3['כפל מדף מחבר — רשומות'] += 1
        if os.environ.get('BLA_PEC') != '1':
            _pa = 'רבני בית המדרש הגדול עץ חיים באמשטרדם'
            for e in doc['entries']:
                if _nz(e.get('title')) == 'שות פרי עץ חיים' and 'ויטאל' in _nz(e.get('author')):
                    e['author'] = _pa
                    for _k in ('years', 'auKey', 'ad', 'period', 'yg'):
                        e.pop(_k, None)
                    if isinstance(e.get('definition'), str):
                        e['definition'] = re.sub(r'מאת רבי חיים[^.\u2062\u2063]*ויטאל זצ"ל', 'מאת ' + _pa, e['definition'])
                    _n3['ייחוס שו"ת פרי עץ חיים'] += 1
        for _k, _v in _n3.items():
            print('  %6d  ** רשתות הצגה 20.10 — %s **' % (_v, _k))
        # ══ ** שלוש רשתות נוספות — 31.10, מצילומי המסך של הבעלים («סדר הדורות באילן מעיד שההגדרות משובשות») ** ══
        #    א · **«דרך עץ חיים (רמח"ל)»** (`BLA_FOREIGN=1` מחזיר): ראש הגדרתו הוא תיאור «עץ החיים» של מהר"ם פאפירש ומהר"ש ויטאל
        #        («שם הגדולים», מערכת ב אות נג) — חיבור אחר; מוסתר עד שיורכב נוסח, והתיקון בקורפוס (רשומה 4043) — בידי הראשי.
        #    ב · **תקופה** (`BLA_PERIOD=1` מחזיר): «רבי אמנון ממגנצא» (ונתנה תוקף) · «רבנו משה הדרשן» · «רבי יעקב ב"ר חננאל סקילי» —
        #        ראשונים, ולא חז"ל (הראשי סימן «לבדיקה» את 3775; כאן — בהצגה בלבד).
        #    ג · **דיוויס — עורך הסידורים ואינו מחבר** (הבעלים, 20.10: «וכבר הכרענו שלא נחשב מחבר») (`BLA_DAVIS=1` מחזיר):
        #        18 רשומות — בלא שורת מחבר ובלא תקופה (הוא «חז"ל» בטעות).
        _n4 = {'הגדרה של חיבור אחר הוסתרה': 0, 'תקופה תוקנה': 0, 'דיוויס — שורת מחבר ירדה': 0}
        if os.environ.get('BLA_FOREIGN') != '1':
            for e in doc['entries']:
                if _nz(e.get('title')) == 'דרך עץ חיים (רמח"ל)' and isinstance(e.get('definition'), str) and e['definition'].strip():
                    e['definition'] = ''
                    _n4['הגדרה של חיבור אחר הוסתרה'] += 1
        if os.environ.get('BLA_EARLY_NETS') == '1' and os.environ.get('BLA_PERIOD') != '1':
            for e in doc['entries']:
                _a = _nz(e.get('author'))
                if e.get('period') in (1, '1') and any(_x in _a for _x in ('אמנון ממגנצא', 'משה הדרשן', 'חננאל סקילי')):
                    e['period'] = 5
                    _n4['תקופה תוקנה'] += 1
        if os.environ.get('BLA_EARLY_NETS') == '1' and os.environ.get('BLA_DAVIS') != '1':
            for e in doc['entries']:
                if 'דיוויס' in _nz(e.get('author')):
                    e['author'] = ''
                    for _k in ('years', 'auKey', 'ad', 'yg', 'period'):
                        e.pop(_k, None)
                    _n4['דיוויס — שורת מחבר ירדה'] += 1
                for _x in e.get('parts') or []:
                    if isinstance(_x, dict) and 'דיוויס' in _nz(_x.get('a')):
                        _x['a'] = ''
        #    ד · **כפל פנימי — מקטע אפור/חום שכולו כפל של השחור שבאותה הגדרה — יורד** (`BLA_DUPGREY=1` מחזיר). הבעלים, על «אבן עזרא»
        #        ועל «החיד"א»: «למה מופיעה כפילות בשחור ובאפור כל האורך?» — המובאה (או המשפטים) בשחור, ושוב באפור (מקטע של הזנב). **המידע
        #        אינו אובד — הוא נשאר בשחור**; הנמדד ב-0.10.30: 127 רשומות · 219 מקטעים. **הראש השחור אינו נגע, והמקטעים הם אחריו — ולפיכך
        #        היסטי `hkV` (מובאות ההקדמה) לא זזים.**
        _n4['כפל פנימי — מקטע אפור/חום שירד'] = 0
        if os.environ.get('BLA_EARLY_NETS') == '1' and os.environ.get('BLA_DUPGREY') != '1':
            import difflib as _dl
            _gs = re.compile('[\u2062\u2061](.*?)[\u2063\u2064]', re.S)
            _ss4 = lambda t: [x.strip() for x in re.split(r'(?<=[.!?])\s+', _nz(t)) if len(x.strip()) >= 15]
            for e in doc['entries']:
                d = e.get('definition')
                if not isinstance(d, str) or not _gs.search(d):
                    continue
                _bl = _nz(_gs.sub('', d))
                if not _bl:
                    continue
                _bs = _ss4(_bl)

                def _rep4(mo, _bl=_bl, _bs=_bs):
                    seg = _nz(mo.group(1))
                    if not seg:
                        return mo.group(0)
                    if len(seg) >= 15 and seg in _bl:
                        _n4['כפל פנימי — מקטע אפור/חום שירד'] += 1
                        return ''
                    gs = _ss4(seg)
                    if gs and all(max([_dl.SequenceMatcher(None, g, b, autojunk=False).ratio() for b in _bs] or [0]) >= 0.92 for g in gs):
                        _n4['כפל פנימי — מקטע אפור/חום שירד'] += 1
                        return ''
                    return mo.group(0)
                nd = _gs.sub(_rep4, d)
                if nd != d:
                    e['definition'] = re.sub(r' {2,}', ' ', nd).strip()
        for _k, _v in _n4.items():
            print('  %6d  ** רשתות הצגה 31.10 — %s **' % (_v, _k))
        return n
    m.madaf_shel = madaf_shel

    # ══ ** שני הרבדים — רובד החיבור ורובד המחבר ** ══ — פריט 1260 (תכנון 1238, `חלונות/1238-רבדים/תכנון.md`), ובהוראת הבעלים, 23.10:
    #    *«תבנה "מקור נפתח" כמו שצריך אחרי כל תיקוני הספרייה והקורפוס, עם החלוקה לשני הרבדים של המחברים והחיבורים.»*
    #    **הקוד — `1260 — רבדי החיבור והמחבר/rabadim.py`** (והעתק כלי 1238: `miyun.py` · `sidur.py`). **ובשעה האחרונה, על המטען הסופי:**
    #    **אחר כל הכותבים** (`kinuy_*` · `vav_rosh` · `shnim_kfulot` · ניקוי תווי הבקרה) ולפני ההטמעה בדף — ולפיכך נתפס ב-`json.dumps(doc)`
    #    היחיד של 260 (שורה 4672): `m.json` הוא מתווך שמחיל את הרבדים על ה-`doc` הסופי במקום, ומעביר הלאה. **ואין נגיעה בקורפוס.**
    #    כל משפט «מחבר» מובהק עובר אל חלונית המחבר (`authorShelves[ad].l`), «מאת רבי X» מתקצר לכינוי כשהחיתוך נקי, ונספח מחבר מופרד
    #    כשהראש נקי; **כל השאר כמות שהוא, ונוסח שנכשל בשימור חוזר כמו שהיה.** `BLA_RABADIM=1` מכבה הכל (כלל 23); `BLA_RABADIM_SHORT=1`
    #    בלא קיצור הכינוי; `BLA_RABADIM_SPLIT=1` בלא פיצול הנספח. **הדוח:** `גירסת ביקורת/1260 — מה עבר לרובד המחבר.xlsx`.
    RAB = {'rep': None}
    if os.environ.get('BLA_RABADIM') != '1':
        _rd = os.path.join(HERE, '1260 — רבדי החיבור והמחבר')
        if _rd not in sys.path:
            sys.path.insert(0, _rd)
        import rabadim as _rab
        _SEF = {nz(r.get('title')) for r in RECS if isinstance(r, dict) and 'ספריא' in str(r.get('source_type'))}
        _FL = {'short': os.environ.get('BLA_RABADIM_SHORT') == '1', 'split': os.environ.get('BLA_RABADIM_SPLIT') == '1'}

        class _JsonRabadim:
            def __getattr__(self, k):
                return getattr(json, k)

            def dumps(self, obj, *a, **kw):
                if (RAB['rep'] is None and isinstance(obj, dict) and 'entries' in obj
                        and 'pathTab' in obj and 'tabs' in obj):
                    RAB['rep'] = _rab.run(obj, sefaria_titles=_SEF, flags=_FL)
                    # ** «» אינו מוצג ללומד — פריט 1320: ההמרה בדף בשעת ההצגה; `BLA_1320=1` כותב `bla1320`, והדף אינו ממיר (כלל 23).
                    #    (הדגל עובר כאן, ולפיכך אינו פועל עם `BLA_RABADIM=1`.) **
                    if os.environ.get('BLA_1320') == '1':
                        obj['bla1320'] = 1
                    # ** המסגרת כאוצריא (פריט 1318, הדף החדש): `BLA_MASGERET=1` — הקלף והזהב כבתוסף הקודם **
                    if os.environ.get('BLA_MASGERET') == '1':
                        obj['blaMasgeret'] = 1
                    print()
                    print('  ## ו8 · שני הרבדים — רובד החיבור ורובד המחבר — פריט 1260')
                    for _k, _v in sorted(RAB['rep']['stats'].items(), key=lambda z: -z[1]):
                        print('  %6d  %s' % (_v, _k))
                    try:
                        _xp, _kept = _rab.write_report(RAB['rep'], obj,
                                                       os.path.join(WORK, '1260_rabadim_report.json'),
                                                       RABSHEET)
                        print('  נכתב:', os.path.relpath(_xp, ROOT), '· הכרעות שנשמרו', _kept)
                    except Exception as _e:
                        print('  ** הדוח לא נכתב — %s **' % _e)
                    # ══ ** ההעשרה — מסירות 25.10 (1264 · 1255 · 1252) ** ══ — `1260 — רבדי החיבור והמחבר/enrich.py`; `BLA_ENRICH=1` מכבה.
                    if os.environ.get('BLA_ENRICH') != '1':
                        import enrich as _enr
                        _er = _enr.run(obj, RECS, ROOT, m._madaf_norm,
                                       {'authors': os.environ.get('BLA_ENRICH_AUTHORS') == '1',
                                        'works': os.environ.get('BLA_ENRICH_WORKS') == '1',
                                        'shelves': os.environ.get('BLA_ENRICH_SHELVES') == '1',
                                        'chazal': os.environ.get('BLA_ENRICH_CHAZAL') == '1'})
                        RAB['enr'] = _er
                        print()
                        print('  ## ו9 · ההעשרה — מסירות 25.10 — פריט 1260')
                        for _k, _v in sorted(_er['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                        try:
                            io.open(os.path.join(WORK, '1260_enrich_report.json'), 'w', encoding='utf-8').write(
                                json.dumps({'stats': _er['stats'], 'why': _er['why']}, ensure_ascii=False, indent=1))
                        except Exception as _e:
                            print('  ** דוח ההעשרה לא נכתב — %s **' % _e)
                    # ══ ** שמות המחברים שהוכרעו — בלא להמתין לקורפוס ולא ל-PR ** ══ — הבעלים, 25.10: «כל מה שהחלטנו ואימתנו — מוחל בתוסף». `names_overlay.py`; `BLA_NAMES=1` מכבה.
                    if os.environ.get('BLA_NAMES') != '1':
                        import names_overlay as _nmo
                        _nr = _nmo.run(obj)
                        RAB['names'] = _nr
                        print()
                        print('  ## ו10 · שמות המחברים שהוכרעו — פריט 1260')
                        for _k, _v in _nr['stats'].items():
                            print('  %6d  %s' % (_v, _k))
                        try:
                            io.open(os.path.join(WORK, '1260_names_report.json'), 'w', encoding='utf-8').write(
                                json.dumps(_nr, ensure_ascii=False, indent=1))
                        except Exception as _e:
                            print('  ** דוח השמות לא נכתב — %s **' % _e)
                    # ══ ** שלוש רשתות על המטען הסופי — 31.10, מצילומי המסך של הבעלים ** ══ (אחר הרבדים, ההעשרה והשמות; לפני המסירות ו-`hk`):
                    #    א · **תקופה** (`BLA_PERIOD=1` מחזיר): «רבי אמנון ממגנצא» (ונתנה תוקף) · «רבנו משה הדרשן» · «רבי יעקב ב"ר חננאל סקילי» — ראשונים (5), לא חז"ל (1).
                    #        «סדר הדורות באילן מעיד שההגדרות משובשות» — הבעלים; הראשי סימן «לבדיקה» את 3775; כאן — בהצגה בלבד, והתיקון בקורפוס בידו (מכתב 1335).
                    #    ב · **דיוויס — עורך הסידורים ואינו מחבר** (הבעלים, 20.10) (`BLA_DAVIS=1` מחזיר): בלא שורת מחבר ובלא תקופה. (נמדד ב-0.11.3: אפס — הקורפוס כבר תוקן.)
                    #    ג · **כפל פנימי — מקטע אפור/חום שכולו כפל של השחור שבאותה הגדרה — יורד** (`BLA_DUPGREY=1` מחזיר): הבעלים, על «אבן עזרא» ו«החיד"א»:
                    #        «למה מופיעה כפילות בשחור ובאפור כל האורך?» **המידע נשאר בשחור; המקטעים הם אחר הראש, ולפיכך `hk` (המחושב אחר כך) נכון.**
                    if True:
                        import difflib as _dl
                        _nzf = lambda x: re.sub(r'\s+', ' ', re.sub('[\u0591-\u05c7\u2060-\u2064]', '', str(x or '')).replace('״', '"').replace('׳', "'")).strip()
                        _nf = {'תקופה תוקנה': 0, 'דיוויס — שורת מחבר ירדה': 0, 'כפל פנימי — מקטע אפור/חום שירד': 0}
                        _gsf = re.compile('[\u2062\u2061](.*?)[\u2063\u2064]', re.S)
                        _ssf = lambda t: [x.strip() for x in re.split(r'(?<=[.!?])\s+', _nzf(t)) if len(x.strip()) >= 15]
                        for _e in obj['entries']:
                            _a = _nzf(_e.get('author'))
                            if os.environ.get('BLA_PERIOD') != '1' and _e.get('period') in (1, '1') and any(
                                    _x in _a for _x in ('אמנון ממגנצא', 'משה הדרשן', 'חננאל סקילי')):
                                _e['period'] = 5
                                _nf['תקופה תוקנה'] += 1
                            if os.environ.get('BLA_DAVIS') != '1' and 'דיוויס' in _a:
                                _e['author'] = ''
                                for _k in ('years', 'auKey', 'ad', 'yg', 'period'):
                                    _e.pop(_k, None)
                                _nf['דיוויס — שורת מחבר ירדה'] += 1
                            if os.environ.get('BLA_DUPGREY') != '1':
                                _d = _e.get('definition')
                                if isinstance(_d, str) and _gsf.search(_d):
                                    _bl = _nzf(_gsf.sub('', _d))
                                    _bs = _ssf(_bl)

                                    def _repf(mo, _bl=_bl, _bs=_bs):
                                        seg = _nzf(mo.group(1))
                                        if not seg:
                                            return mo.group(0)
                                        if len(seg) >= 15 and seg in _bl:
                                            _nf['כפל פנימי — מקטע אפור/חום שירד'] += 1
                                            return ''
                                        gs = _ssf(seg)
                                        if gs and _bs and all(max(_dl.SequenceMatcher(None, g, b, autojunk=False).ratio() for b in _bs) >= 0.92 for g in gs):
                                            _nf['כפל פנימי — מקטע אפור/חום שירד'] += 1
                                            return ''
                                        return mo.group(0)
                                    _nd = _gsf.sub(_repf, _d)
                                    if _nd != _d:
                                        _e['definition'] = re.sub(r' {2,}', ' ', _nd).strip()
                        print()
                        print('  ## ו10א · רשתות הצגה על המטען הסופי — 31.10')
                        for _k, _v in _nf.items():
                            print('  %6d  %s' % (_v, _k))
                    # ══ ** מחבר אחד בשתי צורות — איחוד, 31.10 ** ══ — הבעלים: «קודם למצוא את כל השמות של מחבר אחד בשתי צורות [בוודאות שהם אחד, לא לטעות
                    #    ברבי יוסף דב סולובייציק — שם הם שני מחברים שונים]. ולאחד אותם.» **הנתון — `1260 — רבדי החיבור והמחבר/names_unify.json`**
                    #    (`author_dups.py`: רצף תיבות מסודר במפתח ההגייה — «אליקים ב"ר יצחק» ו«יצחק ב"ר אליקים» אינם מתאחדים; כינויים שונים, שנים שונות
                    #    ותקופה שונה — מפריעים; ודאי בלבד). **הישות מקבלת את שורת המחבר של הצורה העיקרית, את `auKey` שלה («שאר ספרי המחבר» במקום אחד),
                    #    ושנים/תקופה שחסרות לה; ומדף מחבר — רק אם אין לה (מדפים שונים נשארים, ונמנים).** `BLA_UNIFY=1` מחזיר.
                    if os.environ.get('BLA_UNIFY') != '1':
                        _uf = os.path.join(HERE, '1260 — רבדי החיבור והמחבר', 'names_unify.json')
                        _nu = {'צורות שאוחדו': 0, 'ישויות שאוחדו': 0, 'מדפי מחבר שונים — נשארו': 0, 'צורה שלא נמצאה במטען': 0, 'שורות מחבר שמפתחותיהן אוחדו (אותה שורה, סימני צבע שונים)': 0}
                        if os.path.exists(_uf):
                            _un = json.load(io.open(_uf, encoding='utf-8'))['unify']
                            _byau = collections.defaultdict(list)
                            for _e in obj['entries']:
                                if _e.get('author'):
                                    _byau[_nzf(_e['author'])].append(_e)
                            for _x in _un:
                                _src, _dst = _byau.get(_nzf(_x['from'])), _byau.get(_nzf(_x['to']))
                                if not _src or not _dst:
                                    _nu['צורה שלא נמצאה במטען'] += 1
                                    continue
                                _raw = collections.Counter(_e['author'] for _e in _dst).most_common(1)[0][0]
                                _ref = next(_e for _e in _dst if _e['author'] == _raw)
                                for _e in _src:
                                    _e['author'] = _raw
                                    if _ref.get('auKey') is not None:
                                        _e['auKey'] = _ref['auKey']
                                    for _k in ('years', 'yg', 'period'):
                                        if _e.get(_k) in (None, '', 0) and _ref.get(_k) not in (None, '', 0):
                                            _e[_k] = _ref[_k]
                                    if _ref.get('ad') is not None:
                                        if _e.get('ad') is None:
                                            _e['ad'] = _ref['ad']
                                        elif _e['ad'] != _ref['ad']:
                                            _nu['מדפי מחבר שונים — נשארו'] += 1
                                    _nu['ישויות שאוחדו'] += 1
                                _nu['צורות שאוחדו'] += 1
                            # אותה שורת מחבר (בלא סימני צבע) שנושאת כמה מפתחות — מפתח אחד («שאר ספרי המחבר» בשלמותם): קורקוס · המגיד מדובנא
                            _byau2 = collections.defaultdict(list)
                            for _e in obj['entries']:
                                if _e.get('author') and _e.get('auKey') is not None:
                                    _byau2[_nzf(_e['author'])].append(_e)
                            for _l in _byau2.values():
                                _ks = collections.Counter(_e['auKey'] for _e in _l)
                                if len(_ks) > 1:
                                    _top = _ks.most_common(1)[0][0]
                                    for _e in _l:
                                        _e['auKey'] = _top
                                    _nu['שורות מחבר שמפתחותיהן אוחדו (אותה שורה, סימני צבע שונים)'] += 1
                        print()
                        print('  ## ו10ב · מחבר אחד בשתי צורות — איחוד — 31.10')
                        for _k, _v in _nu.items():
                            print('  %6d  %s' % (_v, _k))
                    # ══ ** 1350 — מובאות מדף «לתוסף»** ══ — הבעלים, 2.11 («מה שכתבתי 'לתוסף'…») ו-4.11 («מובאות המדף — אני מאשר לך לכלול אותם»). **הנתון:**
                    #    `1350 — מובאות מדף לתוסף/madaf_aq_1350.json` (נוצר מגליון 1348, 14 שורות שהכרעתן «בתוסף» · «רק בתוסף» · «בתוסף - 'נכתב עליו'»; כל ציטוט
                    #    מאומת כלשונו מול שורת הספר). **נכנס ל-`madafDef[מדף].aq`** (כפתור «נכתב עליו» שבתיבת המדף), בלא כפל, ו`l: 'b'` רק למאומת; **לפני** המסירות,
                    #    שבדיקת הקישורים וכפל המובאות יחולו גם עליו. `BLA_MADAF_AQ_1350=1` מכבה.
                    _k50 = {'מובאות מדף שנוספו': 0, 'מובאות מדף שכבר היו': 0, 'מדף שאינו במטען': 0}
                    if os.environ.get('BLA_MADAF_AQ_1350') != '1':
                        _p50 = os.path.join(HERE, '1350 — מובאות מדף לתוסף', 'madaf_aq_1350.json')
                        if os.path.exists(_p50):
                            _md50 = obj.get('madafDef') or {}
                            _bn50 = {m._madaf_norm(k): k for k in _md50}
                            _nz50 = lambda s: re.sub(r'[^א-ת]', '', re.sub('[֑-ׇ]', '', str(s or '')))
                            for _x50 in json.load(io.open(_p50, encoding='utf-8'))['מובאות']:
                                _kk50 = _bn50.get(m._madaf_norm(_x50['shelf']))
                                if _kk50 is None:
                                    _k50['מדף שאינו במטען'] += 1
                                    print('   ** מדף שאינו במטען: ' + str(_x50['shelf']) + ' **')
                                    continue
                                _v50 = _md50[_kk50]
                                if isinstance(_v50, str):
                                    _v50 = _md50[_kk50] = {'text': _v50, 'short': ''}
                                _aq50 = _v50.setdefault('aq', [])
                                _ex50 = [a for a in _aq50 if _nz50(a.get('text')) == _nz50(_x50['text'])]
                                if _ex50:
                                    _k50['מובאות מדף שכבר היו'] += 1
                                    continue
                                _o50 = {'cite': _x50['cite'], 'text': _x50['text'], 'u': _x50['u']}
                                if _x50.get('verified'):
                                    _o50['l'] = 'b'
                                _aq50.append(_o50)
                                _k50['מובאות מדף שנוספו'] += 1
                    for _a50, _b50 in _k50.items():
                        print('  %6d  ** %s (1350) **' % (_b50, _a50))
                    # ══ ** 1347 — הזנב האפור והחום יוצא מתיבת החיבור, וכל פרט במקומו ** ══ — הוראת הבעלים, 2.11: «לאחר שהראש השחור השתנה אין טעם
                    #    שהזנב האפור והחום יהיה בתיבה הראשית. כל מידע צריך להיות במקום הראוי לו — מחבר, או חיבור כללי [במדף]. ובלי כפילות מיותרת.»
                    #    `1347 — הזנב והמדף/zanav.py` (הפירוט בראשו); על המטען הסופי, **לפני `hk`** (שמקומותיו נמדדים בנוסח). `BLA_ZANAV=1` מכבה הכל,
                    #    ו-`BLA_ZANAV_TAIL` · `_AUTHOR` · `_MADAF` · `_HK` — כל שלב לעצמו (כלל 23). הדוח: `work/1347_zanav_report.json`.
                    if os.environ.get('BLA_ZANAV') != '1':
                        _zd = os.path.join(HERE, '1347 — הזנב והמדף')
                        if _zd not in sys.path:
                            sys.path.insert(0, _zd)
                        import zanav as _zn
                        _znr = _zn.run(obj, RECS, ROOT, m._madaf_norm)
                        RAB['zanav'] = _znr
                        print()
                        print('  ## ו10ג · הזנב והמדף — פריט 1347')
                        for _k, _v in sorted(_znr['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                        try:
                            io.open(os.path.join(WORK, '1347_zanav_report.json'), 'w', encoding='utf-8').write(
                                json.dumps(_znr, ensure_ascii=False, indent=1))
                        except Exception as _e:
                            print('  ** דוח הזנב לא נכתב — %s **' % _e)
                    # ══ ** 1352 — ראש מן המדף: כרטיס שמדף נושא את שמו, והבעלים הכריע שנוסח המדף נכון ** ══ (`1352 — ראש מן המדף/head_from_shelf.json`; רשימה מפורשת).
                    #    **ההגדרה בכרטיס — הפסקה הראשונה של נוסח המדף שבנתיב ששמו כשם החיבור.** `BLA_HEAD_SHELF=1` מכבה. הרצה שנייה — «כבר זהה».
                    _kh52 = {'ראש שהוחלף בנוסח המדף': 0, 'ראש שכבר זהה לנוסח המדף': 0, 'אין מדף בשם החיבור': 0}
                    if os.environ.get('BLA_HEAD_SHELF') != '1':
                        _ph52 = os.path.join(HERE, '1352 — ראש מן המדף', 'head_from_shelf.json')
                        if os.path.exists(_ph52):
                            _nz52 = lambda s: re.sub(r'[״"׳\'\s־\-]', '', re.sub('[֑-ׇ⁡-⁤]', '', str(s or '')))
                            _tt52 = {_nz52(t['כותר']) for t in json.load(io.open(_ph52, encoding='utf-8'))['כותרים']}
                            _pt52, _pi52 = obj.get('pathTab') or [], obj.get('pathIdx') or []
                            _md52 = obj.get('madafDef') or {}
                            _bn52 = {m._madaf_norm(k): k for k in _md52}
                            for _i52, _e52 in enumerate(obj.get('entries') or []):
                                if _nz52(_e52.get('title')) not in _tt52 or _i52 >= len(_pi52) or not _pi52[_i52]:
                                    continue
                                _pp52 = _pt52[_pi52[_i52] - 1].split('/')
                                _sh52 = ''
                                for _j52 in range(len(_pp52), 0, -1):
                                    if _nz52(_pp52[_j52 - 1]) == _nz52(_e52.get('title')):
                                        _kv52 = _bn52.get(m._madaf_norm('/'.join(_pp52[:_j52])))
                                        _vv52 = _md52.get(_kv52) if _kv52 else None
                                        _tx52 = _vv52 if isinstance(_vv52, str) else ((_vv52 or {}).get('text') or '')
                                        if _tx52.strip():
                                            _sh52 = _tx52.split(chr(10))[0].strip()
                                            break
                                if not _sh52:
                                    _kh52['אין מדף בשם החיבור'] += 1
                                    continue
                                _c52 = lambda s: re.sub(r'\s+', ' ', re.sub('[⁡-⁤]', '', str(s or ''))).strip()
                                if _c52(_e52.get('definition')) == _c52(_sh52):
                                    _kh52['ראש שכבר זהה לנוסח המדף'] += 1
                                    continue
                                _e52['definition'] = _sh52
                                _kh52['ראש שהוחלף בנוסח המדף'] += 1
                    for _a52, _b52 in _kh52.items():
                        print('  %6d  ** %s (1352) **' % (_b52, _a52))
                    # ══ ** 1353ו (0.11.20) — הפרדת מידע המחבר מתיבת החיבור, ושכבת האפור שממתינה להכרעה ** ══ — הבעלים, 12.11 («תבנה»).
                    #    `1353ו — 0.11.20/stage1353.py`; **אחר `zanav` ו-1352, לפני `hk` ולפני המסירות**. הפרדה: `BLA_1353_AUTHOR=1` מכבה; האפור: `BLA_1353_GREY=1` מכבה.
                    #    האפור מורכב כאן בשעת הבנייה מ-`grey_layer_1353.json` (נקי מסימנים; כלל 12). הדוחות: `work/1353_author_report.json` · `work/1353_grey_report.json`.
                    _d1353 = os.path.join(HERE, '1353ו — 0.11.20')
                    if _d1353 not in sys.path:
                        sys.path.insert(0, _d1353)
                    import stage1353 as _st1353
                    if os.environ.get('BLA_1353_AUTHOR') != '1':
                        _r1353 = _st1353.separate_author(obj, _SEF)
                        RAB['a1353'] = _r1353
                        print()
                        print('  ## ו10ד · הפרדת מידע המחבר מתיבת החיבור — פריט 1353ו')
                        for _k, _v in sorted(_r1353['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                        io.open(os.path.join(WORK, '1353_author_report.json'), 'w', encoding='utf-8').write(
                            json.dumps(_r1353, ensure_ascii=False, indent=1))
                    if os.environ.get('BLA_1353_GREY') != '1':
                        _g1353 = _st1353.compose_grey(obj, os.path.join(_d1353, 'grey_layer_1353.json'))
                        RAB['g1353'] = _g1353
                        print()
                        print('  ## ו10ה · שכבת האפור — מה שממתין להכרעת הבעלים — פריט 1353ו')
                        for _k, _v in sorted(_g1353['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                        io.open(os.path.join(WORK, '1353_grey_report.json'), 'w', encoding='utf-8').write(
                            json.dumps(_g1353, ensure_ascii=False, indent=1))
                    # ** נוסחי המשניות כבקובץ הבעלים «לתיקון וסידור» (12.11), כולל הערותיו — שחור; אחר האפור, שלא יידרס. `BLA_1353_MISHNA=1` מכבה. **
                    if os.environ.get('BLA_1353_MISHNA') == 'old':   # ** מ-0.11.24 כבוי: נוסחי 1374 בקורפוס (`e9a9f3c7`), והשכבה הישנה הייתה דורסת אותם **
                        _m1353 = _st1353.apply_mishna(obj, os.path.join(_d1353, 'mishna_layer_1353.json'))
                        RAB['m1353'] = _m1353
                        print()
                        print('  ## ו10ו · נוסחי המשניות כבקובץ הבעלים — פריט 1353ו')
                        for _k, _v in sorted(_m1353['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                        io.open(os.path.join(WORK, '1353_mishna_report.json'), 'w', encoding='utf-8').write(
                            json.dumps(_m1353, ensure_ascii=False, indent=1))
                    # ══ ** 1353ז (0.11.21) — מה שנאסף ב-12.11 (1371 · 1372 · 1373), מוחל בתוסף בלבד ** ══ — הבעלים, 12.11: «אם להחיל בתוסף — מיידית».
                    #    `1353ז — 0.11.21/stage1353z.py` · הנתון `layer_0_11_21.json` (נקי מסימנים; האפור נעטף כאן בלבד — כלל 12). **א** נוסחי המדף של הבעלים — שחור:
                    #    `BLA_1353Z_SHELF=1` מכבה. **ב** עובדות ופסקאות מחבר — אפור: `BLA_1353Z_GREY=1` מכבה; `BLA_1353Z_SKIP=1371,1373` מדלג על חלון (למדידה).
                    _d1353z = os.path.join(HERE, '1353ז — 0.11.21')
                    if _d1353z not in sys.path:
                        sys.path.insert(0, _d1353z)
                    import stage1353z as _st1353z
                    _l1353z = os.path.join(_d1353z, 'layer_0_11_21.json')
                    if os.environ.get('BLA_1353Z_SHELF') != '1':
                        _s1353z = _st1353z.apply_shelf(obj, _l1353z, m._madaf_norm)
                        RAB['s1353z'] = _s1353z
                        print()
                        print('  ## ו10ז · נוסחי המדף של הבעלים (שחור) — פריט 1353ז')
                        for _k, _v in sorted(_s1353z['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                        io.open(os.path.join(WORK, '1353z_shelf_report.json'), 'w', encoding='utf-8').write(
                            json.dumps(_s1353z, ensure_ascii=False, indent=1))
                    if os.environ.get('BLA_1353Z_GREY') != '1':
                        _g1353z = _st1353z.apply_grey(obj, _l1353z)
                        RAB['g1353z'] = _g1353z
                        print()
                        print('  ## ו10ח · עובדות ופסקאות מחבר באפור (1371 · 1372 · 1373) — פריט 1353ז')
                        for _k, _v in sorted(_g1353z['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                        io.open(os.path.join(WORK, '1353z_grey_report.json'), 'w', encoding='utf-8').write(
                            json.dumps(_g1353z, ensure_ascii=False, indent=1))
                    if os.environ.get('BLA_1353Z_NAMES') != '1':
                        _n1353z = _st1353z.fix_shelf_names(obj)
                        RAB['n1353z'] = _n1353z
                        print()
                        print('  ## ו10ט · שמות מדפי מחבר: «רבנו» לראשי התיבות — פריט 1353ז (13.11)')
                        for _k, _v in sorted(_n1353z['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                    if os.environ.get('BLA_SELA') != '1':
                        _sl = _st1353z.apply_sela(obj, os.path.join(HERE, '1353יח — סלע בראשית', 'sela_layer.json'))
                        print()
                        print('  ## ו10ס · «סלע בראשית» — הנוסח המתוקן של הבעלים (19.11): ספרי המקרא והמדפים')
                        for _k, _v in sorted(_sl['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                    if os.environ.get('BLA_QBOX') != '1':
                        _qbx = _st1353z.apply_qbox(obj, os.path.join(HERE, '1353יח — סלע בראשית', 'qbox.json'))
                        print()
                        print('  ## ו10צ · מובאה במסגרת עדינה אחר הארוך (שופטים ב) — פריט 1353יח')
                        for _k, _v in sorted(_qbx['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                    if os.environ.get('BLA_1374_PN') != '1':
                        _m1374 = _st1353z.apply_mishna_pn(obj, os.path.join(ROOT, 'data', '1374_pratim_nosafim_mishna.json'),
                                                         os.path.join(ROOT, 'data', 'records_final.json'))
                        print()
                        print('  ## ו10ל · נוסחי המשנה — חטיבות מודגשות ופרטים נוספים בתפריט נפתח — פריט 1374 (13.11)')
                        for _k, _v in sorted(_m1374['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                    if os.environ.get('BLA_1353Y_CPATH') != '1':
                        _c1353y = _st1353z.fix_collective_path(obj)
                        print()
                        print('  ## ו10נ · נתיב כרטיס כולל (תרגום יונתן) — פריט 1353י (13.11)')
                        for _k, _v in sorted(_c1353y['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                    if os.environ.get('BLA_1353Y_AQ') != '1':
                        _a1353y = _st1353z.apply_aq(obj, os.path.join(HERE, '1353י — 0.11.24', 'aq_hosafot.json'))
                        print()
                        print('  ## ו10י · הוספות «נכתב עליו» מלשון הבעלים — פריט 1353י (13.11)')
                        for _k, _v in sorted(_a1353y['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                    # ══ ** 1402 — «מקור נפתח» מכל מידע 1397 (v2), והבלתי מוכרע בחום-זהב ** ══ — הבעלים, 22.11 («תבנה»), בבנייה זו בלבד.
                    #    `1402 — 1397 בתוסף/stage1402.py`; **לפני `hk`** (שיחושב על הראש החדש). הסימון בשדות נפרדים (`zh` · `z`), לא בתו. `BLA_1402=1` מכבה.
                    if os.environ.get('BLA_1402') != '1':
                        _d1402 = os.path.join(HERE, '1402 — 1397 בתוסף')
                        if _d1402 not in sys.path:
                            sys.path.insert(0, _d1402)
                        import stage1402 as _st1402
                        _r1402 = _st1402.apply_1397(obj)
                        print()
                        print('  ## ו10ק · «השמועה ממקורה» מכל מידע 1397 (v2) — חום-זהב לבלתי מוכרע — פריט 1402')
                        for _k, _v in sorted(_r1402['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                        io.open(os.path.join(WORK, '1402_report.json'), 'w', encoding='utf-8').write(
                            json.dumps(_r1402, ensure_ascii=False, indent=1))
                    if os.environ.get('BLA_ACHERIM') != '1':
                        _d1402 = os.path.join(HERE, '1402 — 1397 בתוסף')
                        if _d1402 not in sys.path:
                            sys.path.insert(0, _d1402)
                        import stage1402 as _st1402
                        _a1402 = _st1402.apply_acherim(obj)
                        print()
                        print('  ## ו10ש · מדור «אחרים» — חיבורים שאינם תורה ומחברים שאינם מוסרי התורה (הבעלים 22.11)')
                        for _k, _v in sorted(_a1402['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                    # ══ ** 1410 — סימון הנוסחים שהוחלו מסבב ב (הראשי 25.11, הבעלים: «מתוייגות שנוכל להשיבן») ** ══ — `z1410` ו-`nw` בשדות נפרדים. `BLA_1410=1` מכבה.
                    if os.environ.get('BLA_1410') != '1':
                        _d1410 = os.path.join(HERE, '1402 — 1397 בתוסף')
                        if _d1410 not in sys.path:
                            sys.path.insert(0, _d1410)
                        import stage1410 as _st1410
                        _r1410 = _st1410.mark_1410(obj)
                        print()
                        print('  ## ו10ט1 · נוסחי 1372ב סבב ב (1410) — סימון z1410 · %d מזהים · %d תיבות' % (_r1410['ids'], _r1410['entries_marked']))
                        for _k, _v in sorted(_r1410['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                        io.open(os.path.join(WORK, '1410_report.json'), 'w', encoding='utf-8').write(
                            json.dumps(_r1410, ensure_ascii=False, indent=1, default=list))
                    # ══ ** 1318 שלב 2 — האורז מכריע, והדף מציג ** ══ — התכנית שאישר הבעלים (29.10, `התוספים-05`):
                    #    `hk` (מובאת ההקדמה, במקומות; העתק נאמן של `splitHakdama` שבדף) · קישורי המובאות נבדקים מול `seforim.db`
                    #    (ספר · שורה · `m` בשורה), ושנכשל — אינו נארז. `1318 — הבנייה מחדש/shlav2.py`; `BLA_SHLAV2=1` מכבה · `BLA_HK=1` · `BLA_LN=1`.
                    _s2d = os.path.join(HERE, '1318 — הבנייה מחדש')
                    if _s2d not in sys.path:
                        sys.path.insert(0, _s2d)
                    # ══ ** 1318 שלב 3 — המסירות של 29.10 (1306 …) ** ══ — `mesirot.py`; **לפני שלב 2**, שבדיקת הקישורים תחול גם עליהן.
                    #    `BLA_MESIROT=1` מכבה · `BLA_1306=1`.
                    if os.environ.get('BLA_MESIROT') != '1':
                        import mesirot as _ms
                        _msr = _ms.run(obj, RECS, ROOT, m._madaf_norm, {'1306': os.environ.get('BLA_1306') == '1',
                                                                        '1317': os.environ.get('BLA_1317') == '1',
                                                                        '1301': os.environ.get('BLA_1301') == '1',
                                                                        '1314': os.environ.get('BLA_1314') == '1',
                                                                        '1312': os.environ.get('BLA_1312') == '1'})
                        RAB['mesirot'] = _msr
                        print()
                        print('  ## ו11א · המסירות של 29.10 — פריט 1318')
                        for _k, _v in sorted(_msr['stats'].items()):
                            print('  %6d  %s' % (_v, _k))
                        try:
                            io.open(os.path.join(WORK, '1318_mesirot_report.json'), 'w', encoding='utf-8').write(
                                json.dumps(_msr, ensure_ascii=False, indent=1))
                        except Exception as _e:
                            print('  ** דוח המסירות לא נכתב — %s **' % _e)
                    # ** 0.11.7 — מובאה כפולה בתיבה (מלאה, וקטועה ב-«…») נאמרת פעם אחת, המלאה; המקבילות מאוחדות. `BLA_AQDUP=1` מכבה. **
                    if os.environ.get('BLA_AQDUP') != '1':
                        _zd2 = os.path.join(HERE, '1347 — הזנב והמדף')
                        if _zd2 not in sys.path:
                            sys.path.insert(0, _zd2)
                        import zanav as _zn2
                        print('  %6d  פריטי «נכתב עליו» כפולים שירדו (0.11.7)' % _zn2.dedupe_aq(obj))
                    # ** 1350 — מובאת מדף שהבעלים אישר («בתוסף»), ומאומתת כלשונה מול שורת הספר, נשארת בשחור גם אם מסירה אחרת (1261) הציבה אותה באפור: **
                    #    **אחר המסירות וכפל המובאות**, שלא ידרסו אותה. `BLA_MADAF_AQ_1350=1` מכבה.
                    if os.environ.get('BLA_MADAF_AQ_1350') != '1':
                        _p50b = os.path.join(HERE, '1350 — מובאות מדף לתוסף', 'madaf_aq_1350.json')
                        if os.path.exists(_p50b):
                            _md50b = obj.get('madafDef') or {}
                            _bn50b = {m._madaf_norm(k): k for k in _md50b}
                            _nz50b = lambda s: re.sub(r'[^א-ת]', '', re.sub('[֑-ׇ]', '', str(s or '')))
                            _up50 = 0
                            for _x50b in json.load(io.open(_p50b, encoding='utf-8'))['מובאות']:
                                _kk50b = _bn50b.get(m._madaf_norm(_x50b['shelf']))
                                _v50b = _md50b.get(_kk50b) if _kk50b else None
                                if not _x50b.get('verified') or not isinstance(_v50b, dict):
                                    continue
                                _q50b = _nz50b(_x50b['text'])
                                for _a50b in _v50b.get('aq') or []:
                                    _t50b = _nz50b(_a50b.get('text'))
                                    if _t50b and (_q50b[:25] in _t50b or _t50b[:25] in _q50b) and _a50b.get('l') != 'b':
                                        _a50b['l'] = 'b'
                                        _up50 += 1
                                        break
                            print('  %6d  מובאות מדף מאושרות שהועלו לשחור (1350)' % _up50)
                    # ** `BLA_PR=1` — בלא שכבת ההצעות במטען: לחבילה שבנויה על הדף הנוכחי (`תוסף/`), שאינו מציגן — ומשקלן כ-240 ק"ב
                    #    ו-3 מגה בזיכרון (פריט 1318, בדיקת העומס). ההורדה מ«נכתב עליו» של מה שממתין לבעלים (1306) — נשארת. **
                    if os.environ.get('BLA_PR') == '1':
                        _npr = 0
                        for _t in list(obj.get('entries') or []) + list(obj.get('authorShelves') or []) + [
                                _v for _v in (obj.get('madafDef') or {}).values() if isinstance(_v, dict)]:
                            if isinstance(_t, dict) and _t.pop('pr', None) is not None:
                                _npr += 1
                        print('  %6d  משבצות שהוסרה מהן שכבת ההצעות (BLA_PR)' % _npr)
                    if os.environ.get('BLA_1353Y_DUP') != '1':
                        _d1353y = _st1353z.drop_repeat_grey(obj, os.path.join(HERE, '1353י — 0.11.24', 'grey_repeat_verdict.json'))
                        print()
                        print('  ## ו10מ · מקטעים אפורים החוזרים על השחור — פריט 1353י (13.11)')
                        for _k, _v in sorted(_d1353y['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                    if os.environ.get('BLA_1353Y_PR') != '1':
                        _p1353y = _st1353z.drop_internal_pr(obj)
                        print()
                        print('  ## ו10כ · הצעות 1312 · 1314א — אינן מידע על חיבור או מחבר, ואינן בכרטיס — פריט 1353י (13.11)')
                        for _k, _v in sorted(_p1353y['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                    if os.environ.get('BLA_SHLAV2') != '1':
                        import shlav2 as _s2
                        _s2r = _s2.run(obj, {'hk': os.environ.get('BLA_HK') == '1', 'ln': os.environ.get('BLA_LN') == '1'})
                        RAB['shlav2'] = _s2r
                        print()
                        print('  ## ו11 · הבנייה מחדש, שלב 2 — פריט 1318')
                        for _k, _v in sorted(_s2r['stats'].items()):
                            print('  %6d  %s' % (_v, _k))
                        try:
                            io.open(os.path.join(WORK, '1318_shlav2_report.json'), 'w', encoding='utf-8').write(
                                json.dumps(_s2r, ensure_ascii=False, indent=1))
                        except Exception as _e:
                            print('  ** דוח שלב 2 לא נכתב — %s **' % _e)
                        # ** «העיקר» של מובאה ארוכה — מן המדגם בלבד, עד הכרעת הבעלים (`ikar.py`); אחר `hk`. `BLA_IKAR=1` מכבה. **
                        if os.environ.get('BLA_IKAR') != '1':
                            import ikar as _ik
                            for _k, _v in sorted(_ik.run(obj)['stats'].items()):
                                print('  %6d  %s' % (_v, _k))
                    if os.environ.get('BLA_1402') != '1':
                        import stage1402 as _v1402
                        _vr1402 = _v1402.verify_1397(obj)
                        print()
                        print('  ## ו10ר · 1402 — אימות אחר כל השלבים')
                        for _k, _v in sorted(_vr1402['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                        for _x in _vr1402['log']:
                            print('         ראש שהוחלף אחר כך:', _x)
                    if os.environ.get('BLA_ACHERIM') != '1':
                        import stage1402 as _d1402m
                        _dr1402 = _d1402m.drop_acherim_absent(obj)
                        print()
                        print('  ## ו10ת · «אחרים» שאינם באוצריא — מושמטים מן התוסף (הבעלים 22.11)')
                        for _k, _v in sorted(_dr1402['stats'].items(), key=lambda z: -z[1]):
                            print('  %6d  %s' % (_v, _k))
                        for _x in _dr1402['log']:
                            print('         הושמט:', _x)
                    # ══ ** 1420 · הבחנת המירכאות בשכבות שאינן מן הקורפוס ** ══ — הבעלים, 25.11 (כללים/ג; 1424): *«ציטוטים ומובאות
                    #    אכן צריכים להיות מוקפים ב"===" אבל שמות ספרים, מושגים, וכיו"ב - צריכים להיות מוקפים בגרש יחיד: '===' … ואת כל
                    #    התיקונים החדשים תחיל גם בתוסף 'השמועה ממקורה'»*; ואישור הראשי (26.11): רק על המדפים (`madafDef[].text` · `short`),
                    #    נוסח מדף המחבר (`authorShelves[].t`) ופסקאות רובד המחבר (`l` · `z`), **ורק במבחן הוודאות של 1424** — התחום הוא
                    #    שם ספר שבקורפוס (`pipeline/1424/1424_mirchaot.py: takken`); **לא** מבחן האורך של 1418ד, **לא** «נכתב עליו»
                    #    (`aq` — מובאה כלשונה) ולא שכבת ההצעות (`pr`). התיבות — מן הקורפוס, שכבר תוקן. אחר כל השלבים, שלא ייכתב אחריו
                    #    נוסח ישן. `BLA_1424_SHCHAVOT=1` מכבה (כלל 23). המדידה: `חלונות/1420-תוסף-מסירה/mirchaot_bashchavot.py`. **
                    if os.environ.get('BLA_1424_SHCHAVOT') != '1':
                        import importlib.util as _ilu
                        _sp24 = _ilu.spec_from_file_location('m1424', os.path.join(ROOT, 'pipeline', '1424', '1424_mirchaot.py'))
                        _m24 = _ilu.module_from_spec(_sp24)
                        _sp24.loader.exec_module(_m24)
                        _T24 = _m24.titles(RECS)
                        _k24 = collections.Counter()

                        def _tk24(s, lay):
                            if not isinstance(s, str) or not s:
                                return s
                            _u, _n = _m24.takken(s, _T24)
                            if _n:
                                _k24[lay] += _n
                                _k24[lay + ' — נוסחים'] += 1
                            return _u
                        for _v24 in (obj.get('madafDef') or {}).values():
                            if isinstance(_v24, dict):
                                for _f24 in ('text', 'short'):
                                    if _f24 in _v24:
                                        _v24[_f24] = _tk24(_v24[_f24], 'מדפים')
                        for _a24 in obj.get('authorShelves') or []:
                            if not isinstance(_a24, dict):
                                continue
                            if 't' in _a24:
                                _a24['t'] = _tk24(_a24['t'], 'נוסח מדף המחבר')
                            if 'l' in _a24:
                                _a24['l'] = _tk24(_a24['l'], 'פסקאות רובד המחבר')
                            if isinstance(_a24.get('z'), list):
                                _a24['z'] = [_tk24(_z, 'רובד המחבר — חום־זהב') for _z in _a24['z']]
                        # ** וספרי 176 שאינם בקורפוס (חום בהיר, נוסח הספרייה) — בתוסף בלבד; בספרייה נשארים עד PR (הראשי, 26.11, על 1420ו) **
                        for _e24 in obj.get('entries') or []:
                            if isinstance(_e24, dict) and nz(_e24.get('title')) in ADD176:
                                for _f24 in ('definition', 'sd'):
                                    if isinstance(_e24.get(_f24), str):
                                        _e24[_f24] = _tk24(_e24[_f24], 'ספרי 176 שאינם בקורפוס')
                        print()
                        print('  ## ו10ש2 · 1420 — הבחנת המירכאות בשכבות שאינן מן הקורפוס (שם ספר בגרש יחיד; 1424)')
                        for _k, _v in sorted(_k24.items()):
                            print('  %6d  %s' % (_v, _k))
                        if not _k24:
                            print('  %6d  אין תחום שנשתנה' % 0)
                return json.dumps(obj, *a, **kw)
        m.json = _JsonRabadim()

    # ** טלאי 1324 ל-`_mishpatim` ול-`_lo_kaful` — הוחל ב-`pipeline/260` (b287f228d, 29.10), והוסר מכאן. `BLA_MISHPATIM=1` מכבה שם. **

    if APPLY:
        mp = os.path.join(PLG, 'manifest.json')
        s = io.open(mp, encoding='utf-8').read()
        s2 = re.sub(r'"version":\s*"[^"]*"', '"version": "%s"' % GIRSA, s, count=1)
        if s2 != s:
            io.open(mp, 'w', encoding='utf-8', newline='').write(s2)
            print('  הגירסה במניפסט:', GIRSA)
        os.makedirs(OUTM, exist_ok=True)
    print()
    sys.argv = ARGV
    return m.main()


def gilayon(wb, shem, TUR, ROCHAV, shurot, rishon=False):
    from openpyxl.styles import Alignment, Font, PatternFill
    ws = wb.active if rishon else wb.create_sheet(shem)
    ws.title = shem
    ws.sheet_view.rightToLeft = True
    al = Alignment(horizontal='right', vertical='top', wrap_text=True, readingOrder=2)
    ws.append(TUR)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill('solid', fgColor='F1E7CE')
        c.alignment = al
    for x in shurot:
        ws.append([x.get(k, '') for k in TUR])
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = al
    for i, w in enumerate(ROCHAV):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions
    return ws


def kotev_gilayon(OUT, LAIYUN, MODERNI, n):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment
    wb = Workbook()
    gilayon(wb, 'מה שלא נכנס',
            ['הכותר', 'מה יצא', 'דרגת הבעיה', 'הסוג', 'הסימוכין לדחייה', 'מקור המידע',
             'המחבר', 'מצב ההגהה', 'מזהה', 'הנוסח שיצא', 'הכרעתך'],
            [28, 26, 24, 24, 48, 26, 30, 12, 8, 80, 18],
            sorted(OUT, key=lambda x: (x['דרגת הבעיה'], x['הסוג'], x['הכותר'])), rishon=True)
    gilayon(wb, 'ספרי 176 — בחום, לעיון',
            ['הכותר', 'המדף בספרייה 176', 'המחבר בספרייה 176', 'המחבר בתוסף (בחום בהיר מאוד)',
             'הדרך', 'יש נוסח', 'מה בתוסף', 'הנוסח שבספרייה', 'הכרעתך'],
            [30, 40, 28, 34, 30, 8, 26, 80, 18],
            sorted(LAIYUN, key=lambda x: (x['המדף בספרייה 176'], x['הכותר'])))
    gilayon(wb, 'ספרות מודרנית — מסומנת',
            ['הכותר', 'המדף בספרייה 176', 'הנתיב אצלנו', 'השכבה', 'מצב ההגהה',
             'מה בתוסף', 'הכרעתך'],
            [30, 44, 44, 8, 12, 24, 18],
            sorted(MODERNI, key=lambda x: (x['המדף בספרייה 176'], x['הכותר'])))
    w2 = wb.create_sheet('המניין')
    w2.sheet_view.rightToLeft = True
    al = Alignment(horizontal='right', vertical='top', wrap_text=True, readingOrder=2)
    w2.append(['מה', 'כמה'])
    for k in sorted(n):
        w2.append([k.replace('*', '').strip(), n[k]])
    c2 = collections.Counter((x['דרגת הבעיה'], x['הסוג'], x['מה יצא']) for x in OUT)
    w2.append([])
    w2.append(['דרגת הבעיה · הסוג · מה יצא', 'כמה'])
    for (a, b, c), v in sorted(c2.items()):
        w2.append(['%s · %s · %s' % (a, b, c), v])
    for row in w2.iter_rows():
        for c in row:
            c.alignment = al
    w2.column_dimensions['A'].width = 80
    # ** והכרעותיו נישאות אל הגליון החדש ** — כלל 15 (`sheets.carry`), ופריט 1024.
    #    הגליון נכתב מחדש בכל הרצה, ובו טורי «הכרעתך»; ובלא זה, הרצה אחרי שהבעלים
    #    כתב בו הייתה מוחקת את הכרעותיו בשקט. (ונבדק: עד עתה לא נכתבה בו הכרעה.)
    import sheets
    nis, avdu = sheets.carry(wb, SHEET)
    print('  הכרעות שנישאו אל הגליון: %d · ושלא נמצא להן מקום: %d' % (nis, avdu))
    wb.save(SHEET)


if __name__ == '__main__':
    sys.exit(main() or 0)
