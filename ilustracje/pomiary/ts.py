"""Maski TotalSegmentator -> powierzchnie kosci w ukladzie naszego modelu (x w lewo pacjenta, y do tylu, z w gore; mm)."""
import pickle, collections, csv, gzip, zlib, os, struct
import numpy as np, nibabel as nib
from scipy.ndimage import gaussian_filter, label
from skimage.measure import marching_cubes
K = os.getcwd()   # katalog roboczy z danymi
_s = None
def spis():
    global _s
    if _s is None:
        _s = collections.defaultdict(dict)
        for f, off, c, u, ty in pickle.load(open(K + "/spis.pkl", "rb")):
            if f.endswith(".nii.gz") and not f.endswith("/ct.nii.gz"): p = f.split("/"); _s[p[0]][p[-1][:-7]] = (off, c, u, ty)
    return _s
def meta(): return {r["image_id"]: r for r in csv.DictReader(open(K + "/meta.csv", encoding="utf-8-sig"), delimiter=";")}
class Badanie:
    def __init__(s, i):
        b = open(f"{K}/maski/{i}.bin", "rb").read(); s.a = int.from_bytes(b[:8], "little"); s.b = b[8:]; s.w = spis()[i]; s.i = i
    def maska(s, n):
        off, c, u, ty = s.w[n]; o = off - s.a; nl, el = struct.unpack("<HH", s.b[o + 26:o + 30]); d = s.b[o + 30 + nl + el:o + 30 + nl + el + c]
        if ty == 8: d = zlib.decompress(d, -15)
        im = nib.Nifti1Image.from_bytes(gzip.decompress(d)); return np.asarray(im.dataobj) > 0, im.affine
    def kosc(s, n, sigma=.7, najw=True):
        """(wierzcholki, normalne, trojkaty, pelna?) albo None. pelna = nie dotyka brzegu obrazu."""
        m, A = s.maska(n)
        if n == "sacrum": m = m | s.maska("vertebrae_S1")[0]   # w danych I kreg krzyzowy jest osobno
        def pudlo(m):
            r = [np.flatnonzero(m.any(axis=tuple(j for j in range(3) if j != i))) for i in range(3)]
            return (None, None) if not len(r[0]) else (np.array([x[0] for x in r]), np.array([x[-1] for x in r]))
        lo, hi = pudlo(m)
        if lo is None: return None
        ks = np.array(m.shape); m = m[tuple(slice(a, b + 1) for a, b in zip(lo, hi))]; prz = lo
        if m.sum() < 60: return None
        if najw:   # najwiekszy spojny kawalek: maski miewaja drobne smieci
            l, k = label(m)
            if k > 1: q = np.bincount(l.ravel()); q[0] = 0; m = l == q.argmax()
        lo, hi = pudlo(m); m = m[tuple(slice(a, b + 1) for a, b in zip(lo, hi))]; lo, hi = lo + prz, hi + prz
        pelna = bool((lo > 0).all() and (hi < ks - 1).all())
        c = np.pad(m, 4).astype(np.float32)
        v, t, _, _ = marching_cubes(gaussian_filter(c, sigma), .5); v = v + lo - 4
        v = v @ A[:3, :3].T + A[:3, 3]; v = v * [-1, -1, 1]
        nr = np.zeros_like(v); w = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        for i in range(3): np.add.at(nr, t[:, i], w)
        nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
        # normalne na zewnatrz: objetosc ze znakiem musi byc dodatnia
        if (np.einsum("ij,ij->i", v[t[:, 0]] - v.mean(0), w)).sum() < 0: nr = -nr; t = t[:, ::-1]
        return v, nr, t, pelna, float(m.sum() * abs(np.linalg.det(A[:3, :3])))
