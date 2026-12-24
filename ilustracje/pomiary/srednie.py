"""Srednie ksztalty kosci K i M: kazda kosc osobno, blok klatki (z brakami) i odstepy kregow. Wynik: srednie.npz"""
from zbierz import *; from wzorzec import KOSCI, KREGI; import time, collections
W0 = np.load(K + "/wzorce.npz"); L = np.array([-1., 1, 1]); t0 = time.time()
CALE = [b for b in KOSCI if b not in ("skull", "femur", "humerus")]
w, obj = wszystko(CALE); R = {}
roz = lambda p: np.sqrt(((p - p.mean(0)) ** 2).sum() / len(p))
for b in CALE:
    x = w[b]; P = x["p"].astype(float); f = x["f"]; cel = W0["p|" + b]
    if len(P) < 12: print("malo", b, len(P)); continue
    # jedna osoba liczy sie raz: srednia z obu stron
    Q = procrustes(P, cel); os_ = collections.defaultdict(list)
    for i, q in zip(x["id"], Q): os_[i].append(q)
    F = dict(zip(x["id"], f)); q = np.array([np.mean(v, 0) for v in os_.values()]); ff = np.array([F[i] for i in os_])
    m, k = q[~ff].mean(0), q[ff].mean(0); R["m|" + b], R["k|" + b] = m, k; R["n|" + b] = np.array([(~ff).sum(), ff.sum()]); print(f"{b:14s} M {(~ff).sum():4d} K {ff.sum():4d}  wielkosc K/M {roz(k) / roz(m):.3f}  model/M {roz(cel) / roz(m):.3f}")
# odstepy srodkow sasiednich kregow (i L5 - gorna blaszka S1)
kr = [f"vertebrae_{k}" for k in KREGI]; sr = {}
for b in kr:
    x = w[b]; sr[b] = {i: p.astype(float).mean(0) for i, p in zip(x["id"], x["p"])}
s = W0["p|sacrum"]; n = W0["n|sacrum"]; l5 = W0["p|vertebrae_L5"].mean(0); bl = np.flatnonzero((np.linalg.norm(s - s[np.argmin(np.linalg.norm(s - l5, axis=1))], axis=1) < 22) & (n[:, 2] > .5)); print("punktow blaszki S1", len(bl), s[bl].mean(0).round(1))
x = w["sacrum"]; sr["S1"] = {i: p[bl].astype(float).mean(0) for i, p in zip(x["id"], x["p"])}; plec = {i: M[i]["gender"] == "f" for b in sr for i in sr[b]}
for a, b in zip(kr, kr[1:] + ["S1"]):
    ws = [i for i in sr[a] if i in sr[b]]; d = np.array([np.linalg.norm(sr[a][i] - sr[b][i]) for i in ws]); f = np.array([plec[i] for i in ws])
    med = np.median(d); ok = (d > .6 * med) & (d < 1.5 * med); R["o|" + a] = np.array([d[ok & ~f].mean(), d[ok & f].mean(), (ok & ~f).sum(), (ok & f).sum()])
print("odstepy K/M", {a[10:]: round(R["o|" + a][1] / R["o|" + a][0], 3) for a in kr})
# klatka: kregi Th, zebra, mostek; braki dozwolone
CZ = [(f"vertebrae_T{i}", 0) for i in range(1, 13)] + [(f"rib_{i}", s) for i in range(1, 13) for s in (0, 1)] + [("sternum", 0)]
cel = [W0["p|" + b] * (L if s else 1) for b, s in CZ]; dl = [len(c) for c in cel]; pocz = np.cumsum([0] + dl); cel = np.concatenate(cel); osoby = {}
for j, (b, s) in enumerate(CZ):
    x = w[b]
    for i, f, ss, p in zip(x["id"], x["f"], x["s"], x["p"]):
        if ss == s: osoby.setdefault(i, (f, {}))[1][j] = p.astype(float) * (L if s else 1)
osoby = {i: o for i, o in osoby.items() if sum(j < 12 for j in o[1]) >= 9 and len(o[1]) >= 26}; print("klatki", len(osoby), "K", sum(o[0] for o in osoby.values()), "pelne", sum(len(o[1]) == len(CZ) for o in osoby.values()))
sred = {}
for f in (False, True):
    m = cel.copy()
    for it in range(6):
        S = np.zeros_like(m); C = np.zeros(len(m)); S2 = np.zeros(len(m)); reszty = []
        for i, (ff, o) in osoby.items():
            if ff != f: continue
            idx = np.concatenate([np.arange(pocz[j], pocz[j + 1]) for j in o]); p = np.concatenate([o[j] for j in o]); _, Ro, t = podob(p, m[idx]); q = p @ Ro.T + t; e = np.linalg.norm(q - m[idx], axis=1)
            S[idx] += q; np.add.at(C, idx, 1); np.add.at(S2, idx, e ** 2); reszty.append(np.sqrt((e ** 2).mean()))
        n = S / C[:, None]; _, Ro, t = podob(n, cel); m = n @ Ro.T + t
    sred[f] = m; print("klatka", "K" if f else "M", "odchylenie", np.mean(reszty).round(1), "mm, najmniej osob w punkcie", int(C.min()))
R["klatka_m"], R["klatka_k"], R["klatka_cel"], R["klatka_pocz"] = sred[False], sred[True], cel, pocz
np.savez(K + "/srednie.npz", **R); print(round(time.time() - t0), "s")
