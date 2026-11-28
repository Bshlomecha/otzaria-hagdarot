"""1238 — מיון משפטי ההגדרה לרובד הספר ולרובד המחבר. קריאה בלבד; הקוד קודם.

הכלי אינו כותב לקורפוס. לכל רשומה מחזיר משפטים (צבע · מחלקה · סימנים · חלקים).
המחלקות:
  ספר        — נשאר בהגדרת הספר
  מחבר       — עובר לרובד המחבר (נשמר שם, פעם אחת לכל מחבר)
  ייחוס      — «מאת פלוני» (כפל לשדה המחבר; מתקצר לכינוי, ואינו עובר)
  מפוצל      — ייחוס + נספח מחבר באותו משפט: החלק הראשון לספר, הנספח למחבר (חיתוך בפסיקים בלבד)
  מעורב      — שני סימנים שהקוד לא הפריד; לגליון
  ללא הכרעה  — רמז אישי בלי סימן ברור; לסוכן haiku (אינדקסים בלבד)
  אסור       — «אין לנו הגדרה… וכל היודע יואיל» וכיוצא בו; אינו נשמר בשום רובד
  כפל        — חוזר באותה הגדרה (למשל אפור שהוא עותק של שחור)
"""
import re

MARK = re.compile('[⁡-⁤]')
HONOR_END = re.compile(r'\s*(?:זצ"ל|זצוק"ל|ע"ה|ז"ל|שליט"א|הי"ד|זי"ע|נ"ע)\s*$')
TITLE_RE = re.compile(r'^(?:רבנו|רבי|הרב|רב|מרן|הגאון)\s+')

PLACEHOLDER = re.compile(r'טרם נתברר|יואיל לשלח|אין לנו הגדרה')

# תחילית דקדוקית מותרת לפני הסימן (ו ש ה ב ל כ מ), ולא אות אחרת — כדי ש-«אב"ד» לא ייתפס בתוך «הראב"ד»
PRE = r'(?<![א-ת"\'׳״])[ושהבלכמ]{0,2}'


def _rx(body):
    return re.compile(PRE + '(?:' + body + ')')


# ---- סימני מחבר (חייו, תקופתו, רבותיו ותלמידיו, משרתו)
A_RE = _rx(
    r'נולד|נפטר|נסתלק|נקבר|יארצייט|שנות חייו|חי בשנים|גדל ב|למד (?:אצל|בישיבת|תורה)|'
    r'רבותיו|תלמידיו|תלמידו|תלמידם|תלמיד(?:ם)? של|היה תלמיד|רבו\b|חתנו|בנו של|אביו|אחיו|נכדו|נינו|'
    r'בן דורו|בן זמננו|חכמי דורו|זקני חכמי|גדולי הדור|גדול הדור|שימש (?:ב|כ)|כיהן|נתמנה|מונה ל|רבה של|רב העיר|'
    r'אב"ד|אבד"ק|ראש ישיבת|ראש הישיבה|דיין ב|עלה לארץ|הגיע לארץ|עקר ל|התיישב|גלה מ|ברח מ|'
    r'ספריו|מתקופת ה|בתקופת ה(?:ראשונים|אחרונים|גאונים|חז"ל|תנאים|אמוראים|סבוראים)|מדורות ה|בדורות ה(?:ראשונים|אחרונים)|מחברי זמננו|מגדולי (?:הפוסקים|הדור|הדורות|ה[א-ת]+ים)|מגאוני|מייסד|ראש וראשון|'
    r'הראב"ד קראקא|בעל ה')

# ---- סימני ספר
B_RE = _rx(
    r'חיבור|ספר\b|ביאור|פירוש|הלכות|מאמר|שו"ת|תשובות|חידושי|חידושים|הערות|הגהות|לקט|אוסף|קובץ|קונטרס|מהדורה|'
    r'נדפס|הודפס|יצא לאור|דפוס|הקדמה|הספר|הפירוש|הביאור|דן ב|עוסק|מבאר|מתאר|מסביר|מביא|מציין|'
    r'מקיף|מלקט|כולל|בנוי|מחולק|נחלק|מורכב|שערים|חלקים|פרקים|סימנים|מסכת|על סדר|על התורה|על הש"ס|על המשנה|'
    r'על התלמוד|על השלחן ערוך|על שולחן ערוך|על הרמב"ם|על משנה תורה|בדיני|בהלכות|בענין|בעניין|באגדה|בדרוש|בקבלה|'
    r'חובר|נכתב|נערכ|נרשמ|נכתבו|ערכו|הוציאו|מסודר|ערוך|הנקרא|הקרוי|הרחבות|סיכום|דרשות|פיוט|תפילה|שיטות|ציוני|מראי מקומות')

