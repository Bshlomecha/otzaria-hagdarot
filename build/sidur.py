"""1238 — סידור ומיזוג, לפי מה שהבעלים ערך בגליון הפיילוט (22.10). קריאה בלבד; גריעה, מיזוג והעתקה כלשונה — בלי מילה חדשה, חוץ מתבנית אחת מסומנת.

מה נלמד מעריכת הבעלים (12 ספרים ערוכים):
  1. שם המחבר נזכר בפרוזה בקיצור לפי הענין («חיבורו של הרשב"א», «של הח"ח», «הרב סולובייצ'יק זצ"ל»), ולא נגרע.
  2. זמן: «חובר ב-X» ו«חובר בערך Y» מתמזגים למשפט אחד כרונולוגי: חובר (מקום, שנה), ואחר כך נדפס (מקום, שנה).
  3. רובד המחבר מסודר מן הכלל אל הפרט: האיש עצמו (תקופה, חייו, ספריו) ← רבותיו ← תלמידיו.
  4. מובאת «נתינת הדורות» אחת מפוצלת לשלוש מובאות לפי התוויות (חיים · מרבותיו · מתלמידיו), לכל אחת הציון שלה;
     הרשימה שהקוד הרכיב («מרבותיו: A · B») נגרעת כשהמובאה כוללת אותם שמות.
  5. «מתקופת הראשונים» ← «מגדולי רבותינו הראשונים» (תבנית יחידה מסומנת — הוכחה בדוגמה אחת).
"""
import re

from miyun import key, MARK

YEAR = r"[הד]'[^\s,.]+"
RE_COMP_BOTH = re.compile(r"^חובר ב(?P<place>.+?) בערך (?P<year>%s)$" % YEAR)
RE_COMP_PLACE = re.compile(r"^חובר ב(?P<place>(?!ערך\b).+?)(?: בערך)?$")
RE_COMP_YEAR = re.compile(r"^חובר (?:בערך )?(?P<year>%s)$" % YEAR)
RE_COMP_BARE = re.compile(r"^חובר בערך$")
RE_PRINT = re.compile(r"^נדפס בחיי המחבר(?: ב(?P<place>(?![הד]')[^\s].*?))?(?: (?P<year>%s))?$" % YEAR)
RE_PRINT_ALT = re.compile(r"^נדפס ב(?P<place>(?![הד]')[^\s].*?)(?: (?P<year>%s))?$" % YEAR)


def _clauses(sentence):
    return [c.strip() for c in sentence.rstrip('.').split(',') if c.strip()]


def _time_facts(sentence):
    """אם כל פסוקיות המשפט הן פסוקיות זמן — מחזיר (חובר_מקום, חובר_שנה, בערך, נדפס_מקום, נדפס_שנה, נדפס?); אחרת None."""
    cp = cy = pp = py = None
    approx = False
    printed = False
    for c in _clauses(sentence):
        m = RE_COMP_BOTH.match(c)
        if m:
            cp, cy, approx = m['place'], m['year'], True
            continue
        if RE_COMP_BARE.match(c):
            approx = True
            continue
        m = RE_COMP_YEAR.match(c)
        if m:
            cy = m['year']
            approx = approx or 'בערך' in c
            continue
        m = RE_PRINT.match(c) or RE_PRINT_ALT.match(c)
        if m and c.startswith('נדפס'):
            printed = True
            pp, py = m['place'], m['year']
            continue
        m = RE_COMP_PLACE.match(c)
        if m and c.startswith('חובר'):
            cp = m['place']
            approx = approx or c.endswith('בערך')
            continue
        return None
    return cp, cy, approx, pp, py, printed


def merge_time(sentences):
    """ממזג משפטי זמן בלבד למשפט אחד; מחזיר (רשימה חדשה, הערה). סתירה בין שנים — אינו ממזג."""
    idx = [i for i, s in enumerate(sentences) if _time_facts(s)]
    if len(idx) < 2 and not any(len(_clauses(sentences[i])) > 1 for i in idx):
        return sentences, ''
    cps, cys, pps, pys, approx, printed = set(), set(), set(), set(), False, False
    for i in idx:
        cp, cy, ap, pp, py, pr = _time_facts(sentences[i])
        if cp: cps.add(cp)
        if cy: cys.add(cy)
        if pp: pps.add(pp)
        if py: pys.add(py)
        approx = approx or ap
        printed = printed or pr
    if len(cps) > 1 or len(cys) > 1 or len(pps) > 1 or len(pys) > 1:
        return sentences, 'סתירה בין עובדות הזמן — לא מוזג'
    comp = 'חובר'
    if cps:
        comp += ' ב' + next(iter(cps))
    if approx:
        comp += ' בערך'
    if cys:
        comp += ' ' + next(iter(cys))
    out = comp
    if printed:
        out += ', נדפס בחיי המחבר'
        if pps:
            out += ' ב' + next(iter(pps))
        if pys:
            out += ' ' + next(iter(pys))
    out += '.'
    new = []
    for i, s in enumerate(sentences):
        if i == idx[0]:
            new.append(out)
        elif i not in idx:
            new.append(s)
    return new, 'זמן מוזג מ-%d משפטים' % len(idx)


