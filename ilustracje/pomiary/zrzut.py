"""Zapisuje siatki kosci, miesni i nerwow modelu meskiego (metry -> mm) do pliku npz, zeby pracowac poza Blenderem."""
import bpy, sys, os, json
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from konfiguracja import KOSCI, MIESNIE, NERWY, TLO
import dorobione
dorobione.struktury()
OUT = sys.argv[sys.argv.index("--") + 1]
d = {}; spis = {"kosci": {}, "miesnie": {}, "nerwy": {}, "tlo": {}}
def siatka(n):
    o = bpy.data.objects.get(n)
    if o is None or o.type != "MESH": return None
    v, t = dorobione.geometria(n); return (v * 1000).astype(np.float32), t.astype(np.int32)
for grupa, zr in (("kosci", KOSCI), ("miesnie", {k: v["ob"] for k, v in MIESNIE.items()}), ("tlo", {k: v[0] for k, v in TLO.items()})):
    for i, ns in zr.items():
        spis[grupa][i] = ns
        for n in ns:
            for m in ((n, n[:-2] + ".l") if n.endswith(".r") and grupa == "kosci" else (n,)):
                s = siatka(m)
                if s: d["v|" + m], d["t|" + m] = s
for i, ns in NERWY.items():
    spis["nerwy"][i] = ns
    for n in ns:
        o = bpy.data.objects.get(n)
        if o is None: continue
        if o.type == "CURVE":
            M = np.array(o.matrix_world); p = [[*q.co][:3] for s in o.data.splines for q in (s.bezier_points if s.type == "BEZIER" else s.points)]
            d["k|" + n] = ((np.array(p) @ M[:3, :3].T + M[:3, 3]) * 1000).astype(np.float32)
        else:
            s = siatka(n); d["v|" + n], d["t|" + n] = s
json.dump(spis, open(OUT + ".json", "w")); np.savez(OUT + ".npz", **d); print("ZRZUT", len(d), sum(a.nbytes for a in d.values()) / 1e6, "MB")
