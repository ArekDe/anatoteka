#!/usr/bin/env python3
"""Miniatury do listy w atlasie, rysowane shaderem aplikacji: kosci, stawy, nerwy, naczynia, narzady i cale cialo (WebP 240x240 z przezroczystym tlem).
Miniatury miesni robi przygotuj.py z ich rysunkow.

python3 miniatury_3d.py KATALOG_MODELI KATALOG_WEBP [plik,plik]
Nerw i naczynie sa pogrubione i przeswituja przez kosci, ktore je zaslaniaja. Maly narzad stoi obok bladych sasiadow, a wiezadla na swoich kosciach.
"""
import json, os, sys
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tresc"))
import kosci as opisy_kosci, nerwy as opisy_nerwow
from konfiguracja import NERWY_GALEZIE
from naczynia_narzady import NACZYNIA, NARZADY, ZENSKIE
from podglad_3d import Podglad, wczytaj, wybrane, zakres

BOK = """kosc_skroniowa kosc_ciemieniowa kosc_pietowa kosc_skokowa kosc_lodkowata kosc_szescienna kosc_klinowate kosc_zuchwa kosc_sitowa kosc_klinowa kosc_lemiesz kosc_podniebienna kosc_chrzastki_nosa
         nerw_cz1 nerw_cz2 nerw_cz3 nerw_cz4 nerw_cz5 nerw_cz6 nerw_cz7 nerw_cz8 nerw_cz9 nerw_cz12 nerw_splot_szyjny
         naczynie_szyjna_zewnetrzna naczynie_szyjna_wewnetrzna naczynie_szyjna_wewnetrzna_z naczynie_szyjna_zewnetrzna_z naczynie_kregowa naczynie_mozgu naczynie_zatoki_opony
         narzad_mozg narzad_pien_mozgu narzad_miedzymozgowie narzad_przysadka narzad_jezyk narzad_slinianki narzad_pracie""".split()
TYL = """kosc_potyliczna kosc_lopatka kosc_krzyzowa kosc_guziczna
         nerw_grzbietowy_lopatki nerw_nadlopatkowy nerw_pachowy nerw_promieniowy nerw_miedzykostny_tylny nerw_rdzen nerw_posladkowy_gorny nerw_krotkie_biodra nerw_posladkowy_dolny nerw_splot_krzyzowy nerw_podpotyliczny
         nerw_galezie_tylne nerw_skorny_tylny_uda nerw_kulszowy nerw_piszczelowy nerw_strzalkowy_wspolny nerw_lydkowy nerw_dodatkowy
         naczynie_podkolanowa naczynie_piszczelowa_tylna naczynie_glebokie_goleni narzad_mozdzek""".split()
WIDOK = dict(naczynie_tetnice_stopy=(20, 48), naczynie_powierzchowne_dolnej=(-35, 4), narzad_pecherzyk_zolciowy=(20, -25),
             narzad_oko=(30, 8), narzad_ucho=(350, 8), narzad_gardlo=(140, 8), narzad_jama_nosowa=(35, 8), narzad_komory_mozgu=(60, 12), narzad_opony=(60, 12), narzad_jadra_nerwow=(150, 8), narzad_rdzen_drogi=(20, 50), narzad_przytarczyce=(180, 4), **{f"kosc_{k}": (0, 58) for k in ("krag_c1", "krag_c2", "srodstopie", "paliczki_stopy")})
# Tematy ukryte w czaszce, kregoslupie albo miednicy i bardzo drobne: caly szkielet jest przezroczysty.
PRZEZROCZYSTE = """nerw_rdzen nerw_pien_wspolczulny nerw_sromowy nerw_cz10 nerw_przeponowy nerw_splot_ledzwiowy nerw_splot_krzyzowy nerw_cz1 nerw_cz2 nerw_cz3 nerw_cz4 nerw_cz5 nerw_cz6 nerw_cz7 nerw_cz8 nerw_cz9 nerw_cz11 nerw_cz12
                   naczynie_szyjna_wewnetrzna naczynie_mozgu naczynie_kregowa naczynie_zatoki_opony narzad_jezyk narzad_migdalki narzad_slinianki narzad_wezly narzady""".split()
