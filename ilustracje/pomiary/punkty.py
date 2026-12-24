"""Punkty charakterystyczne modelu meskiego (prawa strona, mm): srodki stawow i osie kosci dlugich."""
from wzorzec import *
def kula(p):
    """Najlepsza kula: srodek i promien."""
    A = np.hstack([2 * p, np.ones((len(p), 1))]); s = np.linalg.lstsq(A, (p ** 2).sum(1), rcond=None)[0]; return s[:3], np.sqrt(s[3] + (s[:3] ** 2).sum())
def kosc(k): return siatka(S["kosci"][k])[0]
def glowa(v, start, r, it=12):
    c = start
    for _ in range(it): q = v[np.abs(np.linalg.norm(v - c, axis=1) - r) < r * .14]; c, r = kula(q)
    return c, r
def wszystkie():
    u, t, f, h, rd, ul, m = (kosc(k) for k in ("udowa", "piszczelowa", "strzalkowa", "ramienna", "promieniowa", "lokciowa", "miedniczna")); w = {}
    mg = u[u[:, 0] > u[u[:, 2] > u[:, 2].max() - 60][:, 0].max() - 25]; w["biodro"], w["r_biodro"] = glowa(u, mg[mg[:, 2] > u[:, 2].max() - 60].mean(0), 23.)
    d = u[u[:, 2] < u[:, 2].min() + 45]; a, b = d[d[:, 0].argmin()], d[d[:, 0].argmax()]; w["kolano"] = (a + b) / 2
    g, d = t[t[:, 2] > t[:, 2].max() - 25], t[t[:, 2] < t[:, 2].min() + 25]; w["plateau"] = np.array([(g[:, 0].min() + g[:, 0].max()) / 2, (g[:, 1].min() + g[:, 1].max()) / 2, t[:, 2].max()])
    fd = f[f[:, 2] < f[:, 2].min() + 30]; w["kostka"] = np.array([(fd[:, 0].min() + d[:, 0].max()) / 2, (d[:, 1].min() + d[:, 1].max()) / 2, t[t[:, 2] < t[:, 2].min() + 40][:, 2].min() + 8])
    hg = h[h[:, 2] > h[:, 2].max() - 40]; w["bark"], w["r_bark"] = glowa(h, hg[hg[:, 0].argmax()] + [-18, 4, 0], 23.)
    d = h[h[:, 2] < h[:, 2].min() + 45]; a, b = d[d[:, 0].argmin()], d[d[:, 0].argmax()]; w["lokiec"] = (a + b) / 2; w["nadklykcie"] = np.array([a, b])
    rd_, ud = rd[rd[:, 2] < rd[:, 2].min() + 15], ul[ul[:, 2] < ul[:, 2].min() + 12]; w["nadgarstek"] = np.array([(rd_[:, 0].min() + ud[:, 0].max()) / 2, rd_[:, 1].mean(), rd[:, 2].min() + 4])
    return w
if __name__ == "__main__":
    np.set_printoptions(precision=1, suppress=True)
    for k, v in wszystkie().items(): print(k, v)
    for k in ("udowa", "piszczelowa", "strzalkowa", "ramienna", "promieniowa", "lokciowa", "srodrecze_3", "paliczek_reki_3_dalszy", "pietowa", "paliczek_stopy_1_dalszy", "obojczyk", "lopatka"): v = kosc(k); print(k, v.min(0), v.max(0))
