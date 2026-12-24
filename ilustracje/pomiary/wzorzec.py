"""Wzorce kosci z naszego modelu: rownomiernie rozlozone punkty powierzchni z normalnymi (prawa strona albo srodek)."""
import json, numpy as np, os
from scipy.spatial import cKDTree
K = os.getcwd()   # katalog roboczy z danymi
D = np.load(K + "/meski.npz"); S = json.load(open(K + "/meski.json"))
def siatka(nazwy):
    V, T, n = [], [], 0
    for x in nazwy: v, t = D["v|" + x], D["t|" + x]; V.append(v); T.append(t + n); n += len(v)
    return np.concatenate(V).astype(float), np.concatenate(T)
def punkty(v, t, N, ziarno=0):
    g = np.random.default_rng(ziarno); c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); p = np.linalg.norm(c, axis=1); n = c / np.maximum(p[:, None], 1e-12)
    M = max(20000, 12 * N); i = g.choice(len(t), M, p=p / p.sum()); a, b = g.random((2, M)); z = a + b > 1; a[z] = 1 - a[z]; b[z] = 1 - b[z]
    q = v[t[i, 0]] + a[:, None] * (v[t[i, 1]] - v[t[i, 0]]) + b[:, None] * (v[t[i, 2]] - v[t[i, 0]]); nq = n[i]
    w = [0]; d = np.linalg.norm(q - q[0], axis=1)   # najdalszy punkt
    for _ in range(N - 1): j = int(d.argmax()); w.append(j); d = np.minimum(d, np.linalg.norm(q - q[j], axis=1))
    return q[w], nq[w]
CZASZKA = "potyliczna czolowa ciemieniowa skroniowa klinowa sitowa nosowa lzowa malzowina lemiesz jarzmowa podniebienna szczeka zuchwa zeby_gorne zeby_dolne".split()
def obie(ns): return [m for n in ns for m in ([n, n[:-2] + ".l"] if n.endswith(".r") else [n])]
def nazwy(b):
    """Nazwa z TotalSegmentatora (bez strony) -> obiekty naszego modelu."""
    if b == "skull": return obie([n for i in CZASZKA for n in S["kosci"][i]])
    if b == "sternum": return [n for i in ("mostek_rekojesc", "mostek_trzon") for n in S["kosci"][i]]
    if b.startswith("rib_"): return S["kosci"]["zebro_" + b[4:]]
    if b.startswith("vertebrae_"): x = b[10:].lower(); return S["kosci"]["krag_" + x.replace("t", "th")]
    return S["kosci"][{"hip": "miedniczna", "sacrum": "krzyzowa", "femur": "udowa", "scapula": "lopatka", "clavicula": "obojczyk", "humerus": "ramienna"}[b]]
ILE = {"hip": 2200, "sacrum": 1600, "femur": 1500, "scapula": 2000, "clavicula": 600, "humerus": 1000, "skull": 4000, "sternum": 700}
STRONNE = ("hip", "femur", "scapula", "clavicula", "humerus")
KREGI = [f"C{i}" for i in range(1, 8)] + [f"T{i}" for i in range(1, 13)] + [f"L{i}" for i in range(1, 6)]
KOSCI = ["hip", "sacrum", "femur", "scapula", "clavicula", "humerus", "skull", "sternum"] + ["vertebrae_" + k for k in KREGI] + [f"rib_{i}" for i in range(1, 13)]
def maski(b):
    """Nazwy masek (prawa, lewa) albo jedna."""
    if b in STRONNE: return [b + "_right", b + "_left"]
    if b.startswith("rib_"): return [f"rib_right_{b[4:]}", f"rib_left_{b[4:]}"]
    return [b]
if __name__ == "__main__":
    w = {}
    for b in KOSCI:
        v, t = siatka(nazwy(b)); p, n = punkty(v, t, ILE.get(b, 1100 if b.startswith("vert") else 700))
        if (np.einsum("ij,ij->i", p - v.mean(0), n)).mean() < 0: print("odwrocone normalne", b); n = -n
        w["p|" + b], w["n|" + b] = p, n
        print(b, len(v), p.shape, np.ptp(p, axis=0).round())
    np.savez(K + "/wzorce.npz", **w)