# ---- רובד המחבר
LABEL = re.compile(r'(?<![א-ת])(מרבותיו|רבותיו|מתלמידיו|תלמידיו):')
QUOTE = re.compile(r'^«(?P<t>.*)»\s*\((?P<c>.*)\)\.?$', re.S)


def short_cite(c):
    """הציון בצורת הבעלים: «דורות, הע' 858, עמ' 134» (נתינת הדורות ← דורות; הערה ← הע'; עמוד ← עמ')."""
    c = c.replace('נתינת הדורות', 'דורות').replace('הערה', "הע'").replace('עמוד', "עמ'")
    return c


def split_quote(sentence):
    """מובאה על המחבר ← [(סוג, טקסט מובאה)] לפי התוויות; סוגים: חיים · רבותיו · תלמידיו."""
    m = QUOTE.match(sentence.strip())
    if not m:
        return None
    text, cite = m['t'].strip(), short_cite(m['c'])
    marks = list(LABEL.finditer(text))
    if not marks:
        return [('חיים', text, cite)]
    out = []
    if marks[0].start() > 0:
        out.append(('חיים', text[:marks[0].start()].strip(), cite))
    for i, mk in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        kind = 'רבותיו' if 'רבותיו' in mk.group(1) else 'תלמידיו'
        out.append((kind, text[mk.start():end].strip(), cite))
    return out


def _names(s):
    return {w for w in re.findall(r'[א-ת"\']{3,}', s) if w not in ('רבי', 'רבנו', 'הרב', 'מרבותיו', 'רבותיו', 'מתלמידיו', 'תלמידיו', 'ועוד')}


def arrange_author(items):
    """items: [{'משפט','צבע'}] ← רשימה מסודרת [{'סוג','משפט'}]: האיש ← רבותיו ← תלמידיו. משפט שנאמר במובאה לא חוזר."""
    segs = {'חיים': [], 'רבותיו': [], 'תלמידיו': []}
    plain = []
    for it in items:
        s = it['משפט']
        q = split_quote(s)
        if q:
            for kind, t, c in q:
                body = t.rstrip('.') + '.'
                segs[kind].append(('«%s» (%s).' % (body, c), it['צבע'], t))
        else:
            plain.append(it)
    quoted_names = {k: set().union(*[_names(t) for _, _, t in v]) if v else set() for k, v in segs.items()}
    out = []
    for it in plain:
        s = it['משפט']
        kind = 'רבותיו' if re.match(r'^מ?רבותיו', s) else 'תלמידיו' if re.match(r'^מ?תלמידיו', s) else 'חיים'
        if kind in ('רבותיו', 'תלמידיו') and _names(s) <= quoted_names[kind]:
            continue                                   # המובאה כבר כוללת את כל השמות
        # ** סטייה מן המקור (1260): התבנית «מגדולי רבותינו הראשונים» רק למשפט שכולו «מתקופת הראשונים» — לא כל משפט שיש בו «בתקופת ה…»,
        #    שהיא מוחקת בו מידע («מחכמי אשכנז בתקופת הראשונים» ← אבד «אשכנז»). **
        if kind == 'חיים' and re.fullmatch(r'[מב]תקופת ה(?:ראשונים|אחרונים|גאונים)\.?', s.strip()):
            m = re.search(r'ה(ראשונים|אחרונים|גאונים)', s)
            if m and m.group(1) == 'ראשונים':
                s = 'מגדולי רבותינו הראשונים'          # תבנית מסומנת: הוכחה בדוגמה אחת
        out.append((kind, s, it['צבע']))
    for kind in ('חיים', 'רבותיו', 'תלמידיו'):
        for s, color, _ in segs[kind]:
            out.append((kind, s, color))
    order = {'חיים': 0, 'רבותיו': 1, 'תלמידיו': 2}
    seen, res = set(), []
    for kind, s, color in sorted(out, key=lambda z: (order[z[0]], 0 if z[0] == 'חיים' and not z[1].startswith('«') else 1)):
        k = key(s)
        if k in seen:
            continue
        seen.add(k)
        res.append({'סוג': kind, 'משפט': s, 'צבע': color})
    return res


STRUCT = re.compile(r'^(?:נחלק|מחולק|ערוך|ואלו ענייניו|בנוי|מורכב)')
FACT_Q = re.compile(r"(?<![א-ת])(?:נולד|נפטר|חובר|נדפס|[הד]'[א-ת\"']{2,})")


def cite_everywhere(s):
    """ציון “נתינת הדורות” בכל מקום שהוא ציון מראה מקום ← «דורות» (הבעלים, 22.10)."""
    return re.sub(r'(\([^()]*?)נתינת הדורות', r'\1דורות', s)


def arrange_book(sentences):
    """סדר מן הכלל אל הפרט (הבעלים, 22.10): מהות ← מובאה המתארת את תוכן החיבור ← מבנה ← מובאה שיש בה עובדת מקום או שנים ← זמן.
    בתוך כל קבוצה — הסדר הקיים."""
    def rank(s):
        if _time_facts(s):
            return 4
        if s.startswith('«'):
            return 3 if FACT_Q.search(re.sub(r'\([^()]*\)\s*\.?$', '', s)) else 1
        if STRUCT.match(s):
            return 2
        return 0
    return [s for _, _, s in sorted((rank(s), i, s) for i, s in enumerate(sentences))]
