import unreal
L=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); A=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L.load_level('/Game/Maps/Works'); o=[]
for a in A.get_all_level_actors():
    n=a.get_actor_label(); t=','.join(str(x) for x in a.tags); c=a.get_component_by_class(unreal.StaticMeshComponent)
    if c and c.static_mesh:
        q,e=a.get_actor_bounds(False); m=','.join(x.get_name() if x else '-' for x in c.get_materials()); o.append(f"{n}|{c.static_mesh.get_name()}|{m}|x {(q.x-e.x)/100:.2f}..{(q.x+e.x)/100:.2f}|z {(q.y-e.y)/100:.2f}..{(q.y+e.y)/100:.2f}|y {(q.z-e.z)/100:.2f}..{(q.z+e.z)/100:.2f}|{t}")
    else:
        p=a.get_actor_location(); k=a.get_component_by_class(unreal.LightComponent); o.append(f"{n}|{a.get_class().get_name()}|{k.intensity if k else ''}|{p.x/100:.2f},{p.y/100:.2f},{p.z/100:.2f}|{t}")
open('/tmp/541/s/903036210996/scratchpad/book/works-list.txt','w').write('\n'.join(o))
