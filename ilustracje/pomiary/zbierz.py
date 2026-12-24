"""Zbiera dopasowane kosci: osoba, plec, strona, punkty (mm), bledy, objetosc; odrzuca ulamki i zle dopasowania."""
import glob, os, numpy as np
from ts import meta, K
M = meta()
def wszystko(kosci):
    w = {b: dict(id=[], f=[], s=[], p=[], e=[], wiek=[]) for b in kosci}; obj = []
    for p in sorted(glob.glob(K + "/wyn/*.npz")):
        i = os.path.basename(p)[:-4]
        if i.endswith(".tmp"): continue
        d = np.load(p); f = M[i]["gender"] == "f"; a = float(M[i]["age"])
        for k in d.files:
            t = k.split("|")
            if t[0] == "o": obj.append((i, f, a, t[1], float(d[k])))
            elif len(t) == 2 and t[0] in w: x = w[t[0]]; x["id"].append(i); x["f"].append(f); x["s"].append(int(t[1])); x["p"].append(d[k]); x["e"].append(d["e|" + k]); x["wiek"].append(a)
    for b, x in w.items():
        for k in x: x[k] = np.array(x[k])
        if not len(x["id"]): continue
        v = x["e"][:, 3]; med = np.median(v[v > .35 * np.quantile(v, .9)]); eq = np.median(x["e"][:, 0])
        ok = (v > .5 * med) & (v < 1.8 * med) & (x["e"][:, 0] < 1.7 * eq) & (x["e"][:, 2] < 2.2 * np.median(x["e"][:, 2]))
        for k in x: x[k] = x[k][ok]
    return w, obj
def podob(p, q, skala=False):
    a, b = p.mean(0), q.mean(0); U, s, Vt = np.linalg.svd((p - a).T @ (q - b)); d = np.sign(np.linalg.det(Vt.T @ U.T)); D = np.array([1, 1, d])
    R = (Vt.T * D) @ U.T; k = (s * D).sum() / ((p - a) ** 2).sum() if skala else 1.; return k, R, b - k * R @ a
def procrustes(P, cel, it=4):
    """Ustawia sztywno (bez skalowania) wszystkie ksztalty na wspolnej sredniej; pierwsza srednia = cel."""
    m = cel.copy(); Q = np.empty_like(P, dtype=float)
    for _ in range(it):
        for i, p in enumerate(P): _, R, t = podob(p.astype(float), m); Q[i] = p @ R.T + t
        n = np.median(Q, 0) if len(Q) < 12 else np.mean(Q, 0); _, R, t = podob(n, cel); m = n @ R.T + t
    return Q
