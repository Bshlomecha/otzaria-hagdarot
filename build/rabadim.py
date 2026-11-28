# -*- coding: utf-8 -*-
"""1260 — שני הרבדים בתוסף «מקור נפתח»: רובד החיבור ורובד המחבר.

## מה זה
תכנון 1238 (`חלונות/1238-רבדים/תכנון.md`) והוראת הבעלים, 23.10: *«תבנה "מקור נפתח" כמו שצריך, עם החלוקה
לשני הרבדים של המחברים והחיבורים.»* כאן הצורה בשעת האריזה, על המטען הסופי, ובלא נגיעה בקורפוס:

| הרובד | מה בו | איפה |
| ---: | ---: | ---: |
| החיבור | מהות החיבור, מבנהו, עובדות חיבור ודפוס, מובאות מן הספר | בכרטיס הספר |
| המחבר | חייו, רבותיו ותלמידיו, משרתו, מובאות «נתינת הדורות» · «שם הגדולים» · «המכלול» עליו | בחלונית הנפתחת בסמל שליד שם המחבר |

## מה נעשה, ובשמירה
כלי המיון (`miyun.py` · `sidur.py`) הם העתק מ-`חלונות/1238-רבדים/` (גיבוב ב-`README`), והם קוד: אינם קוראים נוסח
ספריא, ומשפט שאינו ברור נשאר בספר. **ואין החלה אוטומטית אלא במקרים שמשתלבים** (הבעלים, 22.10):

1. **משפט «מחבר»** — עובר כולו אל רובד המחבר (פעם אחת לכל מחבר, בצבעו).
2. **«מאת רבי X»** — השם המלא מתקצר לכינוי (`short_mention`), ורק כשהחיתוך נקי: אין בו מילה חדשה מלבד הכינוי,
   אין שארית של השם, והקישור אינו יחס אישי («בנו של»).
3. **«מפוצל»** (ייחוס ואחריו נספח מחבר) — הנספח עובר אל רובד המחבר, והראש נשאר בספר; ורק כשהראש נקי ושלם.
4. כל השאר — `מעורב` · `ללא הכרעה` · `אסור` · `כפל` · ספרי המקרא · נוסח ספריא שנותר — **כמות שהוא**.

**שימור:** כל נוסח שהשתנה נבדק — בספר אין מילה שלא הייתה, ומה שירד אינו אלא מה שעבר למחבר או הכינוי שקוצר.
נוסח שנכשל — חוזר כמות שהיה, ונמנה. **הדגלים:** `BLA_RABADIM=1` מכבה הכל · `BLA_RABADIM_SHORT=1` בלא קיצור
הכינוי · `BLA_RABADIM_SPLIT=1` בלא הפיצול של «מפוצל».

## הצורה בנתונים
`doc['authorShelves']` (מערך המדפים הקיים) מקבל לכל מחבר: `{n: שם, t: נוסח המדף (אם יש), l: רובד המחבר, k: 1 (בלא מדף)}`,
וכל תיבה של המחבר נושאת `ad`. ה-`l` — פסקאות מופרדות ב-`\\n`, וצבען בתווי הסימון הרגילים (U+2061–U+2064).
"""
import collections
import difflib
import re
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import miyun as M  # noqa: E402
import sidur as SD  # noqa: E402

GO, GC = chr(0x2062), chr(0x2063)
HO, HC = chr(0x2061), chr(0x2064)
MARKS = re.compile('[⁠-⁤]')
EMPTY_GROUP = re.compile('[⁡⁢][\\s]*[⁣⁤]')

