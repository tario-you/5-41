# pane_in.py : the glass over the exchange (pane.py) and what is left of it (shards.py), in one go. Needs graphics: a new surface
import os, sys; here_ = os.path.dirname(os.path.abspath(__file__)); exec(open(here_ + '/pane.py').read()); sys.argv = ['props.py', 'shard0', 'shard1', 'shard2', 'shard3', 'shard4']; exec(open(here_ + '/props.py').read())
for k in range(5):
    s = E.load_asset(f'/Game/Props/shard{k}/shard{k}'); print('541| shard', k, [str(q.material_slot_name) for q in s.static_materials])
print('541| the glass is in')
