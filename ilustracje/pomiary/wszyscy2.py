"""Drugi przebieg: czaszka, udo i ramie, ktore na skanach zwykle widac w czesci."""
from czesciowe import *; import multiprocessing as mp, time
import sys; KTORE = tuple(sys.argv[1:]) or ("femur", "skull", "humerus")
M = meta(); ids = [os.path.basename(p)[:-4] for p in sorted(glob.glob(K + "/wyn/*.npz")) if ".tmp" not in p and not os.path.exists(f"{K}/wyn2/{os.path.basename(p)}")]
def rob(i):
    i, w = osoba2(i, KTORE); np.savez(f"{K}/wyn2/{i}.tmp.npz", **w); os.replace(f"{K}/wyn2/{i}.tmp.npz", f"{K}/wyn2/{i}.npz"); return i, len(w) // 3
if __name__ == "__main__":
    t = time.time(); n = 0
    for b in KTORE: gladzenie(b)   # wspolne macierze licza sie raz, przed podzialem na procesy
    with mp.get_context("fork").Pool(11) as p:
        for j, (i, k) in enumerate(p.imap_unordered(rob, ids)):
            n += k
            if j % 100 == 99: print(j + 1, n, "kosci", round(time.time() - t), "s", flush=True)
    print("KONIEC", len(ids), n, round(time.time() - t), "s", flush=True)