STOP = {'רבי', 'רבנו', 'רבינו', 'הרב', 'בן', 'בר', 'בעל', 'של', 'זצל', 'זצוקל', 'שליטא', 'הגאון', 'מרן', 'הצדיק', 'ר'}
REL = re.compile(r'(?<![א-ת])(?:בנו|בנם|בתו|אביו|אחיו|חתנו|נכדו|נינו|תלמידו|רבו|מורו|עורכו|אשתו|בעלה)(?:\s+של)?\s*$')
KINDS_OK = ('מאת', 'של', 'שם עצם', 'פועל')
AUTHOR_LEX = {'מרבותיו', 'מתלמידיו', 'רבותיו', 'תלמידיו', 'רבו', 'שימש', 'נולד', 'נפטר', 'נסתלק', 'המחבר'}
TANAKH_PATHS = ('תנ״ך/תורה', 'תנ״ך/נביאים', 'תנ״ך/כתובים', 'תנ"ך/תורה', 'תנ"ך/נביאים', 'תנ"ך/כתובים')


def toks(s):
    return collections.Counter(re.findall('[א-ת]+', MARKS.sub('', s or '')))


def wrap(color, text):
    if color == 'אפור':
        return GO + text + GC
    if color == 'חום':
        return HO + text + HC
    return text


def tidy(t, dot):
    t = re.sub(r'\s+([,.;:])', r'\1', t)
    t = re.sub(r',(?:\s*,)+', ',', t)
    t = re.sub(r'^[\s,;]+', '', t)
    t = re.sub(r'[\s,;]+$', '', t)
    t = re.sub(r',\s*\.', '.', t)
    t = re.sub(r'\s{2,}', ' ', t).strip()
    if dot and t and not t.endswith('.'):
        t += '.'
    return t


def balanced(t):
    return all(t.count(a) == t.count(b) for a, b in (('«', '»'), ('(', ')'), ('[', ']'), ('{', '}')))


def dupe_words(t):
    return bool(re.search(r'(?<![א-ת])([א-ת"\'׳״]{2,})\s+\1(?![א-ת])', t))


def bad_punct(t):
    return bool(re.search(r'[,;]\s*[,.;]|\(\s*[,.]|\s[,;]|\s\.(?!\.)|(?<!\.)\.\.(?!\.)', t))


def name_tokens(author):
    base = M.name_forms(author)[0]
    return {w for w in re.findall('[א-ת]+', base) if w not in STOP and len(w) >= 2}


def blessing_of(span):
    m = re.search(r'(זצ"ל|זצוק"ל|ע"ה|ז"ל|שליט"א|הי"ד)', span or '')
    return m.group(1) if m else ''


def short2(author, span):
    """הכינוי לאזכור — ואם בשם שנגרע הייתה ברכה, היא נשמרת."""
    sh = M.short_mention(author)
    b = blessing_of(span)
    if b and not sh.rstrip().endswith(b):
        sh = sh + ' ' + b
    return sh


def accept(s, new, appendix, p, author, nf):
    """שערי השימור והדקדוק לנוסח חדש של משפט אחד. מחזיר (כן/לא, סיבה)."""
    if not new or len(new.split()) < 2:
        return False, 'ריק'
    first = p['ראשון']
    ts, tn = toks(s), toks(new)
    sh_t = toks(nf)
    extra = tn - ts - sh_t
    if +extra:
        return False, 'מילה חדשה'
    lost = ts - tn
    allowed = toks(' '.join(p['מחק'])) + toks(appendix or '') + toks(first)
    if +(lost - allowed):
        return False, 'ירד יותר מן המותר'
    if not balanced(new):
        return False, 'סוגריים'
    if bad_punct(new):
        return False, 'פיסוק'
    if dupe_words(new):
        return False, 'מילה כפולה'
    nm = name_tokens(author)
    i = new.find(nf)
    if i >= 0:
        rest = re.findall('[א-ת]+', new[i + len(nf):])[:1]
        if rest and rest[0] in nm:
            return False, 'שארית שם'
    pre = s[:max(0, s.find(first))][-30:]
    if REL.search(pre) or (p.get('סוג') == 'שם עצם' and REL.search(p['קישור'] + ' ')):
        return False, 'יחס אישי'
    return True, ''


