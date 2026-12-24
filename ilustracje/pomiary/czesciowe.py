"""Kosci widoczne tylko w czesci (czaszka, udo, ramie): dopasowanie liczy sie tylko tam, gdzie siega obraz.
Poczatkowe ustawienie pochodzi od sasiedniej kosci dopasowanej w pierwszym przebiegu."""
from dopasuj import *
import dopasuj as _d
_d.W.update({k: v for k, v in np.load(K + "/wzorce2.npz").items() if "skull" in k})
SASIAD = {"femur": ("hip",), "skull": ("vertebrae_C1", "vertebrae_C2", "vertebrae_C3"), "humerus": ("scapula",)}
def w_obrazie(x, A, ks, m=1.5):
    ijk = (x * [-1, -1, 1] - A[:3, 3]) @ np.linalg.inv(A[:3, :3]).T; return ((ijk > m) & (ijk < np.array(ks) - 1 - m)).all(1)
def czesc(b, v, n, A, ks, start, lustro, obroty=(np.eye(3),), srodek=None):
    p0, n0 = W["p|" + b], W["n|" + b]; dl = np.linalg.norm(np.ptp(p0, axis=0)); wn = .05 * dl; L = LUSTRO if lustro else np.ones(3)
    T = cKDTree(np.hstack([v, n * wn])); T3 = cKDTree(v); g = np.random.default_rng(1); j = g.choice(len(v), min(5000, len(v)), replace=False); vt, nt = v[j], n[j]
    widac = lambda q: w_obrazie(q * L, A, ks)
    naj = None
    for R0 in obroty:
        k, R, t = start
        if srodek is not None: c = k * R @ srodek + t; R = R0 @ R; t = c - k * R @ srodek
        for it in range(30 if len(obroty) == 1 else 14):
            q = k * p0 @ R.T + t; m = n0 @ R.T; o = widac(q)
            if o.sum() < 80: break
            d, i = T.query(np.hstack([q[o], m[o] * wn])); s = np.flatnonzero(o); ok = d < max(np.quantile(d, .8), 2.5)
            k2, R, t = podob(p0[s[ok]], v[i[ok]]); k = np.clip(k2, .75 * start[0], 1.3 * start[0]); t = v[i[ok]].mean(0) - k * R @ p0[s[ok]].mean(0)
        q = k * p0 @ R.T + t; o = widac(q)
        if o.sum() < 80: continue
        e = np.minimum(T3.query(q[o])[0], 15).mean() + np.minimum(cKDTree(q[o]).query(vt)[0], 15).mean()
        if naj is None or e < naj[0]: naj = e, k, R, t
    if naj is None: return None
    _, k, R, t = naj; q = k * p0 @ R.T + t; m = n0 @ R.T
    for (l, _), G in zip(POZIOMY, gladzenie(b)):
        for it in range(9):
            o = widac(q); d, i = T.query(np.hstack([q, m * wn])); r = v[i] - q; zle = (np.linalg.norm(r, axis=1) > max(3 * np.median(d[o]), 6)) | ~o; r[zle] = 0
            s = np.flatnonzero(o); _, i2 = cKDTree(np.hstack([q[o], m[o] * wn])).query(np.hstack([vt, nt * wn])); i2 = s[i2]; ss = np.zeros_like(q); c = np.zeros(len(q))
            rr = vt - q[i2]; bl = (np.linalg.norm(rr, axis=1) < 10) & (np.einsum("ij,ij->i", nt, m[i2]) > .4); np.add.at(ss, i2[bl], rr[bl]); np.add.at(c, i2[bl], 1)
            ma = (c > 0) & ~zle; r[ma] = .5 * r[ma] + .5 * ss[ma] / c[ma, None]
            u = G @ r; wz = G @ o.astype(np.float32); q = q + u / np.clip(wz, .35, 1)[:, None]   # poza obrazem przesuniecie przedluza sie z sasiedztwa
    o = widac(q); e = T3.query(q[o])[0]
    return q, o, e.mean(), np.quantile(e, .9)
def osoba2(i, kosci=("femur", "skull", "humerus")):
    w = {}
    try:
        d = np.load(f"{K}/wyn/{i}.npz"); B = Badanie(i); pusta = min(x[1] for x in B.w.values())
        for b in kosci:
            for s, mn in enumerate(maski(b)):
                if B.w[mn][1] < 1.3 * pusta: continue
                sas = [f"{x}|{s if x in STRONNE else 0}" for x in SASIAD[b]]; sas = [x for x in sas if x in d.files]
                if not sas: continue
                M, A = B.maska(mn); ks = M.shape
                r = B.kosc(mn)
                if r is None or r[4] < 25000: continue
                v, n = (r[0] * LUSTRO, r[1] * LUSTRO) if s else (r[0], r[1])
                start = podob(W["p|" + sas[0].split("|")[0]], d[sas[0]].astype(float)); ob, sr = (np.eye(3),), None
                if b == "humerus": sr = GLOWA; ob = [Ro.from_euler("zyx", x, degrees=True).as_matrix() for x in ((0, 0, 0), (0, 40, 0), (0, 90, 0), (0, 130, 0), (0, 165, 0), (0, 130, 60), (0, 130, -60), (90, 130, 0), (-90, 130, 0), (0, 165, 90), (180, 165, 0))]
                z = czesc(b, v, n, A, ks, start, bool(s), ob, sr)
                if z: q, o, e, e9 = z; w[f"{b}|{s}"] = q.astype(np.float32); w[f"w|{b}|{s}"] = o; w[f"e|{b}|{s}"] = np.array([e, e9, o.mean(), r[4]], np.float32)
    except Exception: traceback.print_exc()
    return i, w
_h = W["p|humerus"]; GLOWA = _h[_h[:, 2] > _h[:, 2].max() - 45].mean(0)
