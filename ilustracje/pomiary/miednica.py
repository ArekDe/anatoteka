"""Blok miednicy: obie kosci miedniczne i krzyzowa razem, w ukladzie kazdej osoby. Srednia K i M."""
from zbierz import *
W0 = np.load(K + "/wzorce.npz"); L = np.array([-1., 1, 1])
def blok_miednicy(w):
    d = {}
    for b in ("hip", "sacrum"):
        x = w[b]
        for i, f, s, p in zip(x["id"], x["f"], x["s"], x["p"]): d.setdefault(i, {"f": f})[f"{b}{s}"] = p.astype(float)
    ids = [i for i, q in d.items() if all(k in q for k in ("hip0", "hip1", "sacrum0"))]
    P = np.array([np.concatenate([d[i]["hip0"], d[i]["hip1"] * L, d[i]["sacrum0"]]) for i in ids]); f = np.array([d[i]["f"] for i in ids])
    return ids, P, f
if __name__ == "__main__":
    w, _ = wszystko(("hip", "sacrum")); ids, P, f = blok_miednicy(w); cel = np.concatenate([W0["p|hip"], W0["p|hip"] * L, W0["p|sacrum"]])
    print("miednice", len(ids), "K", f.sum(), "M", (~f).sum()); Q = procrustes(P, cel); m, k = Q[~f].mean(0), Q[f].mean(0)
    nh = len(W0["p|hip"]); hR = lambda q: q[:nh]
    def miary(q):
        h, hl, s = q[:nh], q[nh:2 * nh], q[2 * nh:]; w = W0["p|hip"]
        # punkty orientacyjne wybrane na wzorcu
        asis = np.argmin(w[:, 1] - .35 * w[:, 2]); return dict(szer_grzebieni=h[:, 0].min() - hl[:, 0].max(), wys=np.ptp(h[:, 2]), gl=np.ptp(h[:, 1]))
    print("model", miary(cel)); print("sr M ", miary(m)); print("sr K ", miary(k)); np.savez(K + "/blok_miednicy.npz", m=m, k=k, cel=cel, nm=(~f).sum(), nk=f.sum(), sd=np.sqrt(((Q - np.where(f[:, None, None], k, m)) ** 2).sum(2).mean(0)))
