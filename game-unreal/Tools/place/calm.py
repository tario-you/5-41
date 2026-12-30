# calm.py [mats] [lay] : a field that reads at a glance (12-28, 4:05 PM). mats: the surface of bags, boards and all that lies about, with only its large forms past a few metres. lay: in Set, far less lying about, nothing on the way across, the dead trees back from it, and everything set down on the new ground (field.py, delta.f32)
import unreal, sys, os, json, array, random
WHAT = sys.argv[1:] or ['mats', 'lay']; W = '/tmp/541/541u/place/'; LK = '/Game/Look/Set/'; ROOT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/')
if 'mats' in WHAT:
    sys.argv = ['place.py', 'none']; src = open(ROOT + 'place.py').read(); exec(src.split("if 'mats' in do:")[0]); a_ = src.index("    m = make(LK + 'M_SetThing'"); b_ = src.index("    # NAME: surface, tint"); import textwrap; exec(textwrap.dedent(src[a_:b_])); n_ = 0
    for k in ('bag', 'board', 'beam', 'corr', 'tree', 'earth', 'stone', 'grass', 'timber', 'tentwood', 'trenchbox'):
        q = LK + 'MI_' + k
        if not E.does_asset_exist(q): log('no such surface', k); continue
        mi = E.load_asset(q); MEL.set_material_instance_scalar_parameter_value(mi, 'Calm', 1.0); MEL.update_material_instance(mi); E.save_asset(q, False); n_ += 1; log(k, 'calm', MEL.get_material_instance_scalar_parameter_value(mi, 'Calm'))
    log('surfaces calmed', n_)
if 'lay' in WHAT:
    log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); R = random.Random(541); levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels.load_level('/Game/Maps/Set'); D = array.array('f'); D.frombytes(open(W + 'calm/delta.f32', 'rb').read()); NX = 1201
    way = [tuple(map(float, l.split())) for l in open(W + 'calm/way.txt')]   # x every 10 cm from z -98 on
    def off(x, z): i = int((z + 98) * 10); return abs(x - way[i][1]) if 0 <= i < len(way) else 99
    def moved(x, z): j, i = round((z + 97.6) * 10), round((x + 60) * 10); return D[j * NX + i] if 0 <= i < NX and 0 <= j < 1950 else 0.0
    def stays(k, x, z, s):
        if -97.9 < z < -96.8 and k.startswith('bag') and abs(x + 3.4) < 1.6: return False   # the gap in their wall, where the way ends
        if -96.5 < z < -1.0:
            d = off(x, z)
            if k.startswith('trunk'): return d > 7.5 and R.random() < .45
            if k.startswith(('wire', 'picket')) and k != 'wirescrap': return True
            if d < (2.4 if k.startswith(('plank', 'beam', 'duck', 'bag')) else 1.7): return False
            if k.startswith('lump'): return s > .2 and R.random() < .5 or R.random() < .03
            if k.startswith('stone'): return R.random() < .06
            here = any((x - a) ** 2 + (z - b) ** 2 < 2.6 ** 2 for a, b in HEAPS)   # what is left lies together, in a few places, not everywhere
            if k.startswith('tuft'): return R.random() < (.6 if here else .10)
            return R.random() < (.85 if here else .07)
        if 3.4 < z < 62 and k.startswith(('lump', 'stone')): return R.random() < .15
        return True
    for a in list(actors.get_all_level_actors()):   # the smoke far off: a dark scratch across the sky
        if a.actor_has_tag('farsmoke'): log('out goes', a.get_actor_label()); actors.destroy_actor(a)
    HEAPS = [(R.uniform(3.6, 17) * (1 if n % 2 else -1) - 2, -6 - n * 5.6 + R.uniform(-1.5, 1.5)) for n in range(16)]; tot = [0, 0]
    for a in actors.get_all_level_actors():
        if not a.get_actor_label().startswith('lying_'): continue
        k = a.get_actor_label()[6:]
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            keep = []; n = c.get_instance_count()
            for i in range(n):
                t = c.get_instance_transform(i, True); t = t[1] if isinstance(t, tuple) else t; p = t.translation; x, z = p.x / 100, p.y / 100
                if not stays(k, x, z, t.scale3d.x): continue
                if z < -.05 or z > 2.65: t.translation = unreal.Vector(p.x, p.y, p.z + moved(x, z) * 100)
                keep.append(t)
            c.clear_instances(); keep and c.add_instances(keep, False, True); tot[0] += n; tot[1] += c.get_instance_count()
            if c.get_instance_count() != len(keep): log('FAILED', k, len(keep), c.get_instance_count())
            if n != len(keep): log(k, n, '->', len(keep))
    levels.save_current_level(); log('lying about', tot[0], '->', tot[1], 'field calm')
