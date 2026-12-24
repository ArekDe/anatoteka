"""Sklada szkielet zenski: przemieszczenia punktow wzorcow wszystkich kosci (prawa strona i srodek, mm)."""
from wzorzec import *; from punkty import wszystkie, kula
from zbierz import podob
np.set_printoptions(precision=1, suppress=True, linewidth=160)
L = np.array([-1., 1, 1]); W0 = dict(np.load(K + "/wzorce2.npz")); R = np.load(K + "/srednie.npz"); B = np.load(K + "/blok_miednicy.npz"); J = wszystkie(); J2 = {}
roz = lambda p: np.sqrt(((p - p.mean(0)) ** 2).sum() / len(p)); pt = lambda b: W0["p|" + b].astype(float); PD = {}   # nazwa -> (punkty, przemieszczenia)
def symetr(p, d, ile=6):
    dl, i = cKDTree(p).query(p * L, k=ile); w = 1 / (dl + 1); return (d + (d[i] * w[..., None]).sum(1) / w.sum(1, keepdims=True) * L) / 2
def ksztalt(b, rozmiar=None):
    c, m, k = pt(b), R["m|" + b], R["k|" + b]; s = roz(c) / roz(m)
    if rozmiar: k = k.mean(0) + (k - k.mean(0)) * rozmiar * roz(m) / roz(k)
    d = (k - m) * s; return d - d.mean(0)
def przy(b, cel, r=None, ile=25):
    """Srednie przemieszczenie punktow kosci b najblizszych punktowi cel."""
    p, d = PD[b]; q = np.linalg.norm(p - cel, axis=1); i = np.argsort(q)[:ile] if r is None else np.flatnonzero(q < r); return d[i].mean(0)
def podobne(b, cel, r):
    """Podobienstwo (obrot, skala, przesuniecie) opisujace ruch okolicy punktu cel na kosci b."""
    p, d = PD[b]; i = np.linalg.norm(p - cel, axis=1) < r; return podob(p[i], p[i] + d[i], True)