KATY = dict(przod=(0, 4), tyl=(180, 4), bok=(90, 4), przysrodek=(270, 4), gora=(164, 70), z_gory=(0, 63), dol=(8, -36), z_dolu=(0, -71), podeszwa=(0, -83))   # jak w Camera.kt
JEDNA_STRONA = """oko aparat_lzowy ucho podobojczykowa pachowa ramienna promieniowa lokciowa tetnice_reki udowa gleboka_uda podkolanowa piszczelowa_przednia piszczelowa_tylna tetnice_stopy
                  podobojczykowa_z powierzchowne_gornej glebokie_gornej udowa_z powierzchowne_dolnej glebokie_goleni""".split()
NA_NARZADZIE = dict(naczynie_wiencowe="serce", naczynie_plucne="serce", naczynie_nerkowa="nerki")   # bez kosci
SASIEDZI = dict(
    dwunastnica="zoladek trzustka", trzustka="dwunastnica sledziona", przelyk="zoladek tchawica", pecherzyk_zolciowy="watroba", moczowody="nerki pecherz", nadnercza="nerki", tarczyca="tchawica",
    grasica="serce", sledziona="zoladek", migdalki="jezyk", przysadka="pien_mozgu mozdzek", miedzymozgowie="mozg", tchawica="pluca", jadra="nasieniowody", nasieniowody="pecherz prostata", prostata="pecherz nasieniowody",
    pracie="pecherz prostata", przytarczyce="tarczyca", jadra_nerwow="pien_mozgu", komory_mozgu="mozg", opony="mozg", oplucna="pluca", aparat_lzowy="oko", siec="zoladek jelito_grube", jajniki="macica", pochwa="macica pecherz", macica="jajniki", pecherz="moczowody")
STAWY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app/src/main/assets/tresc/pl.json")
SZERZEJ = dict(kosc_spojenie_lonowe=5, narzad_slinianki=1.7, narzad_jezyk=1.8, narzad_migdalki=2.2)
NAJMNIEJ = dict(nerw=.10, nacz=.15)   # ciasniejszy kadr nie pokazuje, gdzie to jest (metry)
GRUBIEJ = dict(nerw=.0062, nacz=.0045, nerwy=.0009, naczynia=.002, narzad_wezly=.0055, narzad_moczowody=.0025, narzad_nasieniowody=.002)

def spis():
    """plik -> (czesci tematu "typ:id,id", bladzi sasiedzi). Plus przy id dodaje lewa strone."""
    def ids(idy, znak="+"): return ",".join(i + znak for i in idy)
    z = {f"kosc_{k['id']}": ("kosc:" + ids((c["id"] for c in k["czesci"]), ""), "kosc:miedniczna+" if k["id"] == "spojenie_lonowe" else "") for k in opisy_kosci.KOSCI}
    z |= {f"nerw_{n['id']}": ("nerw:" + ids([n["id"]] + NERWY_GALEZIE.get(n["id"], []), ""), "") for n in opisy_nerwow.NERWY}
    z |= {f"naczynie_{i}": (" ".join(f"{t}:{ids(c, '' if i in JEDNA_STRONA else '+')}" for t in ("tetnica", "zyla")), "") for i, c in NACZYNIA.items()}
    z |= {f"narzad_{i}": ("narzad:" + ids(c, "" if i in JEDNA_STRONA else "+"), " ".join("narzad:" + ids(NARZADY[s], "" if s in JEDNA_STRONA else "+") for s in SASIEDZI.get(i, "").split())) for i, c in NARZADY.items()}
    return z | dict(szkielet=("kosc:*", ""), miesnie=("cialo:* tlo:*", ""), stawy=("staw:* tlo:wiezadlo_karkowe+", ""), nerwy=("nerw:*", ""), naczynia=("tetnica:* zyla:*", ""), narzady=("narzad:*", ""))   # bez czesci "osobno"

def staw(h, s):
    """Strona stawu, kaletek, troczkow albo powiezi: (jej czesci, kosci z miesniami pod powiezia, ujecie)."""
    k = "+" if s.get("obie") else ""; cz = ",".join(c["id"] + k for c in s["czesci"]); temat = wybrane(h, f"staw:{cz} powiez:{cz} tlo:{cz}"); przeswit = .2 if s.get("xray") else 1
    kosci = wybrane(h, "kosc:" + (",".join(i + k for i in s["kosci"]) or "*")); cialo = {c["id"] for c in h["czesci"] if c["typ"] == "cialo"}
    pod = [(c, 1) for c, _ in wybrane(h, "cialo:* miesien:*") if c["id"].removesuffix(".l") in s["miesnie"] and (c["typ"] == "cialo" or c["id"] not in cialo) and (k or not c.get("lewa"))] if s["dzial"] == "powiezie" else []
    return temat, [(c, przeswit) for c, _ in kosci] + pod, KATY.get(s["widok"]) or tuple(map(float, s["widok"].split(",")))

