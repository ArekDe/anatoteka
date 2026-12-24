"""Wzorzec czaszki ograniczony do powierzchni widocznej z zewnatrz (bez zatok i wnetrza)."""
from wzorzec import *
def gesto(v, t, odstep):
    """Losowe punkty powierzchni, srednio [odstep] mm od siebie: tak gesto, ze sciana z wokseli nie ma dziur."""
    g = np.random.default_rng(1); c = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1) / 2; M = int(c.sum() / odstep ** 2)
    i = g.choice(len(t), M, p=c / c.sum()); a, b = g.random((2, M)); z = a + b > 1; a[z] = 1 - a[z]; b[z] = 1 - b[z]
    return v[t[i, 0]] + a[:, None] * (v[t[i, 1]] - v[t[i, 0]]) + b[:, None] * (v[t[i, 2]] - v[t[i, 0]])
v, t = siatka(nazwy("skull")); q = gesto(v, t, .5)
kr = 2.0; lo = v.min(0) - 8; ks = np.ceil((v.max(0) + 8 - lo) / kr).astype(int); Z = np.zeros(ks, bool); Z[tuple(((q - lo) / kr).astype(int).T)] = True
p, nr = punkty(v, t, 9000)
g = np.random.default_rng(0); D_ = g.normal(size=(60, 3)); D_ /= np.linalg.norm(D_, axis=1, keepdims=True); wolne = np.zeros(len(p)); 
for d in D_:
    s = np.sign(nr @ d); ma = s != 0; kier = d[None] * 1.0; ok = (nr @ d) > .15; r = np.full(len(p), False)
    x = p + nr * 3.5; zyje = ok.copy(); uciekl = np.zeros(len(p), bool)
    for k in range(3, 170):
        j = ((x + kier * k * kr - lo) / kr).astype(int); poza = ((j < 0) | (j >= ks)).any(1); uciekl |= zyje & poza; zyje &= ~poza; jj = np.clip(j, 0, ks - 1); zyje &= ~Z[tuple(jj.T)]
        if not zyje.any(): break
    wolne += uciekl
print("ucieka promieni: kwantyle", np.quantile(wolne, [.1, .3, .5, .7, .9]))
zew = wolne >= 9; print("zewnetrznych", zew.sum(), "z", len(p))
P, N_ = p[zew], nr[zew]; w = [0]; d = np.linalg.norm(P - P[0], axis=1)
for _ in range(2999): j = int(d.argmax()); w.append(j); d = np.minimum(d, np.linalg.norm(P - P[j], axis=1))
W = dict(np.load(K + "/wzorce.npz")); W["p|skull"], W["n|skull"] = P[w], N_[w]; np.savez(K + "/wzorce2.npz", **W); print("odstep punktow", round(float(d.max()), 1), "mm")