def short_for(author, span):
    """הכינוי לאזכור: הכינוי; או «הרב» + שם משפחה (כבדוגמת הבעלים, 22.10). אחרת — אין קיצור.
    ואם בשם שנגרע הייתה ברכה, היא נשמרת."""
    base, nobody, nicks = M.name_forms(author)
    sh = M.short_mention(author)
    if nicks:
        pass
    elif sh.split()[:1] == ['הרב'] and sh != base and len(sh.split()) <= 3:
        pass
    else:
        return None
    b = blessing_of(span)
    if b and not sh.rstrip().endswith(b):
        sh = sh + ' ' + b
    return sh


def new_first_of(p, author):
    sh = short_for(author, p['ראשון'])
    if sh is None:
        return None
    conn = p['קישור']
    return conn + ('' if conn == 'ל' else ' ') + sh


def quotes_ok(t):
    return t.count('«') == t.count('»') and balanced(t)


def nq(s):
    return re.sub(r'[\s"׳״\'«».,:;()\[\]·]+', '', MARKS.sub('', s or ''))


def build_ops(t, author, flags, stats, why):
    """ניתוח בלבד: רשימת פעולות על הנוסח. הפעולה: old → new (ריק = מסירה), והמשפטים שעוברים למחבר."""
    an = M.analyze({'definition': t, 'author': author, 'path': '', 'otzaria_book_id': 0})
    ops, mkeys = [], {}
    for x in an:
        c, s, p, col = x['cls'], x['text'], x['parts'], x['color']
        k = M.key(s)
        if c == 'מחבר':
            if not s.startswith('«') and s.split()[0].rstrip(':,') not in AUTHOR_LEX:
                stats['נשאר בספר — משפט מחבר שאינו מן המובהקים'] += 1
                continue
            if '*' in s or re.search(r'«\s*\d', s):
                stats['נשאר בספר — נוסח משובש'] += 1
                continue
            head, tail = s, ''
            m = re.search(r'\s+\(הדפוס שבידינו', s)
            if m:
                head, tail = s[:m.start()], s[m.start():].strip()   # ציון הדפוס — חיבור, ונשאר בספר
            ops.append({'old': s, 'new': tail, 'kind': 'מחבר', 'moved': [(head, col)], 'key': k})
            mkeys[k] = ops[-1]
        elif c == 'כפל' and k in mkeys:
            ops.append({'old': s, 'new': '', 'kind': 'כפל', 'moved': [], 'dupof': k})
        elif c in ('ייחוס', 'מפוצל') and p and p.get('ראשון'):
            if p['סוג'] not in KINDS_OK:
                stats['נדחה — סוג הקישור'] += 1
                continue
            nf = new_first_of(p, author)
            if nf is None or len(nf) >= len(p['ראשון']) - 2:
                nf = None                                      # אין קיצור ממשי — השם כמות שהוא
                if c == 'ייחוס':
                    stats['ללא קיצור — אין כינוי ואין «הרב»'] += 1
                    continue
            if nf is not None:
                nicks = {nq(x) for x in M.name_forms(author)[2]}
                if any(nq(b) not in nicks for b in re.findall(r'\[([^\]]+)\]', p['ראשון'])):
                    stats['נדחה — כינוי אחר בסוגר'] += 1
                    nf = None
                    if c == 'ייחוס':
                        continue
            if nf is not None and re.search(r'(?<![א-ת])בעל\s', p['ראשון'][len(p['קישור']):]) \
                    and not re.search(r'(?<![א-ת])בעל\s', nf):
                stats['נדחה — «בעל» נגרע מן השם'] += 1        # «מאת בעל X» אינו «מאת X»
                nf = None
                if c == 'ייחוס':
                    continue
            if nf is not None:
                rest = s[s.find(p['ראשון']) + len(p['ראשון']):]
                if rest.lstrip().startswith('['):
                    stats['נדחה — כינוי כפול אחר השם'] += 1
                    nf = None
                    if c == 'ייחוס':
                        continue
            if nf is None:
                nf = p['ראשון']
            if c == 'ייחוס':
                if flags.get('short'):
                    continue
                new = s.replace(p['ראשון'], nf, 1)
                ok, r = accept(s, new, '', p, author, nf)
                if ok:
                    ops.append({'old': s, 'new': new, 'kind': 'קיצור', 'moved': []})
                else:
                    stats['נדחה — ייחוס: ' + r] += 1
                    why.append((s, 'ייחוס', r))
            else:
                if flags.get('split'):
                    continue
                au = ', '.join(p['מחבר']).strip(' ,.')
                if re.match(r'כפי\s+ש', au):
                    # ** «כפי ששמע ממנו תלמידו…» — על דרך כתיבת החיבור, ולא תולדות המחבר: נשאר בספר (הבעלים 5.11, «אליהו רבא על משנה») ** **
                    stats['נדחה — מפוצל: נספח על החיבור (כפי ש…)'] += 1
                    why.append((s, 'מפוצל', 'נספח על החיבור'))
                    continue
                if not au or au[0] in 'שו' or ('[' in au and len(au.split()) <= 4) or not quotes_ok(au):
                    stats['נדחה — מפוצל: הנספח אינו משפט עצמאי'] += 1
                    why.append((s, 'מפוצל', 'נספח'))
                    continue
                new = tidy(M.after_text(s.replace(p['ראשון'], nf, 1), p['מחק'][1:]), s.rstrip().endswith('.'))
                ok, r = accept(s, new, au, p, author, nf)
                if ok:
                    ops.append({'old': s, 'new': new, 'kind': 'פיצול', 'moved': [(au + '.', col)]})
                else:
                    stats['נדחה — מפוצל: ' + r] += 1
                    why.append((s, 'מפוצל', r))
    return ops


