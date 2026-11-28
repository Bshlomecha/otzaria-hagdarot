# -*- coding: utf-8 -*-
"""1260 — מדידה יבשה של ההעשרה על מטען שכבר נבנה (ארכיון), בלא בנייה: מניינים בלבד.

    python measure_enrich.py <ארכיון>          # ברירת מחדל: 0.10.31 הרשמית
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')
import enrich as EN  # noqa: E402
import verify_1260 as V  # noqa: E402


def madaf_norm(s):
    s = str(s or '')
    for a in (chr(0x05f4), chr(0x201d), chr(0x201c), "''"):
        s = s.replace(a, '"')
    for a in (chr(0x05f3), chr(0x2019)):
        s = s.replace(a, "'")
    s = re.sub(r'\s*/\s*', '/', s)
    return re.sub(r'\s+', ' ', s).strip()


if __name__ == '__main__':
    arc = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'תוסף — החבילה', 'org.bshlomecha.otzaria-hagdarot-0.10.31.otzplugin')
    man, h, doc = V.load(arc)
    R_ = json.load(open(os.path.join(ROOT, 'data', 'records_final.json'), encoding='utf-8'))
    R_ = R_['records'] if isinstance(R_, dict) else R_
    n0 = len(doc['authorShelves'])
    rep = EN.run(doc, R_, ROOT, madaf_norm)
    for k, v in sorted(rep['stats'].items(), key=lambda z: -z[1]):
        print('%6d  %s' % (v, k))
    AS = doc['authorShelves']
    print('חלוניות לפני:', n0, '· אחרי:', len(AS), '· עם מקורות:', sum(1 for a in AS if a.get('s')), '· עם עובדות אוצר:', sum(1 for a in AS if a.get('o')),
          '· עם קרדיט:', sum(1 for a in AS if a.get('c')), '· עם ספרים:', sum(1 for a in AS if a.get('bk')))
    print('תיבות עם fx:', sum(1 for e in doc['entries'] if e.get('fx')), '· נתיבי מדף שנדחו:', sum(1 for w in rep['why'] if w[1] == 'מדף'))
    json.dump({'stats': rep['stats'], 'why': rep['why']}, open(os.path.join(HERE, '_מדידת_העשרה.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
