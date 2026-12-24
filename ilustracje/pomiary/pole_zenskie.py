"""Buduje pole przemieszczen model meski -> zenski i zapisuje je do ilustracje/zenski.npz."""
import sys; from zloz import *; from rbf import Pole; import json
CEL = sys.argv[1]; g = np.random.default_rng(0); P2 = []; D2 = []; GR = []; ZR = []
def dodaj(p, d, gr, obie=True, ile=None):
    if ile and len(p) > ile: i = g.permutation(len(p))[:ile]; p, d = p[i], d[i]
    P2.append(p); D2.append(d); GR.append(np.full(len(p), gr))
    if obie: P2.append(p * L); D2.append(d * L); GR.append(np.full(len(p), gr))
def pow_(k, ile):
    v, t = siatka(S["kosci"][k]); return punkty(v, t, ile)[0]
# grubosc miesni wzgledem kosci (dobrana do objetosci zmierzonych w danych i mas z pracy Janssena)
for b, ile, gr in (("hip", 560, .905), ("sacrum", 240, .905), ("sternum", 110, .93), ("clavicula", 90, .92), ("scapula", 260, .92)): dodaj(*PD[b], gr, True, ile if b not in ("sacrum", "sternum") else ile // 2)
for kr in KREGI: dodaj(*PD["vertebrae_" + kr], .89, True, 30)
for i in range(1, 13): dodaj(*PD[f"rib_{i}"], .93, True, 42)
for k_, f, ile, gr in (("udowa", udo, 260, .95), ("rzepka", udo, 25, .96), ("piszczelowa", gol, 170, .95), ("strzalkowa", gol, 90, .95), ("ramienna", hum, 190, .925), ("promieniowa", prz, 100, .93), ("lokciowa", prz, 100, .93)): p = pow_(k_, ile); dodaj(p, f(p) - p, gr)
for k_ in S["kosci"]:
    if k_.startswith(("srodrecze", "paliczek_reki")) or k_ in ("lodeczkowata", "ksiezycowata", "trojgraniasta", "grochowata", "czworoboczna_wieksza", "czworoboczna_mniejsza", "glowkowata", "haczykowata"): p = pow_(k_, 12); dodaj(p, reka(p) - p, .98)
    if k_.startswith(("srodstopie", "paliczek_stopy", "klinowata")) or k_ in ("skokowa", "pietowa", "lodkowata", "szescienna"): p = pow_(k_, 14 if k_ not in ("skokowa", "pietowa") else 50); dodaj(p, stopa(p) - p, .98)
# czaszka: srednie K - M z powierzchni zewnetrznej, ustawiona na kregu szczytowym
if len(sys.argv) > 2:
    Q = np.load(K + "/srednie2.npz"); c = W0["p|skull"].astype(float); m, k, C = Q["m|skull"], Q["k|skull"], np.minimum(Q["cm|skull"], Q["ck|skull"]); ok = C >= max(6, .08 * C.max())
    s_ = roz(c[ok]) / roz(m[ok]); _, Ro, t = podob(k[ok], m[ok]); k = k @ Ro.T + t; d = (k - m) * s_; sk, Ro, t = podob(c[ok], c[ok] + d[ok], True); print("czaszka punkty", ok.sum(), "z", len(ok), "skala ogolna", round(sk, 3))
    sk = min(max(sk, .94), .965); d2 = (c - c[ok].mean(0)) * (sk - 1); d = d - d[ok].mean(0); wg = np.clip(C / (.3 * C.max()), 0, 1)[:, None]; d = symetr(c, wg * d + (1 - wg) * d2, 10)
    c1 = pt("vertebrae_C1"); gora_ = c1[(W0["n|vertebrae_C1"][:, 2] > .6) & (abs(c1[:, 0]) > 10) & (abs(c1[:, 0]) < 28)].mean(0); i = np.argsort(np.linalg.norm(c - gora_, axis=1))[:30]; dc = przy("vertebrae_C1", gora_); d = d - d[i].mean(0) + dc; o_ = c[i].mean(0) + d[i].mean(0); o_[0] = 0; d = (c + d - o_) * [1.032, 1.02, 1.022] + o_ - c; dodaj(c, d, .97, True, 420); PD["skull"] = c, d
# gnykowa i krtan: wymiary K/M z pracy o krtani (Folia Morphologica)
p = pow_("gnykowa", 90); o = p.mean(0); dg = (przy("vertebrae_C3", pt("vertebrae_C3").mean(0), None, 400) + przy("skull", [0, -40, o[2] + 20], None, 40)) / 2 if "skull" in PD else przy("vertebrae_C3", pt("vertebrae_C3").mean(0), None, 400); dg[0] = 0
dodaj(p, (p - o) * [-.12, -.12, -.13] + dg, .92); kr = np.concatenate([pow_(k_, n) for k_, n in (("chrz_tarczowata", 170), ("chrz_pierscieniowata", 90), ("chrz_nalewkowate", 30), ("naglosnia", 40))]); go = np.array([0, o[1], kr[:, 2].max()]); wsp = lambda p: np.stack([-.13 * p[:, 0], -.19 * (p[:, 1] - (go[1] + 20)), -.20 * (p[:, 2] - go[2])], 1)
dodaj(kr, wsp(kr) + dg + [0, 0, -.13 * (go[2] - o[2])], .9)
P2, D2, GR = np.concatenate(P2), np.concatenate(D2), np.concatenate(GR); print("punktow", len(P2))
F = Pole(P2, D2, .01); e = np.linalg.norm(F(P2) - D2, axis=1); print("blad w punktach sr/90/max", e.mean().round(2), np.quantile(e, .9).round(2), e.max().round(1))
# stopy na tej samej podlodze co w modelu meskim
st_, _ = siatka(S["kosci"]["pietowa"] + S["kosci"]["srodstopie_1"] + S["kosci"]["srodstopie_5"]); dz = st_[:, 2].min() - (st_ + F(st_))[:, 2].min(); print("przesuniecie na podloge", round(dz, 1))
np.savez_compressed(CEL, p=F.p.astype(np.float32), c=F.c.astype(np.float32), sr=F.sr, sk=F.sk, dz=dz, kp=P2.astype(np.float32), kd=(F(P2) + [0, 0, dz]).astype(np.float32), kg=GR.astype(np.float32))
pole = lambda v: v + F(v) + [0, 0, dz]
w = {k_: pole(siatka(n)[0]) for k_, n in S["kosci"].items()}; o_ = {k_: siatka(n)[0] for k_, n in S["kosci"].items()}; r = lambda a: round(a, 3)
wz_ = lambda q: max(q[k_][:, 2].max() for k_ in ("ciemieniowa", "czolowa")) - min(q["pietowa"][:, 2].min(), q["srodstopie_1"][:, 2].min())
print("wzrost szkieletu", round(wz_(o_)), "->", round(wz_(w)), "K/M", r(wz_(w) / wz_(o_)), "(ANSUR 0.927)"); sz = lambda q, k_: abs(q[k_][:, 0].min())
print("barki", r(sz(w, "lopatka") / sz(o_, "lopatka")), "(0.879)  grzebienie biodrowe", r(sz(w, "miedniczna") / sz(o_, "miedniczna")), "(0.992)  kretarz wys", r(w["udowa"][:, 2].max() / o_["udowa"][:, 2].max()), "(0.938)  lopatka gora", r(w["lopatka"][:, 2].max() / o_["lopatka"][:, 2].max()), "(0.927)")
if "skull" in PD: print("glowa szer", r(np.ptp(w["ciemieniowa"][:, 0]) / np.ptp(o_["ciemieniowa"][:, 0])), "(0.957) dl", r((w["potyliczna"][:, 1].max() - w["czolowa"][:, 1].min()) / (o_["potyliczna"][:, 1].max() - o_["czolowa"][:, 1].min())), "(0.951)")
