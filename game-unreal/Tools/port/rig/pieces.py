# pieces.py : the others on the board, turned like the pawn (after Jaques' set of 1849)
import numpy as np
def ball(r, z0, a0, a1, n=10): return [(r*np.cos(a), z0 + r*np.sin(a)) for a in np.radians(np.linspace(a0, a1, n))]
def foot(r): return [(0, 0), (r*.96, 0), (r, .14), (r, .5), (r*.93, .68), (r*.82, .84), (r*.84, 1.02), (r*.75, 1.25)]
ROOK = foot(1.62)+[(1.05, 1.7), (.86, 2.3), (.78, 3.0), (.82, 3.25), (1.1, 3.35), (1.12, 3.5), (.98, 3.62), (1.08, 3.8), (1.2, 4.1), (1.2, 4.95), (.86, 4.95), (.86, 4.6), (0, 4.6)]
BISHOP = foot(1.6)+[(.98, 1.8), (.74, 2.6), (.6, 3.6), (.56, 4.1), (.98, 4.22), (1.0, 4.34), (.66, 4.46), (.84, 4.58), (.84, 4.68), (.56, 4.8), (.72, 5.1), (.86, 5.5), (.84, 5.9), (.62, 6.35), (.3, 6.7), (.2, 6.78)]+ball(.21, 6.95, -50, 90, 7)
QUEEN = foot(1.85)+[(1.2, 1.9), (.86, 2.9), (.68, 4.2), (.64, 5.1), (1.12, 5.24), (1.14, 5.38), (.76, 5.52), (.94, 5.66), (.94, 5.78), (.62, 5.92), (.72, 6.5), (.98, 7.2), (1.08, 7.5), (.95, 7.5), (.7, 7.62)]+ball(.3, 7.9, -50, 90, 7)
KING = foot(1.9)+[(1.24, 1.95), (.9, 3.0), (.72, 4.4), (.68, 5.4), (1.18, 5.55), (1.2, 5.7), (.8, 5.86), (1.0, 6.0), (1.0, 6.12), (.66, 6.28), (.78, 6.9), (1.05, 7.7), (1.1, 7.95), (.8, 8.2), (.34, 8.36), (.2, 8.44), (0, 8.46)]
from body import PAWN
# a real position, white (his) to move and f3-f4 his move: files run from h at his right to a at his left, white squares at the right hand
SQ = lambda q: (17.5-5*'abcdefgh'.index(q[0]), 38.5+5*(int(q[1])-1))
K_ = dict(K=('king', KING), Q=('queen', QUEEN), R=('rook', ROOK), B=('bishop', BISHOP), P=('pawn', PAWN)); SET = lambda w: [(*K_[x[0]], SQ(x[1:])) for x in w.split()]
WHITE = SET('Kc1 Qb3 Rd1 Bd3 Pa2 Pb2 Pc3'); BLACK = SET('Kg8 Qc7 Rf8 Be7 Pa7 Pb6 Pd5 Pf7 Pg7 Ph6')
OTHERS = WHITE+BLACK
