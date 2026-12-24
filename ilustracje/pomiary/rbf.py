"""Gladkie pole przemieszczen: jadro |r| z czescia afiniczna. Symetryczne, gdy punkty sa symetryczne."""
import numpy as np
from scipy.linalg import lu_factor, lu_solve
from scipy.spatial.distance import cdist
class Pole:
    def __init__(s, p, d, wygl=0., w=None):
        """p, d w mm; wygl = dopuszczalne odchylenie (mm, mniejsze = dokladniej); w = wagi punktow."""
        n = len(p); s.sr = p.mean(0); s.sk = 100.; x = (p - s.sr) / s.sk; A = np.zeros((n + 4, n + 4)); A[:n, :n] = -cdist(x, x); A[np.arange(n), np.arange(n)] += wygl * (1 / w if w is not None else 1)
        X = np.hstack([x, np.ones((n, 1))]); A[:n, n:] = X; A[n:, :n] = X.T; s.c = lu_solve(lu_factor(A), np.vstack([d, np.zeros((4, 3))])); s.p = x
    def __call__(s, q, kawalek=4000):
        w = np.empty_like(q, dtype=float); n = len(s.p); c = s.c[:n].astype(np.float32); p = s.p.astype(np.float32); p2 = (p * p).sum(1)
        for i in range(0, len(q), kawalek):
            x = (q[i:i + kawalek] - s.sr) / s.sk; xf = x.astype(np.float32); r = np.sqrt(np.maximum((xf * xf).sum(1)[:, None] + p2[None] - 2 * xf @ p.T, 0)); w[i:i + kawalek] = -(r @ c) + np.hstack([x, np.ones((len(x), 1))]) @ s.c[n:]
        return w
