# sight_in.py : the near bank at dawn (Tools/place/short/dawn.hlsl) as a flat picture, /Game/Look/Short/M_Over: what the gunner sees over the river, drawn into a sheet of its own (FFGun.cpp). Only a new file under a new name
import unreal, os, sys
ROOT_ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); sys.argv = ['stuff.py', 'nothing']; exec(open(ROOT_ + 'Tools/stuff.py').read().split("if not only or 'mats' in only")[0])
NUM = dict(T=2.0, Boom=300.0, Px=.0003, Mx=-9.0, Yaw=.145, Pit=.006, Wide=.07, Asp=.5625, Gain=1.0)
m = make('/Game/Look/Short/M_Over', unreal.Material, unreal.MaterialFactoryNew()); put(m, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True); n = Net(m); uv = n.a('TextureCoordinate')
code = open(ROOT_ + 'Tools/place/short/dawn.hlsl').read().replace('out_float', 'out float') + '\nFDawn N; N.T = T; N.S = 0; N.Boom = Boom; N.Px = Px; N.Mx = Mx; float x = (UV.x - .5) * 2 * Wide, y = -(UV.y - .5) * 2 * Wide * Asp; float y1 = y * cos(Pit) + sin(Pit), z1 = cos(Pit) - y * sin(Pit); return N.see(x * cos(Yaw) + z1 * sin(Yaw), y1, z1 * cos(Yaw) - x * sin(Yaw), 0) * Gain;'
e = n.a('Custom', code=code, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3); L = []
for k in ['UV'] + list(NUM): c = unreal.CustomInput(); c.set_editor_property('input_name', k); L.append(c)
e.set_editor_property('inputs', L); n.l(uv, e, 'UV'); [n.l(n.num(k, v), e, k) for k, v in NUM.items()]; n.end(e, P.MP_EMISSIVE_COLOR); done(m); log('M_Over', 'made')
m = make('/Game/Look/Short/M_Pic', unreal.Material, unreal.MaterialFactoryNew()); put(m, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True); n = Net(m); t = n.tex('Pic', S.SAMPLERTYPE_LINEAR_COLOR, unreal.load_asset('/Engine/EngineResources/Black') or unreal.load_asset('/Engine/EngineResources/DefaultTexture'), n.a('TextureCoordinate')); n.end(t, P.MP_EMISSIVE_COLOR, 'RGB'); done(m); log('M_Pic', 'made')
