# short-idle.py OUT.json : the recorded idle of one body (soldier 04), for short-real.py. LIGHT=2 Tools/ue.sh NAME port/short-idle.py OUT.json
import sys, os, re, unreal
s = open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Tools/gaits.py', encoding='utf8').read(); s, k = re.subn(r"KIND = \([^)]*\)", "KIND = ('soldier_Military_Male_04',)", s); assert k == 1
os.environ['GAITS_SRC'] = 'MM_Idle'; sys.argv = ['gaits.py', 'out', sys.argv[1]]; exec(compile(s, 'gaits', 'exec'))
