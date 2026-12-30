# (in the editor, draws nothing) marked.py : may the bodies of a crowd move in one, and do their movements belong to them? For every /Game/Look/Work/BODY_1 and the copy of that body in /Game/Folk
import unreal
E = unreal.EditorAssetLibrary; S = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
for p in sorted(E.list_assets('/Game/Look/Work', False)):
    n = p.split('.')[-1]
    if not n.endswith('_1'): continue
    q = E.load_asset(p); b = n[:-2]
    for d in (f'/Game/Folk/{b}/Body', f'/Game/People/{b}/{b}'):
        if not E.does_asset_exist(d): log(b, d.split('/')[2], 'none'); continue
        m = E.load_asset(d); on = S.get_lod_build_settings(m, 0).get_editor_property('optimize_for_instancing'); k = m.get_editor_property('skeleton'); log(b, d.split('/')[2], 'one of many' if on else 'NOT marked', 'same bones' if k == q.get_editor_property('skeleton') else 'OTHER BONES', f'{q.get_play_length():.1f} s', [str(x.get_editor_property('material_slot_name')) for x in m.get_editor_property('materials')])
