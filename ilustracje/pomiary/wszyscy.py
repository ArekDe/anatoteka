from dopasuj import *; from multiprocessing import get_context
MIES = [m + s for m in ("gluteus_maximus", "gluteus_medius", "gluteus_minimus", "iliopsoas", "autochthon") for s in ("_right", "_left")]
def zrob(i):
    p = f"wyn/{i}.npz"
    if os.path.exists(p): return 0
    _, w = osoba(i)
    try:   # objetosci miesni, ktore sa na obrazie w calosci
        B = Badanie(i); pusta = min(x[1] for x in B.w.values())
        for m in MIES:
            if B.w[m][1] < 1.15 * pusta: continue
            M, A = B.maska(m); r = [np.flatnonzero(M.any(axis=tuple(j for j in range(3) if j != k))) for k in range(3)]
            if len(r[0]) and all(x[0] > 0 and x[-1] < n - 1 for x, n in zip(r, M.shape)): w["o|" + m] = np.array(M.sum() * abs(np.linalg.det(A[:3, :3])), np.float32)
    except Exception: traceback.print_exc()
    np.savez(p + ".tmp.npz", **w); os.rename(p + ".tmp.npz", p); return sum(k.startswith("e|") for k in w)
if __name__ == "__main__":
    M = meta(); ids = sorted(i for i in spis() if M[i]["gender"] in ("m", "f") and float(M[i]["age"] or 0) >= 18)
    [gladzenie(b) for b in KOSCI]; t = time.time(); n = 0; print(len(ids), "osob", flush=True)
    with get_context("fork").Pool(11, maxtasksperchild=40) as P:
        for k, x in enumerate(P.imap_unordered(zrob, ids, chunksize=2)):
            n += x
            if k % 100 == 99: print(k + 1, n, "kosci", round(time.time() - t), "s", flush=True)
    print("KONIEC", n, round(time.time() - t), "s")
