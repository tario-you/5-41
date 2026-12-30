# flooronly.py : only the works' floor again (worksfloor.py), nothing else of the works touched
import unreal, sys, os
H_ = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/worksin.py'); S_ = open(H_).read(); sys.argv = ['worksin.py', 'none']; exec(S_[:S_.index("\nif 'mats' in do")]); L_ = next(l for l in S_.split('\n') if 'worksfloor.py' in l); exec(L_.strip()); log('floor laid again', MEL.get_num_material_expressions(m))
