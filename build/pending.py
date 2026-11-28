# -*- coding: utf-8 -*-
"""1260 — שינויי הספרייה שהוכרעו ועוד לא מוזגו: נקלטים בתוסף כבר עכשיו.

**הוראת הבעלים, 25.10:** «התיקונים בתוסף לא צריכים להמתין לקבלת ה-PR. כל מה שהחלטנו ואימתנו — מוחל בתוסף.»
התוסף לוקח את נתיב המדף מן הספרייה 176 (`categoryPath`), ולפיכך מדף שהועבר ב-PR פתוח אינו מגיע אליו עד המיזוג.

## מה הכלי עושה (קריאה בלבד בספרייה; אין נגיעה בענפים, בשלט או ב-`_ol` החי)

1. **מיזוג מלאכותי** של ענפי ה-PR (`PENDING`) על `origin/main` — `git merge-tree --write-tree` ואחריו `git commit-tree`.
   נוצר אובייקט קומיט יתום בלבד; אף ענף אינו זז. התנגשות — הענף מדולג ומדווח.
2. **ההשוואה מול הספרייה 176** (`pipeline/1010/1010_hashvaat_176.py --rev <הקומיט המלאכותי>`) אל `ספרייה/1010_hashvaat_176_pending.json`.
3. **ספרים ששם הקובץ שלהם הועבר ואינם ב-`sefaria_metadata_changes.csv`** (ספרי דיקטה וכיוצא בהם, למשל «דרכי צדק») — מן
   `git diff -M --name-status`, אל `ספרייה/pending_meta.json` (`moves`: כותר ← נתיב מדף), ומשם ל-`P176` באורז.
4. `pending_meta.json` נושא את גיבובי הענפים שנמדדו, כדי שהבנייה תהיה ניתנת לשחזור גם אחר שהענף יזוז.

האורז (`1010`) מעדיף את הקובץ הזה על `1010_hashvaat_176_main.json`; **`BLA_PENDING=1` מכבה** (כלל 23) ומחזיר את `main` כמות שהוא.

שימוש:
    python "גירסת ביקורת/1260 — רבדי החיבור והמחבר/pending.py"            # בונה
    python "גירסת ביקורת/1260 — רבדי החיבור והמחבר/pending.py" --measure  # מודד בלבד: אילו ספרים עוברים מדף
"""
import argparse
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
ROOT = os.path.dirname(os.path.dirname(HERE))
OL = os.path.join(ROOT, 'PR למאגר אוצריא', '_ol')
OUTDIR = os.path.join(HERE, 'ספרייה')
HASHVAA = os.path.join(ROOT, 'pipeline', '1010', '1010_hashvaat_176.py')
BASE = 'origin/main'
# ענפי PR פתוחים שהוכרעו ואומתו, ושמשנים נתיב מדף. #435 — מדף החסידות (ספרי ראשית).
# #437 (שמות מחברים) אינו נכלל: הוא אינו משנה נתיב, ושמות המחברים נקלטים בשכבה נפרדת (`names_overlay.py`).
PENDING = ['chasidut-rishit-2026-10-25']
BOOK_ROOT = re.compile(r'(?:^|/)ספרים/אוצריא/(.+)/([^/]+)\.txt$')


def git(*a, env=None, ok=(0,)):
    e = dict(os.environ)
    e.update({'GIT_AUTHOR_NAME': 'Bshlomecha', 'GIT_AUTHOR_EMAIL': 'noreply@example.invalid',
              'GIT_COMMITTER_NAME': 'Bshlomecha', 'GIT_COMMITTER_EMAIL': 'noreply@example.invalid'})
    if env:
        e.update(env)
    r = subprocess.run(['git', '-C', OL, '-c', 'core.quotepath=false', '-c', 'gc.auto=0', *a], capture_output=True, env=e)
    if r.returncode not in ok:
        raise RuntimeError('git %s: %s' % (' '.join(a[:2]), r.stderr.decode('utf-8', 'replace')[:300]))
    return r.stdout.decode('utf-8'), r.returncode


def merge_all():
    """הקומיט המלאכותי, וגיבובי הענפים שנמזגו; ענף שמתנגש — מדולג."""
    base = git('rev-parse', BASE)[0].strip()
    cur, merged, skipped = base, {}, {}
    for br in PENDING:
        tip = git('rev-parse', br)[0].strip()
        out, rc = git('merge-tree', '--write-tree', cur, tip, ok=(0, 1))
        if rc:
            skipped[br] = out.strip().splitlines()[:5]
            continue
        tree = out.splitlines()[0].strip()
        cur = git('commit-tree', tree, '-p', cur, '-p', tip, '-m', 'pending: ' + br)[0].strip()
        merged[br] = tip
    return base, cur, merged, skipped


def moves_of(base, head):
    """ספרים שקובצם הועבר בין התיקיות: כותר ← נתיב המדף החדש (תיקיית האב שאחרי `ספרים/אוצריא/`)."""
    out = git('diff', '-M', '--name-status', base, head)[0]
    mv = {}
    for ln in out.splitlines():
        p = ln.split('\t')
        if len(p) == 3 and p[0].startswith('R'):
            a, b = BOOK_ROOT.search(p[1]), BOOK_ROOT.search(p[2])
            if a and b and a.group(2) == b.group(2) and a.group(1) != b.group(1):
                mv[b.group(2)] = b.group(1)
    return mv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--measure', action='store_true', help='מודד בלבד, בלא להריץ את ההשוואה')
    args = ap.parse_args()
    base, head, merged, skipped = merge_all()
    print('בסיס %s · קומיט מלאכותי %s' % (base[:8], head[:8]))
    for b, t in merged.items():
        print('  נמזג: %s @ %s' % (b, t[:8]))
    for b, why in skipped.items():
        print('  ** מדולג (התנגשות): %s — %s' % (b, why))
    mv = moves_of(base, head)
    print('  ספרים שקובצם הועבר:', len(mv))
    for k, v in sorted(mv.items()):
        print('    %s ← %s' % (k, v))
    if args.measure:
        return
    os.makedirs(OUTDIR, exist_ok=True)
    out = os.path.join(OUTDIR, '1010_hashvaat_176_pending.json')
    r = subprocess.run([sys.executable, '-X', 'utf8', HASHVAA, '--rev', head, '--out', out],
                       cwd=ROOT, capture_output=True, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    open(os.path.join(OUTDIR, 'pending_run.log'), 'wb').write(r.stdout + r.stderr)
    if r.returncode:
        raise SystemExit('ההשוואה נכשלה (%d): ראה pending_run.log' % r.returncode)
    meta = {'base': base, 'head': head, 'branches': merged, 'skipped': skipped, 'moves': mv}
    io.open(os.path.join(OUTDIR, 'pending_meta.json'), 'w', encoding='utf-8').write(
        json.dumps(meta, ensure_ascii=False, indent=1))
    print('  נכתב:', os.path.relpath(out, ROOT), '·', os.path.relpath(os.path.join(OUTDIR, 'pending_meta.json'), ROOT))


if __name__ == '__main__':
    main()