def apply_ops(t, ops, stats, why):
    """מחיל פעולות ומאמת שימור על הנוסח כולו. מחזיר (נוסח, הצליח)."""
    out = t
    for op in ops:
        out = out.replace(op['old'], op['new'])
    out = EMPTY_GROUP.sub('', out)
    out = re.sub(r'(?<=\S) {2,}', ' ', out).strip()
    if not re.search('[א-ת0-9]', MARKS.sub('', out)):
        out = ''
    tt, to = toks(out), toks(t)
    mv = collections.Counter()
    for op in ops:
        for s, _ in op['moved']:
            mv += toks(s)
    nw = collections.Counter()
    gone = collections.Counter()
    for op in ops:
        nw += toks(op['new'])
        gone += toks(op['old'])
    if +(tt - to - nw) or +(to - tt - mv - gone):
        stats['נדחה — שימור על הנוסח כולו'] += 1
        why.append((t[:80], 'כולו', 'שימור'))
        return t, False
    # ** ואיזון סימני הצבע — ההפרש בין הפותח לסוגר אינו משתנה (הצבע מקונן בחלק מן הנוסחים, ופעולה אינה שוברת אותו) **
    if (t.count(GO) - t.count(GC) != out.count(GO) - out.count(GC)
            or t.count(HO) - t.count(HC) != out.count(HO) - out.count(HC)):
        stats['נדחה — איזון סימני הצבע'] += 1
        why.append((t[:80], 'כולו', 'איזון סימנים'))
        return t, False
    return out, True


def is_tanakh_book(doc, i):
    PT, PI = doc.get('pathTab') or [], doc.get('pathIdx') or []
    if i < len(PI) and PI[i]:
        return PT[PI[i] - 1] in TANAKH_PATHS
    return False


LABELS = {'רבותיו', 'מרבותיו', 'תלמידיו', 'מתלמידיו', 'רבו'}
CITE_WORDS = {'דורות', 'הערה', 'עמוד', 'הע', 'עמ', 'נתינת', 'הדורות'}


