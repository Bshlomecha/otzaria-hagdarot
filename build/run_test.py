# -*- coding: utf-8 -*-
"""1260 — בניית בדיקה של האורז המאוחד, בלא נגיעה ברשמי: לא ב«תוסף/» (נתונים, מניפסט), לא ב«תוסף — החבילה», ולא בגליון 1010.

כל הפלט אל `בדיקה/` שבתיקייה זו: עותק של דף התוסף (`plg/`), החבילה (`out/`), עבודה (`work/`) והגליונות.
הרצה (כ-6 דקות):  python "גירסת ביקורת/1260 — רבדי החיבור והמחבר/run_test.py" > build.log
דגלים (משתני סביבה): BLA_RABADIM=1 מכבה את הרבדים · BLA_RABADIM_SHORT=1 · BLA_RABADIM_SPLIT=1
"""
import importlib.util as iu
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
T = os.path.join(HERE, 'בדיקה' + os.environ.get('BDIKA_SUFFIX', ''))
os.makedirs(T, exist_ok=True)
PLG = os.path.join(T, 'plg')
if os.path.exists(PLG):
    shutil.rmtree(PLG)
# ** `BDIKA_PLG` — תיקיית הדף (פריט 1318: `תוסף — חדש`); ובלעדיו — `תוסף` כבתחילה **
shutil.copytree(os.path.join(ROOT, os.environ.get('BDIKA_PLG') or 'תוסף'), PLG, ignore=shutil.ignore_patterns('data'))
os.chdir(ROOT)
sys.argv = ['1010', '--apply']
sp = iu.spec_from_file_location('m1010_bdika', os.path.join(ROOT, 'גירסת ביקורת', '1010 — מקור נפתח המאוחד.py'))
mod = iu.module_from_spec(sp)
sp.loader.exec_module(mod)
mod.OUTM = os.path.join(T, 'out')
mod.PLG = PLG
mod.m.PLG = PLG                       # ** ו-260 עצמה — שלא תכתוב אל «תוסף/data» **
mod.SHEET = os.path.join(T, 'gilayon.xlsx')
mod.RABSHEET = os.path.join(T, 'rabadim.xlsx')
mod.WORK = os.path.join(T, 'work')
mod.m.MIRSHAM_B = os.path.join(T, 'mirsham_bakashot.json')   # ** ולא אל review/ של הראשי **
os.makedirs(mod.OUTM, exist_ok=True)
os.makedirs(mod.WORK, exist_ok=True)
mod.main()