def kadr(plik, temat, sasiedzi, widok):
    """Kwadrat wokol tematu; przy malym temacie z kawalkiem sasiedztwa."""
    lo, hi = zakres(temat); r = hi - lo; os_ = 1 if widok[0] % 180 < 45 else 0
    if abs(widok[1]) < 30: r[os_] = 0   # glebia nie zmienia kadru
    r = max(*r, NAJMNIEJ.get(plik[:4], 0)); dlugi_nerw = plik.startswith("nerw_") and r > .5
    if plik in SZERZEJ: r *= SZERZEJ[plik]
    elif sasiedzi: a, b = zakres(sasiedzi); r = max(r * 1.05, min(max(b - a), r * 2.2))
    if dlugi_nerw: r *= .85   # srodkowa czesc, zeby cos bylo widac
    e = np.full(3, r / 2); e[os_] = 0; s = (lo + hi) / 2; return (s - e, s + e), r

def main():
    zrodlo, cel = sys.argv[1:3]; tylko = sys.argv[3].split(",") if len(sys.argv) > 3 else []
    def zapisz(o, plik):
        o = o.reshape(240, 4, 240, 4, 4).mean((1, 3)); alfa = o[..., 3:]; o[..., :3] = np.where(alfa > 0, o[..., :3] / np.maximum(alfa, 1e-4), 0)
        Image.fromarray((o.clip(0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(os.path.join(cel, plik + ".webp"), quality=82)
    for model, zenski in (("wysoka.fz3d", False), ("wysoka_k.fz3d", True)):
        h, V, I = wczytaj(os.path.join(zrodlo, model)); okno = Podglad(V, I, (960, 960)); kosci = wybrane(h, "kosc:*")
        for s in json.load(open(STAWY, encoding="utf8"))["stawy"] if not zenski else []:
            plik = "staw_" + s["id"]
            if tylko and plik not in tylko: continue
            temat, reszta, w = staw(h, s); assert temat, plik; zapisz(np.asarray(okno.rysuj(temat + reszta, w, 1.12, None, kadr(plik, [c for c, _ in temat], [], w)[0]), np.float32) / 255, plik)
        for plik, (temat, sasiedzi) in spis().items():
            if (plik.removeprefix("narzad_") in ZENSKIE) != zenski or tylko and plik not in tylko: continue
            temat, sasiedzi = ([c for c, _ in wybrane(h, x) if plik != "narzady" or not (c.get("osobno") or c.get("przezroczyste"))] for x in (temat, sasiedzi)); assert temat, plik
            w = WIDOK.get(plik) or ((180, 4) if plik in TYL else (90, 4) if plik in BOK else (0, 4)); k, r = kadr(plik, temat, sasiedzi, w)
            grubiej = r * GRUBIEJ.get(plik, GRUBIEJ.get(plik[:4], 0)); temat = [(dict(c, grubiej=grubiej, jasniej=.6 if plik.startswith("kosc_") else 0), .42 if c.get("przezroczyste") else 1) for c in temat]; bladzi = [(c, .22) for c in sasiedzi]
            def rys(x): return np.asarray(okno.rysuj(x, w, 1.3 if r > .9 else 1.12, None, k), np.float32) / 255
            if plik in NA_NARZADZIE: o = rys(temat + [(dict(c, kolor=[.66, .56, .50]), 1) for c, _ in wybrane(h, "narzad:" + ",".join(i + "+" for i in NARZADY[NA_NARZADZIE[plik]]))])
            elif plik in PRZEZROCZYSTE: o = rys(temat + bladzi + [(c, .2) for c, _ in kosci])
            elif plik.startswith(("kosc_", "narzad_")) and plik != "narzad_piersi" or plik == "szkielet": o = rys(temat + bladzi)
            elif plik in ("miesnie", "stawy"): o = rys(temat + kosci)
            else:   # temat zasloniety przez kosc przeswituje przez nia
                a, b, c = (rys(x) for x in (kosci, kosci + temat, temat)); o = .6 * b + .4 * (c + a * (1 - c[..., 3:]))
            zapisz(o, plik)

if __name__ == "__main__": main()
