#!/usr/bin/env python3
"""PNG z render_zanatomy.py -> WebP w assets, miniatury i ilustracje.json.

python3 przygotuj.py KATALOG_PNG [k]      (wymaga ImageMagick; k: rysunki modelu zenskiego, ilustracje_k.json)
Katalog moze miec tylko czesc miesni, narysowana w trybie "oba": pozostale zostaja w aplikacji bez zmian.
"""
import glob, json, os, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
from konfiguracja import MIESNIE

PNG = pathlib.Path(sys.argv[1]); K = "_k" if sys.argv[2:] == ["k"] else ""; ASSETS = pathlib.Path(__file__).resolve().parent.parent / "app/src/main/assets"
WIDAC = 150   # tyle pikseli koloru musi byc widac, zeby ujecie przyczepu bylo czytelne
raport = {}
for f in sorted(glob.glob(str(PNG / "raport_*.json")), key=os.path.getmtime):  # nowsze rendery wygrywaja
    for mid, r in json.load(open(f)).items():
        nowe = {u["tryb"] for u in r["ujecia"]}
        raport[mid] = dict(ujecia=[u for u in raport.get(mid, dict(ujecia=[]))["ujecia"] if u["tryb"] not in nowe] + r["ujecia"], brak=r["brak"])
(ASSETS / "rys").mkdir(parents=True, exist_ok=True); (ASSETS / "mini").mkdir(exist_ok=True)

SPIS = ASSETS / f"ilustracje{K}.json"; stare = json.loads(SPIS.read_text(encoding="utf-8")) if SPIS.exists() else {}
wynik, zadania = {}, []
for mid, k in MIESNIE.items():
    if mid not in raport:
        if mid in stare: wynik[mid] = stare[mid]
        continue
    r = raport[mid]; assert not r["brak"], (mid, r["brak"])
    kolej = {u: i for i, u in enumerate(k["ujecia"])}
    lista = sorted((dict(u, P=False, K=False) for u in r["ujecia"] if u["tryb"] == "miesien"), key=lambda u: kolej[u["ujecie"]])
    # jedno ujecie calosci, ale tylko jesli oba przyczepy sa na nim naprawde czytelne
    oba = [u for u in r["ujecia"] if u["tryb"] == "przyczepy" and min(u["czerwone"], u["niebieskie"]) >= 10 * WIDAC]
    if oba: lista.append(dict(max(oba, key=lambda u: min(u["czerwone"], u["niebieskie"])), P=True, K=True))
    for z, kolor in (("P", "czerwone"), ("K", "niebieskie")):
        zbl = [u for u in r["ujecia"] if u["tryb"] == "zblizenie" + z and u[kolor] >= WIDAC]
        if zbl: lista.append(dict(zbl[-1], tryb="przyczepy", P=z == "P", K=z == "K"))
        elif k[z]: print("UWAGA niewidoczny przyczep", z, mid)
    wynik[mid] = [dict(plik=f"rys/{u['plik'][:-4]}{K}.webp", tryb=u["tryb"], ujecie=u["ujecie"], P=bool(u["P"]), K=bool(u["K"])) for u in lista]
    for u in lista: zadania.append(["magick", PNG / u["plik"], "-quality", "80", "-define", "webp:method=5", ASSETS / "rys" / (u["plik"][:-4] + K + ".webp")])
    # miniatura: srodek pierwszego ujecia, na ktorym miesien wypelnia kadr
    if not K: zadania.append(["magick", PNG / lista[0]["plik"], "-gravity", "center", "-crop", "1000x1000+0+0", "+repage", "-resize", "240x240", "-quality", "82", ASSETS / "mini" / f"{mid}.webp"])
with ThreadPoolExecutor(8) as ex: list(ex.map(lambda z: subprocess.run(z, check=True), zadania))
SPIS.write_text(json.dumps(wynik, indent=1), encoding="utf-8")
uzyte = {pathlib.Path(u["plik"]).name for s in ("", "_k") for l in json.loads((ASSETS / f"ilustracje{s}.json").read_text(encoding="utf-8")).values() for u in l}
print("zbedne pliki:", sorted({p.name for p in (ASSETS / "rys").iterdir()} - uzyte))
print("rysunkow", len(uzyte), "MiB", round(sum(p.stat().st_size for d in ("rys", "mini") for p in (ASSETS / d).iterdir()) / 2**20, 1),
      "| oba przyczepy:", sum(any(u["P"] for u in l) and any(u["K"] for u in l) for l in wynik.values()),
      "| bez zadnego:", [m for m, l in wynik.items() if not any(u["P"] or u["K"] for u in l)])
