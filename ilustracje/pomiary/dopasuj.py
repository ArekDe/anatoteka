"""Dopasowuje wzorce kosci do kosci kazdej osoby: podobienstwo -> przeksztalcenie afiniczne -> gladkie odksztalcenie (jadra Gaussa)."""
import os, sys, time, glob, traceback
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from ts import *
from wzorzec import K, KOSCI, STRONNE, maski
W = dict(np.load(K + "/wzorce.npz")); _g = {}
POZIOMY = ((.30, 1.0), (.16, .6), (.09, .5))   # szerokosc jadra wzgledem przekatnej kosci, tlumienie
def gladzenie(b):
    if b not in _g:
        p = W["p|" + b]; dl = np.linalg.norm(np.ptp(p, axis=0)); d2 = ((p[:, None] - p[None]) ** 2).sum(2); w = []
        for l, lam in POZIOMY:
            G = np.exp(-d2 / (2 * (l * dl) ** 2)); w.append(np.linalg.solve(G + lam * np.eye(len(p)) * G.sum(1).mean() / 40, G).T.astype(np.float32))
        _g[b] = w
    return _g[b]
def podob(p, q, skala=True):
    """Najlepszy obrot, skala i przesuniecie p -> q."""
    a, b = p.mean(0), q.mean(0); U, s, Vt = np.linalg.svd((p - a).T @ (q - b)); d = np.sign(np.linalg.det(Vt.T @ U.T)); D = np.array([1, 1, d])
    R = (Vt.T * D) @ U.T; k = (s * D).sum() / ((p - a) ** 2).sum() if skala else 1.; return k, R, b - k * R @ a
def dopasuj(b, v, n, obroty=(np.eye(3),), max_cel=6000):
    """v, n = powierzchnia osoby. Zwraca (punkty wzorca na tej kosci, sredni i 90-centylowy blad, blad odwrotny)."""
    p0, n0 = W["p|" + b], W["n|" + b]; dl = np.linalg.norm(np.ptp(p0, axis=0)); wn = .06 * dl
    g = np.random.default_rng(1); j = g.choice(len(v), min(max_cel, len(v)), replace=False); vt, nt = v[j], n[j]
    T = cKDTree(np.hstack([v, n * wn])); T3 = cKDTree(v)
    naj = None
    for R0 in obroty:
        k = np.sqrt(((vt - vt.mean(0)) ** 2).sum(1).mean() / ((p0 - p0.mean(0)) ** 2).sum(1).mean()); R = R0; t = vt.mean(0) - k * R @ p0.mean(0)
        for it in range(18 if len(obroty) == 1 else 12):
            q = k * p0 @ R.T + t; m = n0 @ R.T; d, i = T.query(np.hstack([q, m * wn])); ok = d < max(np.quantile(d, .8), 2)
            k, R, t = podob(p0[ok], v[i[ok]])
        e = np.minimum(T3.query(k * p0 @ R.T + t)[0], 15).mean()
        if naj is None or e < naj[0]: naj = e, k, R, t
    _, k, R, t = naj; A = k * R
    for it in range(12):
        q = p0 @ A.T + t; m = n0 @ np.linalg.inv(A); m /= np.linalg.norm(m, axis=1, keepdims=True); d, i = T.query(np.hstack([q, m * wn])); ok = d < max(np.quantile(d, .85), 2)
        X = np.hstack([p0[ok], np.ones((ok.sum(), 1))]); s = np.linalg.lstsq(X, v[i[ok]], rcond=None)[0]; A, t = s[:3].T, s[3]
    q = p0 @ A.T + t; m = n0 @ np.linalg.inv(A); m /= np.linalg.norm(m, axis=1, keepdims=True)
    for (l, _), G in zip(POZIOMY, gladzenie(b)):
        for it in range(12):
            d, i = T.query(np.hstack([q, m * wn])); r = v[i] - q; zle = np.linalg.norm(r, axis=1) > max(3 * np.median(d), 6); r[zle] = 0
            _, i2 = cKDTree(np.hstack([q, m * wn])).query(np.hstack([vt, nt * wn])); s = np.zeros_like(q); c = np.zeros(len(q)); np.add.at(s, i2, vt - q[i2]); np.add.at(c, i2, 1)
            ma = (c > 0) & ~zle; r[ma] = .5 * r[ma] + .5 * s[ma] / c[ma, None]; q = q + G @ r
    e = T3.query(q)[0]; e2 = cKDTree(q).query(vt)[0]
    return q, e.mean(), np.quantile(e, .9), np.quantile(e2, .9)
def _ob():
    w = [np.eye(3)]
    for o in "xyz":
        for a in (-60, 60): w.append(Ro.from_euler(o, a, degrees=True).as_matrix())
    for a in (-1, 1): w.append(Ro.from_euler("xy", (0, a * 120), degrees=True).as_matrix()); w.append(Ro.from_euler("y", a * 170, degrees=True).as_matrix())
    return w
OBR = {b: _ob() for b in ("scapula", "clavicula", "humerus")}
LUSTRO = np.array([-1., 1, 1])
def osoba(i, kosci=KOSCI, tylko_pelne=True):
    """Wszystkie pelne kosci jednej osoby. Lewe sa odbite na prawa strone."""
    w = {}
    try:
        B = Badanie(i); pusta = min(x[1] for x in B.w.values())
        for b in kosci:
            for s, m in enumerate(maski(b)):
                if B.w[m][1] < 1.15 * pusta: continue
                r = B.kosc(m)
                if r is None or tylko_pelne and not r[3]: continue
                v, n = r[0], r[1]
                if s: v, n = v * LUSTRO, n * LUSTRO
                q, e, e9, e2 = dopasuj(b, v, n, OBR.get(b, (np.eye(3),))); w[f"{b}|{s}"] = q.astype(np.float32); w[f"e|{b}|{s}"] = np.array([e, e9, e2, r[4]], np.float32)
    except Exception: traceback.print_exc()
    return i, w