def tokset(s):
    return {w for w in re.findall('[א-ת]+', MARKS.sub('', s or '')) if len(w) >= 2 and w not in LABELS and w not in CITE_WORDS}


def dedupe_items(arr):
    """פסקה שכל תיבותיה כלולות בפסקה אחרת (רבותיו / מרבותיו, ומובאה שכללה את הרשימה) — יורדת. שחורה אינה יורדת מפני אפורה."""
    sets = [tokset(z['משפט']) for z in arr]

    def lab(z):
        s = MARKS.sub('', z['משפט'])
        return (bool(re.search('(?<![א-ת])מ?רבותיו|(?<![א-ת])רבו(?![א-ת])', s)), bool(re.search('(?<![א-ת])מ?תלמידיו', s)))
    labs = [lab(z) for z in arr]
    order = sorted(range(len(arr)), key=lambda i: -len(sets[i]))
    drop = set()
    for a in order:
        if a in drop:
            continue
        for b in order:
            if b == a or b in drop or len(sets[b]) < 3 or not sets[b] <= sets[a] or labs[a] != labs[b]:
                continue
            rk = {'שחור': 0, 'אפור': 1, 'חום': 2}
            if len(sets[b]) == len(sets[a]):
                if (rk.get(arr[b]['צבע'], 1), b) < (rk.get(arr[a]['צבע'], 1), a):
                    continue                                   # שווים — הטוב בצבעו (ואחריו הראשון) נשאר
            elif arr[b]['צבע'] == 'שחור' and arr[a]['צבע'] != 'שחור':
                continue
            drop.add(b)
    return [z for i, z in enumerate(arr) if i not in drop], len(drop)


def disp_name(author):
    """השם שבסמל: הכינוי כשהוא נושא תואר משלו («מרן הבית יוסף»), אחרת שם הכרטיס."""
    base, nobody, nicks = M.name_forms(author)
    if nicks and re.match(r'(?:מרן|בעל|הגאון|החסיד|האדמו"ר|הצדיק|רבנו|רבי|הרב)(?![א-ת])', nicks[0]):
        return nicks[0]
    return M.card_name(author)


def covered(text, shelf_tokens, thr=0.8):
    tw = [w for w in toks(text) if len(w) >= 3 and w not in ('דורות', 'הערה', 'עמוד', 'הער', 'עמ')]
    if len(tw) < 3:
        return False
    return sum(1 for w in tw if w in shelf_tokens) >= thr * len(tw)


