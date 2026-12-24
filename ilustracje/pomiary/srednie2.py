"""Srednie K i M kosci widocznych w czesci (czaszka, udo, ramie): kazdy punkt liczy sie tylko u osob, u ktorych jest na obrazie."""
from zbierz import *; import sys, collections, time
import dopasuj as _d
W0 = np.load(K + "/wzorce.npz"); W2 = np.load(K + "/wzorce2.npz"); wz = lambda b: (W2 if b == "skull" else W0)["p|" + b].astype(float)
def zbior(b):
    w = []
    for p in sorted(glob.glob(K + "/wyn2/*.npz")):
        i = os.path.basename(p)[:-4]
        if i.endswith(".tmp"): continue
        d = np.load(p)
        for s in (0, 1):
            k = f"{b}|{s}"
            if k in d.files: w.append((i, M[i]["gender"] == "f", s, d[k].astype(float), d["w|" + k], d["e|" + k]))
    return w
def srednia(b, minimum=.22):
    c = wz(b); w = zbior(b); e = np.array([x[5] for x in w]); med = np.median(e[:, 0]); w = [x for x in w if x[5][0] < 1.6 * med and x[5][2] > minimum]; R = {}
    print(b, "kosci", len(w), "mediana bledu", med.round(2), "mm")
    for f in (False, True):
        g = [x for x in w if x[1] == f]; ile = collections.Counter(x[0] for x in g); m = c.copy()
        for it in range(8):
            S = np.zeros_like(m); C = np.zeros(len(m)); sk = []
            for i, _, s, p, o, _ in g:
                if o.sum() < 100: continue
                k, Ro, t = podob(p[o], m[o]); q = p[o] @ Ro.T + t; wg = 1 / ile[i]; S[o] += q * wg; C[o] += wg
            ok = C >= max(6, .08 * C.max()); n = m.copy(); n[ok] = S[ok] / C[ok, None]; _, Ro, t = podob(n[ok], c[ok]); m = n @ Ro.T + t
        R[f] = m, C; print("  ", "K" if f else "M", "osob", len(ile), "punkty widoczne u >= 8%:", ok.sum(), "z", len(ok), "mediana osob w punkcie", np.median(C).round())
    return R
if __name__ == "__main__":
    t = time.time(); w = {}
    for b in sys.argv[1:] or ("skull", "femur", "humerus"):
        R = srednia(b); w["m|" + b], w["cm|" + b] = R[False]; w["k|" + b], w["ck|" + b] = R[True]
    np.savez(K + "/srednie2.npz", **w); print(round(time.time() - t), "s")