# רמז אישי (ללא סימן ברור): מופנה לסוכן
PERSONAL_HINT = re.compile(r'(?<![א-ת])(?:היה|שהיה|נודע|ידוע|מפורסם|הגאון|הגדול|צדיק|חסיד|אדמו"ר|הוא\b|חכם)')

AUTHOR_SOURCES = re.compile(r'נתינת הדורות|סדר הדורות|שם הגדולים|פליטת ספרים|פליטת סופרים|האנציקלופדיה|המכלול|הגאונים והראשונים|שנות דור|תולדות')
# ייחוס: «מאת X», «חיבורו של X», «בידי X», «שחיברו X» …
ATTRIB = re.compile(r'(?:מאת|בידי|על ידי|של|ל|\S*(?:חיבר|כתב|ערך|הוציא|סידר)\S*)\s*(?:הגאון\s+|הרב\s+|הצדיק\s+)?$')

BOOKFACT = re.compile(r'חובר|נכתב|נדפס|הודפס|יצא לאור')
LIFE = re.compile(r'נולד|נפטר|מרבותיו|תלמיד|רבותיו')


def name_forms(author):
    a = author or ''
    nicks = re.findall(r'\[([^\]]+)\]', a)
    base = re.sub(r'\s*\[[^\]]*\]', '', a)
    base = HONOR_END.sub('', base).strip()
    nobody = TITLE_RE.sub('', base).strip()
    return base, nobody, nicks


def mention_re(author):
    base, nobody, nicks = name_forms(author)
    alts = []
    for x in (base, nobody):
        if x and len(x) >= 4:
            alts.append(re.escape(x))
    for n in nicks:
        if len(n) >= 3:
            alts.append(re.escape(n))
            alts.append(re.escape('בעל ' + n))
    if not alts:
        return None
    toks = [w for w in base.split()]
    for k in range(len(toks) - 1, 2, -1):          # תואר + שני שמות לפחות («רבי ישראל מאיר הכהן» בלי «מראדין»)
        pre = ' '.join(toks[:k])
        if len(pre) >= 8 and not re.search(r'(?:^|\s)ב(?:ן|ר|"ר)$', pre):
            alts.append(re.escape(pre))
    alts.sort(key=len, reverse=True)
    alts = [a.replace('ב"ר', '(?:ב"ר|בן|בר)') for a in alts]
    return re.compile(r'(?:' + '|'.join(alts) + r')(?:\s*\[[^\]]+\]|\s*(?:זצ"ל|ע"ה|זצוק"ל|ז"ל))*')


def segments(defn):
    """מפרק הגדרה לקטעים (צבע, טקסט): שחור · אפור · חום."""
    out = []
    pos, color = 0, 'שחור'
    for m in MARK.finditer(defn):
        ch = m.group()
        if m.start() > pos:
            out.append((color, defn[pos:m.start()]))
        pos = m.end()
        color = 'אפור' if ch == '⁢' else ('חום' if ch == '⁡' else 'שחור')
    if pos < len(defn):
        out.append((color, defn[pos:]))
    return [(c, t.strip()) for c, t in out if t.strip()]


