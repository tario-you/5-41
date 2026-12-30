# check.py : every surface these scripts write, through Apple's shader compiler in a second, before a drawing turn is spent on it. The engine is a stand-in that only writes down what is wired to what
import sys, os, re, subprocess, types, tempfile; from unittest.mock import MagicMock
H = os.path.dirname(os.path.abspath(__file__)) + '/'; NODES = []
class Node:
    def __init__(s, k): s.k = k; s.p = {}; s.i = {}; NODES.append(s)
    def set_editor_property(s, n, v): s.p[n] = v
    def get_editor_property(s, n): return s.p.get(n)
class Inp(Node):
    def __init__(s): s.k = 'in'; s.p = {}
class MEL_(MagicMock): pass
mel = MagicMock(); mel.create_material_expression = lambda m, c, x=0, y=0: Node(c); mel.connect_material_property = lambda *a: True; mel.get_num_material_expressions = lambda m: 0
def conn(f, o, t, i): t.i[i] = (f, o); return True
mel.connect_material_expressions = conn; mel.get_material_expression_input_names = lambda e: ['UVs', 'MipBias'] if e.p.get('mip_value_mode') is not None else ['Value']
class U(types.ModuleType):
    def __getattr__(s, n):
        if n.startswith('__'): raise AttributeError(n)
        if n.startswith('MaterialExpression'): return n[18:]
        if n == 'MaterialEditingLibrary': return mel
        if n in ('CustomInput', 'CustomOutput'): return Inp
        if n == 'CustomMaterialOutputType': return types.SimpleNamespace(CMOT_FLOAT1=1, CMOT_FLOAT2=2, CMOT_FLOAT3=3, CMOT_FLOAT4=4)
        if n == 'LinearColor': return lambda *a, **k: a
        if n == 'EditorAssetLibrary': e = MagicMock(); e.does_asset_exist = lambda p: 'M_Set' not in p; e.list_assets = lambda *a: []; return e
        v = MagicMock(name=n); setattr(s, n, v); return v
sys.modules['unreal'] = u = U('unreal'); u.Paths = MagicMock(); u.Paths.convert_relative_path_to_full = lambda p: H + '../../'; u.Paths.project_dir = lambda: ''
def width(n, o):
    if n.k == 'Custom':
        for q in n.p.get('additional_outputs') or []:
            if q.p['output_name'] == o: return q.p['output_type']
        return n.p['output_type']
    if o in ('R', 'G', 'B', 'A'): return 1
    if o == 'RGBA': return 4
    return {'TextureCoordinate': 2, 'ScalarParameter': 1, 'Time': 1, 'PixelDepth': 1, 'PerInstanceRandom': 1, 'DepthFade': 1, 'Fresnel': 1}.get(n.k, 3)
bad = 0; jobs = [('ground.py', ['mat']), ('place.py', ['mats']), ('tent.py', ['mats']), ('old.py', ['far']), ('room.py', ['Works', 'mats', 'fresh']), ('wash.py', []), ('worksin.py', ['mats']), ('flooronly.py', []), ('wardin.py', ['mats']), ('trenchin.py', ['mats'])]
for f, a in jobs:
    NODES.clear(); sys.argv = [f] + a
    try: exec(compile(open(H + f).read(), f, 'exec'), {'__name__': '__main__', '__file__': H + f})
    except Exception as e: print(f, 'stopped at', type(e).__name__, str(e)[:160])
    src = '#include <metal_stdlib>\nusing namespace metal;\n#define lerp mix\n#define frac fract\n#define fmod(a,b) fmod(float(a),float(b))\n#define mul(m,v) ((v)*(m))\nstruct V_{float MaterialTextureDerivativeMultiply, GeneralPurposeTweak;}; constant V_ View={1,0}; static float4 Texture2DSampleGrad(float3 t,float s,float2 u,float2 x,float2 y){return float4(u,x)+t.xyzx+s+y.xyxy;} static float4 Texture2DSampleLevel(float3 t,float s,float2 u,float l){return float4(u,l,s)+t.xyzx;} static float4 UnpackNormalMap(float4 n){return n;}\n'; N = [n for n in NODES if n.k == 'Custom']; T = {1: 'float', 2: 'float2', 3: 'float3', 4: 'float4'}
    for j, n in enumerate(N): src += f'// {f} {j}\n{T[n.p["output_type"]]} f{j}({", ".join(f"{T[width(*n.i[q.p["input_name"]])]} {q.p["input_name"]}" for q in n.p["inputs"])}{"".join(f", thread {T[q.p["output_type"]]}& {q.p["output_name"]}" for q in n.p.get("additional_outputs") or [])}) {{ {"".join(f"float {q.p["input_name"]}Sampler=0; " for q in n.p["inputs"] if n.i[q.p["input_name"]][0].k == "TextureObjectParameter")}\n#line {j + 1} "{f}"\n' + re.sub(r'(?<![\w.])(\d+\.\d*|\.\d+)(?![\dfx])', r'\1f', re.sub(r'(\w+)\.(x{3})\b', r'float3(\1)', re.sub(r'\[(branch|unroll|loop)\]', '', n.p['code'].replace('\n', ' ')))) + '\n}\n'
    p = tempfile.mktemp('.metal', dir='/tmp/541/541u/place'); open(p, 'w').write(src); r = subprocess.run(['xcrun', '-sdk', 'macosx', 'metal', '-c', '-w', p, '-o', '/dev/null'], capture_output=True, text=True); e = [l for l in r.stderr.split('\n') if 'error' in l]; bad += len(e); print(f'{f}: {len(N)} pieces of code,', 'clean' if not e and r.returncode == 0 else 'WRONG'); [print('   ', l[:200]) for l in e[:8]]; e or r.returncode == 0 or print(r.stderr[:400]); os.remove(p)
sys.exit(bad > 0)