def run(doc, sefaria_titles=frozenset(), flags=None):
    """מחיל את שני הרבדים על המטען הסופי, במקום. מחזיר דוח."""
    flags = flags or {}
    stats = collections.Counter()
    why = []
    E = doc['entries']
    AS = doc.get('authorShelves')
    if AS is None:
        AS = doc['authorShelves'] = []
    shelf_n = len(AS)
    nz = lambda s: re.sub(r'\s+', ' ', str(s or '')).strip()

    def gkey(a):
        return M.norm(M.name_forms(a)[0])

    groups = {}
    jobs = []
    for i, e in enumerate(E):
        a = nz(MARKS.sub('', e.get('author') or ''))
        if not a or 'אינו ידוע' in a:
            continue
        if nz(e.get('title')) in sefaria_titles or is_tanakh_book(doc, i):
            stats['תיבה שנדלגה — ספריא או מקרא'] += 1
            continue
        gk = gkey(a)
        g = groups.setdefault(gk, {'name': a, 'ents': [], 'items': [], 'titles': set(), 'pool': []})
        g['ents'].append(i)
        texts = [(e, 'definition')]
        for x in e.get('parts') or []:
            pa = nz(MARKS.sub('', x.get('a') or ''))
            if pa and gkey(pa) != gk:
                continue                                       # כרך שמחברו אחר — כמות שהוא
            texts.append((x, 'd'))
        for holder, f in texts:
            t = holder.get(f)
            if not isinstance(t, str) or not t.strip():
                continue
            ops = build_ops(t, a, flags, stats, why)
            if ops:
                jobs.append({'holder': holder, 'f': f, 't': t, 'ops': ops, 'gk': gk, 'e': e, 'au': a})
    # ── קטעי מובאה: מכוסים במובאה שלמה של אותו מחבר, או נשארים בספר ──
    for j in jobs:
        for op in j['ops']:
            if op['kind'] == 'מחבר' and quotes_ok(op['moved'][0][0]):
                groups[j['gk']]['pool'].append(nq(op['moved'][0][0]))
    for j in jobs:
        keep = []
        okk = {}
        for op in j['ops']:
            if op['kind'] == 'מחבר' and not quotes_ok(op['moved'][0][0]):
                n = nq(op['moved'][0][0])
                if len(n) >= 12 and any(n in c for c in groups[j['gk']]['pool']):
                    op = dict(op, moved=[], covered=True)
                    stats['קטע מובאה שכוסה במובאה שלמה — ירד'] += 1
                else:
                    stats['נשאר בספר — מובאה קטועה'] += 1
                    okk[op['key']] = False
                    continue
            elif op['kind'] == 'כפל' and okk.get(op['dupof']) is False:
                continue
            keep.append(op)
        j['ops'] = keep
    # ── החלה ──
    changed, empties = [], []
    for j in jobs:
        if not j['ops']:
            continue
        new, ok = apply_ops(j['t'], j['ops'], stats, why)
        if not ok or new == j['t']:
            continue
        # ** נוסח שה-«» בו נשבר — חוזר כמות שהיה (1324, שער ההגהה 29.10: 8 הגדרות נחתכו באמצע מובאה — «הועבר למחבר» או
        #    «קטע מובאה שכוסה» — והמשאר בספר היה פתח או סוגר בלא זוגו). `BLA_RABADIM_MUVAA=1` מכבה. **
        _mk = lambda s: MARKS.sub('', s)
        if (os.environ.get('BLA_RABADIM_MUVAA') != '1' and _mk(j['t']).count('«') == _mk(j['t']).count('»')
                and _mk(new).count('«') != _mk(new).count('»')):
            stats['נשאר בספר — המובאה הייתה נשברת («» בלא זוג)'] += 1
            continue
        j['holder'][j['f']] = new
        e = j['e']
        stats['נוסחים שהשתנו'] += 1
        for op in j['ops']:
            if op['kind'] == 'כפל':
                continue
            lab = {'מחבר': 'הועבר למחבר', 'קיצור': 'הכינוי קוצר', 'פיצול': 'הנספח הועבר למחבר'}[op['kind']]
            if op.get('covered'):
                lab = 'קטע מובאה שכוסה'
            stats[{'מחבר': 'משפט מחבר', 'קיצור': 'ייחוס קוצר', 'פיצול': 'מפוצל הופרד'}[op['kind']]] += 1
            changed.append((e.get('title'), j['au'], lab, op['old'],
                            (op['new'] + (' ¦ למחבר: ' + op['moved'][0][0] if op['kind'] == 'פיצול' else '')) if op['kind'] != 'מחבר' else ''))
            for s, c in op['moved']:
                groups[j['gk']]['items'].append({'משפט': s, 'צבע': c})
                groups[j['gk']]['titles'].add(e.get('title'))
        if j['f'] == 'definition' and not new:
            empties.append(e.get('title'))
    # ── רובד המחבר, והחלונית ──
    shelf_of = {}
    _holders = collections.defaultdict(list)
    for _x in E:
        if isinstance(_x.get('ad'), int) and _x.get('author'):
            _holders[_x['ad']].append(MARKS.sub('', _x['author']))
    _own_t = lambda s: {w for w in re.split(r'[\s,.]+', re.sub(r'[\[\]()"״׳\'⁠-⁤]', ' ', str(s or '')))
                        if len(w) >= 2 and w not in ('רבי', 'רבנו', 'הרב', 'הגאון', 'בעל', 'זצ', 'ל', 'הי', 'ד', 'בן', 'בר', 'ב', 'ר', 'מרן', 'רב')}
    for g_k, g in groups.items():
        for i in g['ents']:
            ad = E[i].get('ad')
            if isinstance(ad, int) and 0 <= ad < shelf_n:
                # ** מדף שאינו של מחבר זה אינו נבחר — 31.10 (הרמח"ל ← הרשב"א): שמו חייב לגעת בשם הקבוצה או בשורת המחבר של ישותה. `BLA_PANEL_OWN=1` מכבה. **
                if os.environ.get('BLA_PANEL_OWN') != '1':
                    _sn = _own_t(AS[ad].get('n'))
                    _gn = _own_t(g['name']) | _own_t(E[i].get('author'))
                    if _sn and _gn and not (_sn & _gn):
                        # מדף על שם הספר או כינוי — מתקבל אם הישויות האחרות שנושאות אותו הן של אותו מחבר (חפיפת שתי תיבות שם לפחות)
                        _hl = _holders.get(ad) or []
                        if not any(len(_own_t(h) & _gn) >= min(2, len(_own_t(h)), len(_gn)) for h in _hl if _own_t(h)):
                            stats['מדף שאינו של המחבר — לא נבחר'] += 1
                            continue
                shelf_of.setdefault(g_k, ad)
    nl = nshelf = nnew = ncov = ndup = 0
    for g_k, g in groups.items():
        arranged = SD.arrange_author(g['items']) if g['items'] else []
        arranged, nd = dedupe_items(arranged)
        ndup += nd
        idx = shelf_of.get(g_k)
        stoks = set()
        if idx is not None:
            stoks = {w for w in toks(AS[idx].get('t') or '') if len(w) >= 3}
        paras = []
        for z in arranged:
            thr = 0.8 if z['צבע'] == 'שחור' else 0.6
            if idx is not None and covered(z['משפט'], stoks, thr):
                ncov += 1
                continue
            paras.append(wrap(z['צבע'], z['משפט']))
        if idx is None and not paras:
            continue
        if idx is None:
            AS.append({'n': disp_name(g['name']), 't': '', 'l': '\n'.join(paras), 'k': 1})
            idx = len(AS) - 1
            nnew += 1
        elif paras:
            AS[idx]['l'] = '\n'.join(paras)
            nshelf += 1
        for i in g['ents']:
            E[i]['ad'] = idx
        nl += 1
    stats['מחברים שנושאים חלונית'] = nl
    stats['מדפים קיימים שנוסף להם רובד'] = nshelf
    stats['חלוניות מחבר חדשות'] = nnew
    stats['משפטי מחבר שכוסו במדף וירדו'] = ncov
    stats['פסקאות מחבר שנכללו בפסקה אחרת — כפל תיבות'] = ndup
    stats['תיבות שהגדרתן ריקה אחר הרובד'] = len(empties)
    return {'stats': dict(stats), 'changed': changed, 'why': why, 'empties': empties,
            'groups': len(groups), 'AS': len(AS)}


