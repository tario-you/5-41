# scalp.py : the roots and ways of his hair in the rest pose -> hair.npz (film.py reads it)
from body import *; from hair import scalp
ART='./Art/people/soldier_Military_Male_05_'
RF=ref(); own=np.isin(JJ[:,0],[i for i,n in enumerate(NAMES) if 'Head' in n or (n.startswith('Bip01 ') and len(n)>7 and n[7]!=' ' and n[6] in 'RLM')])[T].all(1); eye=(RF.p[IX['Bip01 REye']]+RF.p[IX['Bip01 LEye']])/2; top=V0[T[own]][...,2].max(); S=scalp(V0,T,D['uv'].astype(float),own,eye,top,ART+'colour4.png'); np.savez(B+'hair.npz',S=S); print('strands',S.shape,'eye',eye.round(1),'top',round(float(top),1),'roots z',S[:,0,2].min().round(1),S[:,0,2].max().round(1))