def split_sentences(text):
    """נקודה מפצלת רק בעומק אפס (מחוץ ל« » · ( ) · [ ]) ואחריה רווח או סוף."""
    out, buf, dq, dp, db = [], [], 0, 0, 0
    n = len(text)
    for i, ch in enumerate(text):
        buf.append(ch)
        if ch == '«':
            dq += 1
        elif ch == '»':
            dq = max(0, dq - 1)
        elif ch == '(':
            dp += 1
        elif ch == ')':
            dp = max(0, dp - 1)
        elif ch == '[':
            db += 1
        elif ch == ']':
            db = max(0, db - 1)
        elif ch == '.' and not (dq or dp or db):
            if i + 1 == n or text[i + 1] in (' ', '\n'):
                out.append(''.join(buf).strip())
                buf = []
    if ''.join(buf).strip():
        out.append(''.join(buf).strip())
    merged = []
    for s in out:
        if merged and re.fullmatch(r'\(.*\)\.?', s):
            merged[-1] += ' ' + s
        else:
            merged.append(s)
    return [s for s in merged if s]


def quote_info(s):
    m = re.fullmatch(r'«.*»\s*\((.*)\)\.?', s, re.S)
    if m:
        return True, m.group(1)
    if s.startswith('«') and s.rstrip('.').endswith('»'):
        return True, ''
    return False, ''


def _strip_quotes(s):
    s = re.sub(r'«[^»]*»', ' ', s)
    s = re.sub(r"'[^']{2,60}'", ' ', s)
    return s


def _split_commas(s):
    """פסיקים בעומק אפס בלבד (מחוץ לסוגריים ולמובאות)."""
    out, buf, dq, dp, db = [], [], 0, 0, 0
    for ch in s:
        if ch == '«':
            dq += 1
        elif ch == '»':
            dq = max(0, dq - 1)
        elif ch == '(':
            dp += 1
        elif ch == ')':
            dp = max(0, dp - 1)
        elif ch == '[':
            db += 1
        elif ch == ']':
            db = max(0, db - 1)
        if ch == ',' and not (dq or dp or db):
            out.append(''.join(buf))
            buf = []
        else:
            buf.append(ch)
    out.append(''.join(buf))
    return out


def carve(head):
    """מפרק את ראש הפסוקית שלפני השם: (ראש הספר, סוג הקישור, הקישור) או None.
    סוגים: «מאת» (מכני) · «ל» (מכני) · «פועל» (מכני) · «שם עצם» — «חיבורו של» (טעון ניסוח: הראש עצמו נשען על המחבר)."""
    h = head.rstrip()
    m = re.search(r'\s*(?:אשר\s+)?(?:[וש]{0,2}(?:נכתב|נכתבו|נערך|נערכו|נרשם|נרשמו)\s+)?(?:מאת|בידי|על ידי)\s*(?:הגאון\s+|הרב\s+|הצדיק\s+)?$', h)
    if m:
        return h[:m.start()].strip(), 'מאת', m.group().strip()
    m = re.search(r'\s*(\S+ו) של\s*(?:הגאון\s+|הרב\s+)?$', h)
    if m:
        return h[:m.start()].strip(), 'שם עצם', m.group().strip()
    m = re.search(r'\s+של\s*(?:הגאון\s+|הרב\s+)?$', h)
    if m:
        return h[:m.start()].strip(), 'של', m.group().strip()
    m = re.search(r'\s*(?:[וש]{0,2}(?:אשר )?(?:חיבר|כתב|ערך|הוציא|סידר|ליקט|קיבץ|כינס|רשם)\S*(?:\s+|(?=(?:הגאון|הרב)\s)|$)){1,3}(?:הגאון\s+|הרב\s+)?$', h)
    if m:
        return h[:m.start()].strip(), 'פועל', m.group().strip()
    m = re.search(r'ל\s*(?:הגאון\s+|הרב\s+)?$', h)
    if m and len(h) > 3:
        return h[:m.start()].strip(), 'ל', m.group().strip()
    return None


