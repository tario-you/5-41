# wash.py : the washing on the line as cloth with its cut-out. M_SetCanvas has no opacity mask, so every garment hung on a black panel (Tario's copy, 12-28, 4:51 AM). The big sheet keeps M_SetCanvas
import unreal, sys, os
H_ = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/'); src = open(H_ + 'place.py').read(); keep, sys.argv = sys.argv, ['x', 'none']; exec(src[:src.index("if 'mats' in do")]); sys.argv = keep; exec(open(H_ + 'washcolours.py').read()); TC = unreal.TextureCompressionSettings
def png(n, **kw):
    t = unreal.AssetImportTask(); put(t, filename=W + f'wash/{n}.png', destination_path=LK + 'Wash', destination_name=n, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); g = E.load_asset(LK + 'Wash/' + n); put(g, never_stream=True, address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP, **kw); E.save_asset(LK + 'Wash/' + n, False); return g
PIC = {k: (png(f'wash_{k}_c', srgb=True, compression_settings=TC.TC_DEFAULT, do_scale_mips_for_alpha_coverage=True, alpha_coverage_thresholds=unreal.Vector4(0, 0, 0, .4)), png(f'wash_{k}_n', srgb=False, compression_settings=TC.TC_NORMALMAP)) for k in TINT}
m = make(LK + 'M_SetWash', unreal.Material, unreal.MaterialFactoryNew()); put(m, two_sided=True, blend_mode=unreal.BlendMode.BLEND_MASKED, opacity_mask_clip_value=.4, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); n = Net(m)
uv = n.a('TextureCoordinate'); c = n.tex('Colour', S.SAMPLERTYPE_COLOR, PIC['shirt'][0], uv); nn = n.tex('Normal', S.SAMPLERTYPE_NORMAL, PIC['shirt'][1], uv); wu = n.hlsl('return U*float2(WX,WY);', {'U': (uv, ''), 'WX': (n.num('WX', 4.), ''), 'WY': (n.num('WY', 4.), '')}, F2); wv = n.tex('Weave', S.SAMPLERTYPE_NORMAL, E.load_asset(TX + 'poly_wool_herringbone_nor_jpg'), wu)
com = {'C': (c, 'RGBA'), 'Tint': (n.col('Tint', (.4, .4, .4)), '')}
n.end(n.hlsl('return C.rgb*Tint;', com), P.MP_BASE_COLOR); n.end(n.hlsl('return C.rgb*Tint*Through*float3(1.06,1.0,.92);', dict(com, Through=(n.num('Through', .5), ''))), P.MP_SUBSURFACE_COLOR); n.end(c, P.MP_OPACITY_MASK, 'A')
n.end(n.hlsl('return normalize(float3(M.xy*Deep+K.xy*Rough,M.z));', {'M': (nn, 'RGB'), 'K': (wv, 'RGB'), 'Deep': (n.num('Deep', 1.0), ''), 'Rough': (n.num('Rough', .5), '')}), P.MP_NORMAL); n.end(n.num('Dull', .86), P.MP_ROUGHNESS); n.end(n.num('Shine', .18), P.MP_SPECULAR)
for u in ('NANITE', 'INSTANCED_STATIC_MESHES'): MEL.set_material_usage(m, getattr(unreal.MaterialUsage, 'MATUSAGE_' + u))
try: MEL.recompile_material(m)
except Exception as e: log('recompile', str(e)[:120])
E.save_asset(m.get_path_name(), False); log('surface M_SetWash, blend', m.get_editor_property('blend_mode'))
for old, k, w, h, thr, rough in ((125, 'shirt', .82, 1.02, .55, .35), (127, 'tunic', 1.0, .98, .22, .9), (129, 'legs', .62, 1.12, .22, .9), (133, 'socks', .26, .36, .3, .9), (135, 'johns', .92, 1.62, .22, .7), (137, 'bib', .66, 1.42, .28, .6), (139, 'shirt2', .74, .92, .55, .35)):   # the same instances the map hangs them with, so the map stays as it is
    q = LK + f'Old/MI_set_{old}'; mi = E.load_asset(q); assert mi, q; MEL.set_material_instance_parent(mi, m); MEL.set_material_instance_texture_parameter_value(mi, 'Colour', PIC[k][0]); MEL.set_material_instance_texture_parameter_value(mi, 'Normal', PIC[k][1]); MEL.set_material_instance_vector_parameter_value(mi, 'Tint', unreal.LinearColor(*TINT[k], 1))
    for a, b in dict(Through=thr, Rough=rough, WX=w / .22, WY=h / .22).items(): MEL.set_material_instance_scalar_parameter_value(mi, a, b)
    MEL.update_material_instance(mi); ok = E.save_asset(q, False); log('washing', old, k, 'saved' if ok else 'NO save')