def write_report(rep, doc, jpath, xpath):
    """דוח לבעלים: מה השתנה (לפני ואחרי), חלוניות המחבר, מה נדחה, והמניין. הגליון דרך `safe_save` — ואינו דורס הכרעה."""
    import json
    from openpyxl import Workbook
    from openpyxl.worksheet.datavalidation import DataValidation
    root = os.path.dirname(os.path.dirname(HERE))
    sys.path.insert(0, os.path.join(root, 'pipeline'))
    import sheets as SH
    bad = re.compile('[' + ''.join(chr(c) for c in list(range(0, 9)) + [11, 12] + list(range(14, 32))
                                   + list(range(0x200b, 0x2010)) + list(range(0x202a, 0x202f))
                                   + list(range(0x2060, 0x206a)) + [0xfeff]) + ']')
    cl = lambda v: bad.sub('', v) if isinstance(v, str) else v
    json.dump({'stats': rep['stats'], 'changed': rep['changed'], 'why': rep['why'], 'empties': rep['empties']},
              open(jpath, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    wb = Workbook()
    ws = wb.active
    ws.title = 'מה השתנה'
    ws.append(('כותר', 'מחבר', 'מה נעשה', 'לפני', 'אחרי', 'הכרעתך'))
    for t, a, k, b, x in rep['changed']:
        ws.append(tuple(cl(v) for v in (t, a, k, b, x)) + ('',))
    dv = DataValidation(type='list', formula1=SH.menu('מאושר', 'לתקן', 'לשאול'), allow_blank=True)
    ws.add_data_validation(dv)
    dv.add('F2:F%d' % (len(rep['changed']) + 1))
    ws.freeze_panes = 'A2'
    w2 = wb.create_sheet('חלוניות המחבר')
    w2.append(('מחבר', 'מדף שלנו', 'פסקאות', 'רובד המחבר (אפור או חום — בסוגר)'))
    NL = chr(10)
    for a in doc.get('authorShelves') or []:
        if not a.get('l'):
            continue
        lines = [x for x in a['l'].split(NL) if x.strip()]
        out = []
        for ln in lines:
            if GO in ln:
                out.append('(אפור) ' + MARKS.sub('', ln))
            elif HO in ln:
                out.append('(חום) ' + MARKS.sub('', ln))
            else:
                out.append(ln)
        w2.append((cl(a.get('n')), 'לא' if a.get('k') else 'כן', len(lines), cl(NL.join(out))))
    w2.freeze_panes = 'A2'
    w3 = wb.create_sheet('מה נדחה')
    w3.append(('משפט', 'סוג', 'סיבה'))
    for s_, k, r in rep['why']:
        w3.append((cl(s_)[:700], k, r))
    w3.freeze_panes = 'A2'
    w4 = wb.create_sheet('המניין')
    w4.append(('מה', 'כמה'))
    for k, v in sorted(rep['stats'].items(), key=lambda z: -z[1]):
        w4.append((k, v))
    SH.gmor(wb)
    return SH.safe_save(wb, xpath, 'מה השתנה', 6, first=2)


if __name__ == '__main__':
    import json
    sys.stdout.reconfigure(encoding='utf-8')
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(HERE)), 'תוסף', 'data', 'entries.json')
    doc = json.load(open(src, encoding='utf-8'))
    # בשכבת המדידה: הטבלאות כבר ממספרות את auKey; אין בכך צורך כאן (המפתח לפי שם המחבר)
    ROOT = os.path.dirname(os.path.dirname(HERE))
    R_ = json.load(open(os.path.join(ROOT, 'data', 'records_final.json'), encoding='utf-8'))
    R_ = R_['records'] if isinstance(R_, dict) else R_
    sef = {re.sub(r'\s+', ' ', str(r.get('title') or '')).strip() for r in R_
           if isinstance(r, dict) and 'ספריא' in str(r.get('source_type'))}
    print('כותרים שמקורם ספריא (נדלגים):', len(sef))
    rep = run(doc, sefaria_titles=sef)
    for k, v in sorted(rep['stats'].items(), key=lambda z: -z[1]):
        print('%6d  %s' % (v, k))
    print('אחרי: מדפים/חלוניות', rep['AS'], '· קבוצות מחבר', rep['groups'])
    json.dump({'stats': rep['stats'], 'changed': rep['changed'][:4000], 'why': rep['why'][:2000], 'empties': rep['empties']},
              open(os.path.join(HERE, '_מדידה.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
