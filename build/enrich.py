# -*- coding: utf-8 -*-
"""1260 — ההעשרה של שני הרבדים, מן המסירות של 25.10 (הוראת הבעלים: «כל המידע המסודר מן הממצאים — לחלון התוסף, במשבצות
הראויות להן, בציון המקור ובקישור פעיל»). **תצוגה בשעת האריזה בלבד: הקורפוס, `data/` ו-`pipeline/` אינם נוגעים.**

| המסירה | מה בה | איפה בתוסף |
| ---: | ---: | ---: |
| 1264 — מחברים מאומתים (abaye, ויקיפדיה, ויקינתונים, סדר הדורות, אוצר החכמה) | פסקה מוגהת ומקורות לכל מחבר | חלונית המחבר (`authorShelves[ad]`: `l` · `s` · `c`) |
| 1264 — `otzar_only` | עובדות מספרי העזר של אוצר החכמה, למחבר שאין לו ערך abaye | חלונית המחבר (`o`) |
| 1255 — עובדות על חיבורים | משפט אפור אחרי ראש ההגדרה, ומקורו | כרטיס החיבור (`definition` · `fx`) |
| 1252 נוסח חדש — ארבעה אבולעפיה | שנים, תקופה, וספרי כל אחד בקישור | חלונית המחבר (`l` · `bk`) |
| 1252 מדפים — נוסחי הבעלים שאושרו | קצר וארוך, וציון `makor` | הגדרת המדף (`madafDef`) |

**הצורה בנתונים:** `s` — מקורות `[תווית, כתובת, מזהה אוצר החכמה, לא-מסחרי, עמוד]` · `o` — עובדות `[נוסח, תווית, מזהה, עמוד]` ·
`bk` — ספרים `[כותר, מזהה מסד]` · `c` — קרדיט abaye · `fx` — מקורות עובדה על חיבור `[תווית, מזהה, עמוד]`.
**כל פריט נושא מקור, וקישור בלא כתובת אינו נמסר.** כותר שאינו בתוסף — נמנה ואינו נכתב. הרצה שנייה על מטען חדש — אותה תוצאה (החלה לפי מפתח).
**הדגלים:** `BLA_ENRICH=1` מכבה הכל · `BLA_ENRICH_AUTHORS=1` · `BLA_ENRICH_WORKS=1` · `BLA_ENRICH_SHELVES=1` מכבים כל אחד לבדו.
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import miyun as M  # noqa: E402
import rabadim as R  # noqa: E402

GO, GC = chr(0x2062), chr(0x2063)
HO, HC = chr(0x2061), chr(0x2064)
MARKS = re.compile('[⁠-⁤]')
LABELS_HE = {'wikipedia': 'ויקיפדיה', 'wikidata': 'ויקינתונים', 'seder_hadorot_segron': 'סדר הדורות המקוצר'}
NC_LABELS = {'סדר הדורות המקוצר'}


def nzs(s):
    return re.sub(r'\s+', ' ', str(s or '')).strip()


def strip_marks(s):
    return nzs(MARKS.sub('', str(s or '')))


def jload(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def paths(root):
    e = os.environ.get
    return {
        'in1264': e('BLA_P1264_IN') or os.path.join(root, 'review', '1264', '1264_input_chalonit_mechaber.json'),
        'h1264': e('BLA_P1264_H') or os.path.join(root, 'review', '1264', '1264_handoff_plugin.json'),
        'f1255': e('BLA_P1255') or os.path.join(root, 'review', '1255', 'לתוסף', 'עובדות-עם-מקור.json'),
        'f1245d': e('BLA_P1245D') or os.path.join(root, 'review', '1252-נוסח-חדש', 'לתוסף', 'עובדות-עם-מקור.json'),
        'sh_a': e('BLA_P1252_SHA') or os.path.join(root, 'review', '1252-מדפים', '1252-ענף-אושר-להחלה.json'),
        'sh_b': e('BLA_P1252_SHB') or os.path.join(root, 'review', '1252-מדפים', '1252-ארבע-שהוכרעו-להחלה.json'),
    }


_AU_STOP = {'רבי', 'רבנו', 'הרב', 'הגאון', 'בעל', 'זצ', 'ל', 'הי', 'ד', 'בן', 'בר', 'ב', 'ר', 'ר\'', 'מרן', 'רב'}


def _au_tokens(s):
    s = re.sub(r'[\[\]()"״׳\']', ' ', str(s or ''))
    return {w for w in re.split(r'[\s,.]+', s) if len(w) >= 2 and w not in _AU_STOP}


def _same_author(a, b):
    """שתי שורות מחבר של אותו אדם: חפיפת שתי תיבות שם לפחות (או כל תיבות הקצרה, כשהן פחות משתיים)."""
    ta, tb = _au_tokens(a), _au_tokens(b)
    if not ta or not tb:
        return True
    return len(ta & tb) >= min(2, len(ta), len(tb))


class Index:
    """תיבות לפי כותר (תיבה או כרך), וכותרי הקורפוס לפי מחבר."""

    def __init__(self, doc, recs):
        self.E = doc['entries']
        self.by_title = collections.defaultdict(list)     # כותר -> [(אינדקס תיבה, אינדקס כרך | None)]
        for i, e in enumerate(self.E):
            self.by_title[nzs(e.get('title'))].append((i, None))
            for j, x in enumerate(e.get('parts') or []):
                self.by_title[nzs(x.get('t'))].append((i, j))
        self.titles_of_author = collections.defaultdict(set)   # שורת מחבר בקורפוס (בלא סימנים) -> {כותרים}
        self.title_of_id = {}
        self.author_of_id = {}
        for r in recs:
            if not isinstance(r, dict):
                continue
            t = nzs(r.get('title'))
            if r.get('id') is not None:
                self.title_of_id[r.get('id')] = t
                self.author_of_id[r.get('id')] = strip_marks(r.get('author'))
            a = strip_marks(r.get('author'))
            if a and t:
                self.titles_of_author[a].add(t)

    def entries_of_authors(self, keys):
        """** ישויות המחבר — לפי כותר, וכותר הומונימי (שני מחברים, אותו כותר) של מחבר אחר אינו נכלל ** — 31.10, הבעלים: «על הרמח"ל מופיע מידע של
        הרשב"א». **בלא הסינון** הוכנסה לקבוצת הרמח"ל ישות של הרשב"א שנשאה `ad`, והמדף «הנפוץ» פשט אל כל הקבוצה (22 מדפים משותפים,
        77 ישויות). **ישות נכללת אם שורת המחבר שלה חופפת את המפתח (שתי תיבות שם, או כולן אם פחות), או שאין לה שורת מחבר.** `BLA_HOMONYM=1` מכבה."""
        ents = set()
        flt = os.environ.get('BLA_HOMONYM') != '1'
        for k in keys:
            kk = strip_marks(k)
            for t in self.titles_of_author.get(kk, ()):
                for i, _ in self.by_title.get(t, ()):
                    if flt:
                        ea = strip_marks(self.E[i].get('author'))
                        if ea and not _same_author(ea, kk):
                            continue
                    ents.add(i)
        return sorted(ents)

    def entries_of_ids(self, ids):
        """** כמו `entries_of_authors` — כותר הומונימי של מחבר אחר אינו נכלל (31.10; «שערי תשובה» של רבנו יונה ושל המרגליות); `BLA_HOMONYM=1` מכבה. **"""
        ents = set()
        flt = os.environ.get('BLA_HOMONYM') != '1'
        for rid in ids:
            ra = self.author_of_id.get(rid, '')
            for i, _ in self.by_title.get(self.title_of_id.get(rid, ''), ()):
                if flt and ra:
                    ea = strip_marks(self.E[i].get('author'))
                    if ea and not _same_author(ea, ra):
                        continue
                ents.add(i)
        return sorted(ents)


def panel_for(doc, E, ents, name):
    """אינדקס חלונית המחבר של התיבות: הקיים, או חדש (k=1) שנתלה בהן."""
    AS = doc['authorShelves']
    ads = collections.Counter(E[i].get('ad') for i in ents if isinstance(E[i].get('ad'), int) and 0 <= E[i]['ad'] < len(AS))
    # ** מדף שאינו של מחבר זה אינו נבחר — 31.10, הבעלים: «על הרמח"ל מופיע מידע של הרשב"א.» **
    #    `ents` נבנה לפי כותרים, וכותר שהוא הומונים (שני מחברים, אותו כותר) הכניס לקבוצה ישות של מחבר אחר שכבר נושאת `ad`;
    #    ו«הנפוץ ביותר» פשט אל כל קבוצת המחבר (נמדד ב-0.11.3: 22 מדפים משותפים למחברים שונים, 77 ישויות; «הרמח"ל» ← «רבנו הרשב"א», 40).
    #    **המדף נבחר רק אם שמו נוגע בשם המחבר או בשורת המחבר של אחת מישויותיו (חפיפת תיבות שם).** `BLA_PANEL_OWN=1` מכבה.
    if ads and os.environ.get('BLA_PANEL_OWN') != '1':
        _nm = lambda s: {w for w in re.split(r'[\s,]+', re.sub(r'[\[\]()"״⁠-⁤]', ' ', str(s or ''))) if len(w) >= 2
                         and w not in ('רבי', 'רבנו', 'הרב', 'בעל', 'זצ', 'ל', 'בן', 'בר', 'ב', 'ר')}
        _mine = _nm(name)
        for _i in ents:
            _mine |= _nm(E[_i].get('author'))
        _ok = collections.Counter()
        _mine_lines = [strip_marks(E[_i].get('author')) for _i in ents if E[_i].get('author')]
        for _ad, _c in ads.items():
            _sn = _nm(AS[_ad].get('n'))
            if _sn & _mine or any(_w in _mine for _w in _sn):
                _ok[_ad] = _c
                continue
            # מדף על שם הספר או כינוי («הפרי מגדים», «הרמ"ה») — מתקבל אם הישויות שכבר נושאות אותו הן של אותו מחבר
            _hold = [strip_marks(E[_j].get('author')) for _j in range(len(E)) if E[_j].get('ad') == _ad and E[_j].get('author')]
            if any(_same_author(_h, _m) for _h in _hold for _m in _mine_lines):
                _ok[_ad] = _c
        ads = _ok
    if ads:
        idx = ads.most_common(1)[0][0]
    else:
        AS.append({'n': name, 't': '', 'l': '', 'k': 1})
        idx = len(AS) - 1
    for i in ents:
        if E[i].get('ad') is None:
            E[i]['ad'] = idx
    return idx


def add_line(a, text):
    if not text:
        return
    cur = a.get('l') or ''
    if text in cur:
        return
    a['l'] = (cur + '\n' + text) if cur else text


def add_src(a, label, url='', oz=0, nc=0, page=0):
    """מקור למחבר. **קישור מקוון אינו נמסר** (הבעלים, 25.10: «קישורים מקוונים לא צריכים להיות מוצגים — רק אם יש קישור למכלול אופליין,
    נעשה בעתיד»): מקור מקוון נמסר כציון בלבד (תווית, בלא כתובת), ורק מקור באוצר החכמה (מקומי) נושא קישור פעיל."""
    if not label:
        return False
    s = a.setdefault('s', [])
    key = (label, oz, page)
    if any((x[0], x[2], x[4]) == key for x in s):
        return False
    s.append([label, '', oz or 0, 1 if nc else 0, page])
    return True


def short_oz_label(label):
    """«אוצר החכמה: לקדושים אשר בארץ, ב (מערכת ג), עמוד סריקה 60» — כמות שהיא, בלי הקידומת."""
    return re.sub(r'^אוצר החכמה:\s*', 'אוצר החכמה — ', str(label or '')).replace(', None,', ',')


def apply_authors(doc, idx, recs, P, flags, stats, why):
    E = doc['entries']
    if not os.path.exists(P['in1264']):
        stats['1264 — הקובץ חסר'] += 1
        return
    inp = jload(P['in1264'])
    H = jload(P['h1264']) if os.path.exists(P['h1264']) else {}
    people = {x['abaye_id']: x for x in H.get('people', [])}
    for it in inp.get('items', []):
        keys = [it['author']] + list(it.get('also') or [])
        ents = idx.entries_of_authors(keys)
        if not ents:
            stats['1264 — מחבר שאין לו תיבה בתוסף'] += 1
            continue
        par = it.get('paragraph') or ''
        if par.count(GO) != par.count(GC) or par.count(HO) != par.count(HC) or HO in par:
            stats['1264 — פסקה שנדחתה: סימני צבע'] += 1
            why.append((it['author'], '1264', 'סימני צבע'))
            continue
        a_i = panel_for(doc, E, ents, R.disp_name(it['author']))
        a = doc['authorShelves'][a_i]
        before = len(a.get('l') or '')
        add_line(a, par)
        stats['1264 — פסקאות מחבר'] += 1
        if before == 0 and not a.get('t'):
            stats['1264 — חלוניות חדשות'] += 1
        a['c'] = 1
        p = people.get(it.get('abaye_id')) or {}
        for s in p.get('sources', []):
            lab = LABELS_HE.get(s.get('label'), s.get('label'))
            if add_src(a, lab, s.get('url') or '', 0, 1 if lab in NC_LABELS else 0):
                stats['1264 — קישורי מקור'] += 1
        for sec, v in (p.get('sections') or {}).items():
            if sec != 'otzar':
                continue
            for f in v.get('items', []):
                if f.get('status') != 'black-candidate' or f.get('duplicate_of_abaye') or f.get('verdict') == 'סותר':
                    continue
                for l in f.get('links', []):
                    oz = (l.get('otzar') or {}).get('id')
                    if oz and add_src(a, short_oz_label(l.get('label')), '', int(oz), 0, int(l.get('scan_page') or 0)):
                        stats['1264 — קישורי אוצר החכמה'] += 1
    for x in H.get('otzar_only', []):
        ents = idx.entries_of_ids(x.get('rec_ids') or []) or idx.entries_of_authors([x['author']])
        if not ents:
            stats['1264 — אוצר החכמה בלבד: אין תיבה'] += 1
            continue
        a_i = panel_for(doc, E, ents, R.disp_name(x['author']))
        a = doc['authorShelves'][a_i]
        o = a.setdefault('o', [])
        for f in x.get('facts', []):
            if f.get('status') != 'black-candidate' or f.get('verdict') == 'סותר':
                continue
            for l in f.get('links', [])[:1]:
                oz = (l.get('otzar') or {}).get('id')
                if not oz:
                    continue
                row = [nzs(f.get('kind')) + ': ' + nzs(f.get('text')), short_oz_label(l.get('label')), int(oz), int(l.get('scan_page') or 0)]
                if row not in o:
                    o.append(row)
                    stats['1264 — עובדות אוצר החכמה בלבד'] += 1
        if not o:
            a.pop('o', None)


def apply_abulafia(doc, idx, P, stats):
    if not os.path.exists(P['f1245d']):
        return
    d = jload(P['f1245d'])
    E = doc['entries']
    gk = lambda s: M.norm(M.name_forms(s)[0])
    by_gk = collections.defaultdict(list)
    for i, e in enumerate(E):
        a = strip_marks(e.get('author'))
        if a:
            by_gk[gk(a)].append(i)
    for x in d.get('mechaber', []):
        ents = by_gk.get(gk(x['mechaber_key']))
        if not ents:
            stats['אבולעפיה — מחבר שאין לו תיבה'] += 1
            continue
        a_i = panel_for(doc, E, ents, R.disp_name(x['mechaber_key']))
        a = doc['authorShelves'][a_i]
        bits = [nzs(x.get('years')), nzs(x.get('epoch')), nzs(x.get('known_for'))]
        add_line(a, ' · '.join(b for b in bits if b))
        for s in x.get('sefarim_in_library', []):
            if s.get('db_book_id') and s.get('title'):
                row = [nzs(s['title']), int(s['db_book_id'])]
                if row not in a.setdefault('bk', []):
                    a['bk'].append(row)
                    stats['אבולעפיה — ספרים בקישור'] += 1
        stats['אבולעפיה — מחברים'] += 1


def insert_after_head(txt, ins):
    """«משפט אפור אחרי הראש» (1255): ראש שחור — לפני הסימן הראשון; ראש שהוא עצמו אפור או חום — אחר סגירתו; ובלא סימן — בסוף."""
    st = txt.lstrip()
    lead = len(txt) - len(st)
    if st[:1] in (GO, HO):
        depth = 0
        for k, ch in enumerate(st):
            if ch in (GO, HO):
                depth += 1
            elif ch in (GC, HC):
                depth -= 1
                if depth <= 0:
                    pos = lead + k + 1
                    rest = txt[pos:].lstrip()
                    return txt[:pos] + ' ' + ins + (' ' + rest if rest else '')
        return txt.rstrip() + ' ' + ins
    m = re.search('[⁡⁢]', txt)
    if m:
        return txt[:m.start()].rstrip() + ' ' + ins + ' ' + txt[m.start():]
    return (txt.rstrip() + ' ' + ins) if txt.strip() else ins


def apply_works(doc, idx, P, stats, why):
    E = doc['entries']
    if not os.path.exists(P['f1255']):
        stats['1255 — הקובץ חסר'] += 1
        return
    d = jload(P['f1255'])
    for r in d.get('records', []):
        # ** `ain` — נבדק בעין מול תמונת העמוד, ומאומת מ-`kod` (תיקון חלון 1255, 25.10); `muamad` אינו נמסר ואינו נכנס **
        # ** `status` (חלון 1255, 25.10): «ייחוס שנדחה — להמתין» (רשומה ב-SHAGUY) אינו נכנס עד שהבעלים יכריע; «עומד» בלבד **
        if r.get('status') not in (None, 'עומד'):
            stats['1255 — ייחוס שנדחה, ממתין'] += 1
            continue
        facts = [f for f in r.get('chibur', [])
                 if f.get('matzav') in ('kod', 'ain') and f.get('uvda') and f.get('status') in (None, 'עומד')]
        if not facts:
            continue
        hits = idx.by_title.get(nzs(r.get('title')), [])
        if not hits:
            stats['1255 — חיבור שאין לו תיבה'] += 1
            why.append((str(r.get('rec_id')) + ' · ' + nzs(r.get('title')), '1255', 'חיבור שאין לו תיבה'))
            continue
        i, j = hits[0]
        e = E[i]
        holder, field = (e, 'definition') if j is None else (e['parts'][j], 'd')
        txt = holder.get(field) or ''
        for f in facts:
            sent = nzs(f['uvda']).rstrip('.') + '.'
            if sent in MARKS.sub('', txt):
                continue
            holder[field] = insert_after_head(txt, GO + sent + GC)
            txt = holder[field]
            mk = f.get('mekor') or {}
            oz = mk.get('otzar_id') or mk.get('makor_id')
            if oz:
                lab = nzs(mk.get('sefer'))
                if mk.get('kerech') and mk['kerech'] != 'כרך יחיד':
                    lab += ', ' + nzs(mk['kerech'])
                if mk.get('amud_sriqa'):
                    lab += ', עמוד סריקה ' + str(mk['amud_sriqa'])
                row = ['אוצר החכמה — ' + lab, int(oz), int(mk.get('amud_sriqa') or 0)]
                if row not in e.setdefault('fx', []):
                    e['fx'].append(row)
            stats['1255 — עובדות על חיבורים'] += 1
        if e.get('fx') is not None and not e['fx']:
            e.pop('fx')


FIELD_HE = {'author_years': 'שנות המחבר', 'pub': 'שנת הדפוס', 'place': 'מקום הדפוס', 'comp': 'שנת החיבור'}


def clean_book(b):
    """תווית המקור, בלי מזהי ויקינתונים/abaye (`Q123`) ובלא רישום תהליך."""
    s = re.sub(r'\s*\bQ\d+\b', '', str(b or ''))
    return re.sub(r'\s+', ' ', s).strip(' ·,')


def apply_mekorot(doc, idx, recs, stats, why):
    """`mekorot_shdot` שבקורפוס (1255 · 1259 · 1264): לכל שדה מובנה — מקורו. **שנות המחבר ← חלונית המחבר (`s`); שנת/מקום דפוס וחיבור ← שורת «מקור» בכרטיס (`fx`).**
    ציון בלבד כשאין מזהה אוצר החכמה; קישור פעיל — רק לאוצר החכמה. מקור «מפי הבעלים» (רישום תהליך) אינו נמסר ללומד."""
    E = doc['entries']
    for r in recs:
        if not isinstance(r, dict) or not r.get('mekorot_shdot'):
            continue
        hits = idx.by_title.get(nzs(r.get('title')), [])
        ents = sorted({i for i, _ in hits})
        if not ents:
            stats['מקורות שדה — רשומה שאין לה תיבה'] += 1
            continue
        for it in r['mekorot_shdot']:
            f = it.get('field')
            if f not in FIELD_HE:
                continue
            book = clean_book(it.get('book'))
            if not book or 'הבעלים' in book:
                stats['מקורות שדה — רישום תהליך, לא נמסר'] += 1
                continue
            oz = int(it['otzar_id']) if it.get('otzar_id') else 0
            pg = str(it.get('page') or '').strip()
            page = int(pg) if pg.isdigit() else 0
            label = FIELD_HE[f] + ' — ' + book + ((', עמוד ' + pg) if (pg and oz) else '')
            if f == 'author_years':
                ads = [E[i].get('ad') for i in ents if isinstance(E[i].get('ad'), int)]
                if not ads:
                    stats['מקורות שדה — מחבר שאין לו חלונית'] += 1
                    continue
                a = doc['authorShelves'][collections.Counter(ads).most_common(1)[0][0]]
                if add_src(a, label, '', oz, 0, page):
                    stats['מקורות שדה — שנות המחבר (חלונית)'] += 1
            elif oz:
                i = ents[0]
                row = [label, oz, page]
                if row not in E[i].setdefault('fx', []):
                    E[i]['fx'].append(row)
                    stats['מקורות שדה — דפוס וחיבור (כרטיס)'] += 1


def parse_link(l):
    """`otzaria://open/book/<מזהה>?index=<שורה>&m=<ראש המובאה>` ← [מזהה, שורה, ראש]; אחרת None."""
    from urllib.parse import urlsplit, parse_qs
    try:
        u = urlsplit(str(l or ''))
        bid = int(u.path.strip('/').split('/')[-1])
        q = parse_qs(u.query)
        return [bid, int((q.get('index') or ['0'])[0]), (q.get('m') or [''])[0]]
    except Exception:
        return None


def db_titles(ids, root):
    """כותרי הספרים במסד המותקן לפי מזהה — קריאה בלבד (`?mode=ro&immutable=1`); ובלא מסד — None (הקישורים נמסרים כמות שהם)."""
    p = os.environ.get('BLA_SEFORIM_DB') or os.path.join(os.environ.get('PROGRAMDATA', ''), 'otzaria', 'books', 'seforim.db')
    if not os.path.exists(p):
        return None
    import sqlite3
    con = sqlite3.connect('file:%s?mode=ro&immutable=1' % p.replace('\\', '/'), uri=True)
    out = {}
    ids = sorted(set(ids))
    for k in range(0, len(ids), 400):
        ch = ids[k:k + 400]
        for i, t in con.execute('select id, title from book where id in (%s)' % ','.join('?' * len(ch)), ch):
            out[i] = nzs(t)
    con.close()
    return out


def apply_chazal(doc, idx, madaf_norm, root, stats, why):
    """מובאות חז"ל מגוף ספרי אוצריא (1261): ממשבצת-היעד המאומתת בלבד (`1261_mafteach_yaadim.json`) — מדף ← `madafDef[k].aq` · חיבור ← `aq` ·
    מחבר ← `q` בחלונית. **רק מובאת העיקר (`ikar`)**, והמקבילות — ציונים מקושרים תחתיה (`p`). לא נכנסים: `bodek.ok = N` · ספק (`v = D`) ·
    יעד שאינו מאומת · יעד חופשי. «…» בצד הקטוע. **הלשון כלשונה מן הקובץ, ואינה מודפסת.** ההחלה לפי `id` (הקובץ הסופי יחליף את הביניים).
    הקישור נבדק מול המסד המותקן (מזהה ספר ← כותר); שאינו תואם — המובאה נכנסת בלא קישור."""
    base = os.path.join(root, 'חלונות', '1261-מקורות-ראשוניים')
    res = os.path.join(base, 'תוכן-פרטי', 'תוצאות')
    final = os.path.join(res, '1261_muvaot_chazal.json')
    interim = os.path.join(res, '1261_muvaot_chazal_beinayim.json')
    # ** הקובץ הסופי (29.10) — במבנה אחר (מזהים חדשים ו-`prev_id`, `display`, `makbilot`, הכרעות הבעלים), ומוחל ב-`1318 — הבנייה מחדש/
    #    mesirot.apply_1261`; כאן — קובץ הביניים בלבד, וכשאין סופי. **
    if os.path.exists(final) and not os.environ.get('BLA_P1261'):
        stats['חז"ל — הקובץ הסופי קיים, ומוחל ב-mesirot'] += 1
        return
    path = os.environ.get('BLA_P1261') or interim
    kpath = os.environ.get('BLA_P1261_KEY') or os.path.join(base, 'נתונים', '1261_mafteach_yaadim.json')
    if not (os.path.exists(path) and os.path.exists(kpath)):
        stats['חז"ל — קובץ חסר'] += 1
        return
    recs = jload(path)
    recs = recs if isinstance(recs, list) else (recs.get('records') or [])
    Y = jload(kpath).get('yaadim') or {}
    by_group = collections.defaultdict(list)
    for r in recs:
        if not r.get('ikar') and r.get('group'):
            by_group[r['group']].append(r)
    titles = db_titles({(parse_link(r.get('link')) or [0])[0] for r in recs}, root)
    E = doc['entries']
    md = doc.get('madafDef') or {}
    byn = {madaf_norm(k): k for k in md}

    def link_of(r):
        u = parse_link(r.get('link'))
        if not u:
            return None
        if titles is not None and nzs(titles.get(u[0])) != nzs(r.get('title')):
            stats['חז"ל — קישור שאינו תואם למסד, נמסר בלא קישור'] += 1
            return None
        return u

    def cite_of(r):
        c = nzs(r.get('cite'))
        t = nzs(r.get('title'))
        return c if (not t or t in c) else c + ', ' + t

    def item(r):
        text = str(r.get('text') or '')
        if not text.strip():
            return None
        if r.get('more') in ('before', 'both'):
            text = '… ' + text
        if r.get('more') in ('after', 'both'):
            text = text + ' …'
        it = {'i': r['id'], 'text': text, 'cite': cite_of(r)}
        u = link_of(r)
        if u:
            it['u'] = u
        ps = []
        for pr in by_group.get(r.get('group') or '', []):          # `parallels` בקובץ — תוויות; והמקבילות עצמן — רשומות הקבוצה שאינן העיקר
            pu = link_of(pr)
            row = [cite_of(pr), pu] if pu else None
            if row and (pr.get('bodek') or {}).get('ok') != 'N' and not any(x[0] == row[0] for x in ps):
                ps.append(row)
        if ps:
            it['p'] = ps
        return it

    def put(lst, it):
        if any(x.get('i') == it['i'] for x in lst):
            return False
        lst.append(it)
        return True

    for r in recs:
        if not r.get('ikar'):
            continue
        if (r.get('bodek') or {}).get('ok') == 'N':
            stats['חז"ל — נפסל בבדיקה'] += 1
            continue
        if r.get('v') == 'D':
            stats['חז"ל — ספק, מושהה'] += 1
            continue
        ts = [t for t in (r.get('t') or []) if (Y.get(t) or {}).get('status') == 'מאומת' and Y[t].get('slot') not in (None, 'none')]
        if not ts:
            stats['חז"ל — בלא יעד מאומת'] += 1
            continue
        it = item(r)
        if not it:
            continue
        placed = False
        for t in ts:
            y = Y[t]
            if y['slot'] == 'shelf':
                k = byn.get(madaf_norm(y['keys'][0]['shelf_path']))
                if k is None:
                    stats['חז"ל — מדף שאינו במטען'] += 1
                    why.append((y['keys'][0]['shelf_path'], 'חז"ל', 'מדף שאינו במטען'))
                    continue
                if isinstance(md[k], str):
                    md[k] = {'text': md[k]}
                if put(md[k].setdefault('aq', []), it):
                    stats['חז"ל — מובאות במדפים'] += 1
                    placed = True
            elif y['slot'] in ('book', 'books'):
                for key in y['keys']:
                    ents = sorted({i for i, _ in idx.by_title.get(nzs(key.get('title')), ())})
                    if not ents:
                        stats['חז"ל — חיבור שאינו בתוסף'] += 1
                        continue
                    if put(E[ents[0]].setdefault('aq', []), it):
                        stats['חז"ל — מובאות בחיבורים'] += 1
                        placed = True
            elif y['slot'] == 'author':
                for key in y['keys']:
                    ents = idx.entries_of_authors([key.get('author')])
                    if not ents:
                        stats['חז"ל — מחבר שאין לו תיבה'] += 1
                        continue
                    a = doc['authorShelves'][panel_for(doc, E, ents, R.disp_name(key.get('author')))]
                    if put(a.setdefault('q', []), it):
                        stats['חז"ל — מובאות במחברים'] += 1
                        placed = True
        stats['חז"ל — מובאות שהוצבו' if placed else 'חז"ל — מובאות שלא הוצבו'] += 1


def apply_shelves(doc, P, madaf_norm, stats, why):
    md = doc.get('madafDef') or {}
    if not md:
        return
    byn = {madaf_norm(k): k for k in md}
    for key in ('sh_a', 'sh_b'):
        if not os.path.exists(P[key]):
            stats['מדפים — קובץ חסר: ' + key] += 1
            continue
        for x in jload(P[key]):
            k = byn.get(madaf_norm(x.get('path')))
            if k is None:
                stats['מדפים — נתיב שאינו במטען'] += 1
                why.append((x.get('path'), 'מדף', 'נתיב שאינו במטען'))
                continue
            long_ = nzs(x.get('long'))
            short = nzs(x.get('short'))
            if not long_:
                continue
            cur = md[k]
            if isinstance(cur, str):
                cur = {'text': cur}
            if nzs(cur.get('text')) == long_ and nzs(cur.get('short')) == short:
                stats['מדפים — כבר כמות שהם'] += 1
                continue
            cur['text'] = long_
            if short:
                cur['short'] = short
            if x.get('makor'):
                cur['m'] = nzs(x['makor'])
            md[k] = cur
            stats['מדפים — נוסח בעלים שהוחל'] += 1


def run(doc, recs, root, madaf_norm, flags=None):
    flags = flags or {}
    stats = collections.Counter()
    why = []
    P = paths(root)
    idx = Index(doc, recs)
    if not flags.get('authors'):
        apply_authors(doc, idx, recs, P, flags, stats, why)
        apply_abulafia(doc, idx, P, stats)
    if not flags.get('works'):
        apply_works(doc, idx, P, stats, why)
    if not flags.get('authors') or not flags.get('works'):
        apply_mekorot(doc, idx, recs, stats, why)
    if not flags.get('shelves'):
        apply_shelves(doc, P, madaf_norm, stats, why)
    if not flags.get('chazal'):
        apply_chazal(doc, idx, madaf_norm, root, stats, why)
    return {'stats': dict(stats), 'why': why}