def split_attribution(s, mre):
    """משפט שיש בו ייחוס: מחזיר {'ספר','ייחוס','מחבר','סוג','מחק'} כשהחיתוך ברור, אחרת None.
    'מחק' — המחרוזות המדויקות שנגרעות מן המשפט כדי לקבל את נוסח הספר (ואין בו מילה חדשה).
    חלקי המחבר: פסוקיות בין פסיקים שאחרי פסוקית השם ויש בהן סימן מחבר ואין בהן סימן ספר,
    או זנב קצר (עד ארבע תיבות) ללא פסיק אחרי השם (כגון «מתקופת הראשונים»)."""
    parts = _split_commas(s)
    idx = None
    for i, p in enumerate(parts):
        if mre.search(_strip_quotes(p)):
            idx = i
            break
    if idx is None:
        return None
    book, attrib, author, dels, kind = [], [], [], [], ''
    for i, p in enumerate(parts):
        if i < idx:
            book.append(p.strip())
        elif i == idx:
            m = mre.search(p)
            head, trail = p[:m.start()], p[m.end():]
            c = carve(head)
            if c is None:
                return None
            bh, kind, conn = c
            h = head.rstrip()
            dels.append(p[len(h) - len(conn):m.end()])
            if bh in ('הספר', 'החיבור', 'הפירוש', 'הוא', 'זה'):
                dels.append(bh)
                bh = ''
            if bh:
                book.append(bh)
            attrib.append((conn + ' ' + m.group()).strip())
            tr = trail.strip()
            mb = B_RE.search(tr)
            pre = tr[:mb.start()].strip() if mb else tr
            if pre and A_RE.search(pre) and len(pre.split()) <= 4:
                author.append(pre)
                dels.append(pre)
                if mb:
                    book.append(tr[mb.start():].strip())
            elif tr.strip(' .'):
                if A_RE.search(tr) and not (mb and not A_RE.search(tr[mb.start():])):
                    return None
                book.append(tr)
        else:
            if A_RE.search(p) and not B_RE.search(p):
                author.append(p.strip())
                dels.append(p.strip())
            else:
                book.append(p.strip())
    return {'ספר': [x for x in book if x], 'ייחוס': attrib, 'מחבר': author, 'סוג': kind, 'מחק': dels, 'קישור': conn, 'ראשון': dels[0]}


def after_text(s, dels):
    """נוסח המשפט אחרי גריעת המחרוזות — גריעה בלבד, בלי מילה חדשה; ומנקים פסיקים ורווחים שנשארו."""
    t = s
    for d in dels:
        t = t.replace(d, '', 1)
    t = re.sub(r'\s+([,.;])', r'\1', t)
    t = re.sub(r',(?:\s*,)+', ',', t)
    t = re.sub(r'\s*[—–]\s*([,.])', r'\1', t)
    t = re.sub(r'^[\s,]+', '', t)
    t = re.sub(r',\s*\.', '.', t)
    t = re.sub(r'\s{2,}', ' ', t).strip()
    if not t.strip(' .,'):
        return ''
    if s.rstrip().endswith('.') and not t.endswith('.'):
        t += '.'
    return t


def classify(s, mre):
    """מחזיר (מחלקה, סימנים, חלקים|None)."""
    if PLACEHOLDER.search(s):
        return 'אסור', ['ביקוש'], None
    isq, cite = quote_info(s)
    if isq:
        if AUTHOR_SOURCES.search(cite):
            return 'מחבר', ['מובאה על המחבר'], None
        if cite:
            return 'ספר', ['מובאה מן הספר'], None
        return 'ללא הכרעה', ['מובאה בלא ציון'], None
    body = _strip_quotes(s)
    a, b = bool(A_RE.search(body)), bool(B_RE.search(body))
    if mre and mre.search(body):
        sp = split_attribution(s, mre)
        if sp is not None:
            sp['אחרי'] = after_text(s, sp['מחק'])
            if re.search(r"""(?<![א-ת"'׳״])[שמו](?![א-ת"'׳״])""", sp['אחרי']):
                return 'מעורב', ['נשאר רכיב יתום אחרי הגריעה'], None
            ok_book = not any(A_RE.search(_strip_quotes(x)) and not B_RE.search(_strip_quotes(x)) for x in sp['ספר'])
            if sp['מחבר']:
                return 'מפוצל', ['ייחוס + נספח מחבר'], sp
            if ok_book:
                return 'ייחוס', ['מאת פלוני'], sp
        return 'מעורב', ['שם המחבר ושני סימנים'], None
    if a and not b:
        return 'מחבר', ['סימן מחבר'], None
    if b and not a:
        return 'ספר', ['סימן ספר'], None
    if a and b:
        if BOOKFACT.search(body) and not LIFE.search(body):
            return 'ספר', ['עובדת חיבור או דפוס'], None
        return 'מעורב', ['שני סימנים'], None
    if PERSONAL_HINT.search(body):
        return 'ללא הכרעה', ['רמז אישי'], None
    return 'ספר', ['ברירת מחדל — אין סימן מחבר'], None


