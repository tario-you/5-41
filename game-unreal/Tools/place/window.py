# window.py : the ward's far wall had a hole where the side walls have windows (2.4 m wide, 2.6 to 6 m up, shift.js of the first game). A frame, twelve panes, a sill, and a board where a pane is gone. Run again as often as you like
import unreal
E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels.load_level('/Game/Maps/Ward')
for a in actors.get_all_level_actors(): a.actor_has_tag('farwindow') and actors.destroy_actor(a)
cube = E.load_asset('/Engine/BasicShapes/Cube'); wood = next((m for m in (E.load_asset(q) for q in ('/Game/Look/Ward/Old/MI_ward_24', '/Game/Moments/Ward/scene/Materials/ward_24') if E.does_asset_exist(q)) if m)); sky = E.load_asset('/Game/Moments/Ward/scene/Materials/ward_2'); assert cube and wood and sky; n = 0
def box(x, y, z, w, d, h, m, roll=0, shadow=True):
    global n; a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z), unreal.Rotator(pitch=roll, roll=0, yaw=0)); a.set_actor_label(f'farwindow{n}'); a.tags = [unreal.Name('541'), unreal.Name('farwindow')]; c = a.static_mesh_component; c.set_static_mesh(cube); c.set_material(0, m); a.set_actor_scale3d(unreal.Vector(w / 100, d / 100, h / 100)); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_editor_property('cast_shadow', shadow); n += 1
Y = -1800
box(0, Y - 7, 430, 240, 1.5, 340, sky, shadow=False)
for s in (-1, 1): box(s * 115.5, Y, 430, 9, 16, 340, wood); box(s * 38, Y, 430, 5, 7, 340, wood)
for z, h, d in ((264.5, 9, 16), (595.5, 9, 16), (345, 4.5, 6), (430, 7, 8), (515, 4.5, 6)): box(0, Y, z, 240, d, h, wood)
box(0, Y + 24, 257, 268, 26, 5, wood); box(75, Y + 5, 303, 84, 2.4, 30, wood, 2.2); box(77, Y + 5.5, 334, 80, 2.2, 24, wood, -3.1)
levels.save_current_level(); log('window of', n, 'pieces in', wood.get_name())
