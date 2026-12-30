# night_in.py : night.hlsl as a surface, /Game/Look/Short/M_Night: unlit, seen from inside a great ball round the eye. Needs graphics. Only a new file under a new name
import unreal, os, sys
ROOT_ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); H_ = os.environ.get('SHORT_DIR') or ROOT_ + 'Tools/place/short/'; sys.argv = ['stuff.py', 'nothing']; exec(open(ROOT_ + 'Tools/stuff.py').read().split("if not only or 'mats' in only")[0])
NUM = dict(T=3.0, Lamp=1.0, Boom=-1.0, Px=.0003, D=235.0, Lx=24.0, Ly=5.2, Ox=0.0, Oy=5.4, Gain=1.0)
def build(name, text, call, num):
    if os.environ.get('SHORT_ONLY', name) != name: return
    m = make('/Game/Look/Short/' + name, unreal.Material, unreal.MaterialFactoryNew()); put(m, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True); n = Net(m); e = n.a('Custom', code=text.replace('out_float', 'out float') + '\n' + call, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3); L = []
    for k in num: c = unreal.CustomInput(); c.set_editor_property('input_name', k); L.append(c)
    e.set_editor_property('inputs', L); [n.l(n.num(k, v), e, k) for k, v in num.items()]; n.end(e, P.MP_EMISSIVE_COLOR); done(m); log(name, 'made')
t = open(H_ + 'night.hlsl').read()
build('M_Night', t, 'FNight N; N.T = T; N.Lamp = Lamp; N.Boom = Boom; N.Px = Px; N.D = D; N.Lx = Lx; N.Ly = Ly; float3 d = -Parameters.CameraVector; return N.see(Ox, Oy, d.x, d.z, -d.y, Parameters.SvPosition.x * 1.13 + Parameters.SvPosition.y * 7.7) * Gain;', NUM)
DAY = dict(T=2.0, S=0.0, Boom=-1.0, Px=.0003, Mx=-9.0, Gain=1.0)
build('M_Dawn', open(H_ + 'dawn.hlsl').read(), 'FDawn N; N.T = T; N.S = S; N.Boom = Boom; N.Px = Px; N.Mx = Mx; float3 d = -Parameters.CameraVector; return N.see(d.x, d.z, -d.y, 0) * Gain;', DAY)