def norm(s):
    s = MARK.sub('', s)
    for x, y in (('״', '"'), ('׳', "'"), ('”', '"'), ('“', '"'), ('’', "'")):
        s = s.replace(x, y)
    return re.sub(r'\s+', ' ', s).strip().rstrip('.').strip()


def key(s):
    """מפתח כפילות: בלי סימני צבע, בלי מירכאות מכל סוג, בלי פיסוק ובלי רווחים."""
    s = MARK.sub('', s)
    return re.sub(r"""[\s"'׳״”“’«».,;:·\[\]()]+""", '', s)


def analyze(rec):
    d = rec.get('definition') or ''
    mre = mention_re(rec.get('author'))
    out, seen = [], set()
    tanakh = (rec.get('path') or '').startswith('תנ') and 1 <= (rec.get('otzaria_book_id') or 0) <= 39
    for color, seg in segments(d):
        for s in split_sentences(seg):
            cls, fl, parts = classify(s, mre)
            if tanakh and cls != 'אסור':
                cls, fl, parts = 'ספר', ['ספרי המקרא — מחוץ להיקף'], None
            k = key(s)
            if k in seen:
                cls, fl, parts = 'כפל', ['חוזר באותה הגדרה'], None
            if parts and cls in ('ייחוס', 'מפוצל') and parts.get('ראשון'):
                conn = parts['קישור']
                sm = short_mention(rec.get('author'))
                new_first = conn + ('' if conn == 'ל' else ' ') + sm
                parts['אחרי_אזכור'] = after_text(s.replace(parts['ראשון'], new_first, 1), parts['מחק'][1:])
            seen.add(k)
            out.append({'color': color, 'text': s, 'cls': cls, 'flags': fl, 'parts': parts})
    return out


def short_mention(author):
    """אזכור המחבר בפרוזה, בקיצור (הבעלים, 22.10): הכינוי; ואם אין — תואר + שם משפחה + ברכה
    («הרב סולובייצ'יק זצ"ל»); שם משפחה שנראה כשם מקום (מ…) — השם המלא בלי ברכה."""
    base, nobody, nicks = name_forms(author)
    if nicks:
        return nicks[0]
    toks = [w for w in nobody.split()]
    # מסירים «ב"ר X» / «בן X»
    clean, skip = [], 0
    for w in toks:
        if skip:
            skip -= 1
            continue
        if w in ('ב"ר', 'בן', 'בר'):
            skip = 1
            continue
        clean.append(w)
    t = TITLE_RE.match(base)
    title = t.group().strip() if t else ''
    bless = re.search(r'(זצ"ל|זצוק"ל|ע"ה|ז"ל|שליט"א|הי"ד)\s*$', (author or '').split('[')[0] + ' ' + (author or '').split(']')[-1])
    if len(clean) >= 2 and not (clean[-1].startswith('מ') and len(clean[-1]) >= 5) and len(toks) == len(clean):
        return ' '.join(x for x in (title, clean[-1], bless.group(1) if bless else '') if x)
    return base


def card_name(author):
    """השם שבכרטיס הספר: תואר + כינוי מוכר, בלי שם האב ובלי ברכה. בלי כינוי: תואר + שם פרטי + משפחה."""
    base, nobody, nicks = name_forms(author)
    t = TITLE_RE.match(base)
    title = t.group().strip() if t else ''
    if nicks:
        n0 = nicks[0]
        # כינוי בה' הידיעה עומד לבדו («החפץ חיים»); «רבנו» נשאר לפניו (יחס מיוחד); כינוי בלי ה' — עם התואר
        if n0.startswith('ה'):
            return ('רבנו ' if title == 'רבנו' else '') + n0
        return (title + ' ' + n0).strip()
    out, skip = [], 0
    for w in nobody.split():
        if skip:
            skip -= 1
            continue
        if w in ('ב"ר', 'בן', 'בר'):
            skip = 1
            continue
        out.append(w)
    return (title + ' ' + ' '.join(out)).strip()