def obrot(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; X = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + X + X @ X / (1 + c)
def dluga(p, A, B, A2, B2, szer):
    """Kosc dluga od A do B przechodzi na A2-B2; szer(t) = skala w poprzek, t = 0..1 wzdluz osi."""
    a = (B - A) / np.linalg.norm(B - A); a2 = (B2 - A2) / np.linalg.norm(B2 - A2); t = (p - A) @ a; w = p - A - t[:, None] * a; sl = np.linalg.norm(B2 - A2) / np.linalg.norm(B - A)
    q = t / np.linalg.norm(B - A); u = np.clip(q, 0, 1); s = np.interp(u, *szer) if isinstance(szer, tuple) else np.full(len(p), szer)
    # poza srodkami stawow (glowy, klykcie) skala wzdluz osi jest taka jak w poprzek
    tt = np.where(t < 0, t * s, np.where(q > 1, np.linalg.norm(B2 - A2) + (t - np.linalg.norm(B - A)) * s, t * sl)); return A2 + tt[:, None] * a2 + (w * s[:, None]) @ obrot(a, a2).T
# ---- miednica
cel, m, k = B["cel"], B["m"], B["k"]; nh = len(pt("hip")); d = (k - m) * roz(cel) / roz(m)
PD["hip"] = pt("hip"), (d[:nh] + d[nh:2 * nh] * L) / 2; PD["sacrum"] = pt("sacrum"), symetr(pt("sacrum"), d[2 * nh:])
# ---- kregoslup: odstepy srodkow kregow K/M, ustawienie kregow bez zmian
s, n = pt("sacrum"), W0["n|sacrum"]; l5 = pt("vertebrae_L5").mean(0); bl = (np.linalg.norm(s - s[np.argmin(np.linalg.norm(s - l5, axis=1))], axis=1) < 22) & (n[:, 2] > .5)
st = s[bl].mean(0); no = st + PD["sacrum"][1][bl].mean(0)
for kr in KREGI[::-1]:
    b = "vertebrae_" + kr; c = pt(b).mean(0); o = R["o|" + b]; no = no + (c - st) * o[1] / o[0]; st = c; PD[b] = pt(b), symetr(pt(b), ksztalt(b)) + (no - c) * [0, 1, 1]
# ---- klatka: zebra i mostek w ukladzie kregow piersiowych
cel, m, k, po = R["klatka_cel"], R["klatka_m"], R["klatka_k"], R["klatka_pocz"]; d = (k - m) * roz(cel) / roz(m); T = [f"vertebrae_T{i}" for i in range(1, 13)]
stos = np.concatenate([PD[b][0] + PD[b][1] for b in T]); _, Ro, t = podob(cel[:len(stos)] + d[:len(stos)], stos); d = (cel + d) @ Ro.T + t - cel
print("klatka: roznica polozenia kregow blok - stos (y, z)", [(d[po[j]:po[j + 1]] - PD[b][1]).mean(0)[1:].round(1).tolist() for j, b in enumerate(T)])
for i in range(1, 13):
    a, b = 12 + 2 * (i - 1), 13 + 2 * (i - 1); PD[f"rib_{i}"] = pt(f"rib_{i}"), (d[po[a]:po[a + 1]] + d[po[b]:po[b + 1]] * L) / 2
PD["sternum"] = pt("sternum"), symetr(pt("sternum"), d[po[36]:po[37]])
# ---- obrecz barkowa
c = pt("clavicula"); przys = c[c[:, 0] > c[:, 0].max() - 8].mean(0); d = ksztalt("clavicula", .885); d = d - d[c[:, 0] > c[:, 0].max() - 8].mean(0) + przy("sternum", przys); PD["clavicula"] = c, d
bocz = c[c[:, 0] < c[:, 0].min() + 8].mean(0); d = ksztalt("scapula", .887); p = pt("scapula"); i = np.argsort(np.linalg.norm(p - bocz, axis=1))[:25]; PD["scapula"] = p, d - d[i].mean(0) + przy("clavicula", bocz)
# ---- konczyna gorna (dlugosci i szerokosci K/M: prace podane w README)
sk, Ro, t = podobne("scapula", J["bark"] + [22, 0, 0], 24); J2["bark"] = sk * Ro @ J["bark"] + t; print("panewka lopatki skala", round(sk, 3))
os_ = J["lokiec"] - J["bark"]; J2["lokiec"] = J2["bark"] + os_ * .911; kat = np.radians(3); pr = J["nadgarstek"] - J["lokiec"]; Rk = np.array([[np.cos(kat), 0, np.sin(kat)], [0, 1, 0], [-np.sin(kat), 0, np.cos(kat)]]); J2["nadgarstek"] = J2["lokiec"] + Rk @ pr * .886
hum = lambda p: dluga(p, J["bark"], J["lokiec"], J2["bark"], J2["lokiec"], ((0, .12, .3, .7, .95, 1), (.875, .875, .866, .866, .871, .871)))
prz = lambda p: dluga(p, J["lokiec"], J["nadgarstek"], J2["lokiec"], J2["nadgarstek"], ((0, .1, .3, .8, 1), (.871, .871, .86, .86, .88)))
def reka(p):
    q = p - J["nadgarstek"]; o = np.array([0, 0, -1.]); return J2["nadgarstek"] + (q * [.885, .885, .932]) @ Rk.T
# ---- konczyna dolna
sk, Ro, t = podobne("hip", J["biodro"], 34); J2["biodro"] = sk * Ro @ J["biodro"] + t; print("panewka biodra skala", round(sk, 3))
v = J["kolano"] - J["biodro"]; dl = np.linalg.norm(v) * .917; x = J["kolano"][0] * .93 - J2["biodro"][0]; y = v[1] * .917; J2["kolano"] = J2["biodro"] + [x, y, -np.sqrt(dl ** 2 - x ** 2 - y ** 2)]
v = J["kostka"] - J["kolano"]; dl = np.linalg.norm(v) * .913; x = J["kostka"][0] * .93 - J2["kolano"][0]; y = v[1] * .913; J2["kostka"] = J2["kolano"] + [x, y, -np.sqrt(dl ** 2 - x ** 2 - y ** 2)]
udo = lambda p: dluga(p, J["biodro"], J["kolano"], J2["biodro"], J2["kolano"], ((0, .1, .3, .7, .95, 1), (.883, .885, .895, .895, .885, .885)))
gol = lambda p: dluga(p, J["kolano"], J["kostka"], J2["kolano"], J2["kostka"], ((0, .1, .3, .8, 1), (.885, .885, .88, .88, .897)))
stopa = lambda p: J2["kostka"] + (p - J["kostka"]) * [.912, .912, .895]
for k_ in J2: print(k_, J[k_], "->", J2[k_])
def biod(p): return np.degrees(np.arctan2(abs(p["biodro"][0] - p["kolano"][0]), p["biodro"][2] - p["kolano"][2]))
print("pochylenie osi uda M", biod(J).round(1), "K", biod(J2).round(1))
