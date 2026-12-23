"""Eksportuje model 3D dla aplikacji (CC BY-SA 4.0, z modelu Z-Anatomy).

blender -b --factory-startup --disable-autoexec Startup.blend -P eksport3d.py -- KATALOG wysoka|oszczedna

Format .fz3d (little endian): "FZ3D", u32 dlugosc naglowka JSON, naglowek, dopelnienie do 4 B,
wierzcholki po 12 B (u16x3 pozycja w pudelku czesci, u8 cieniowanie, u8 0, i8x3 normalna, i8 0), indeksy u16.
Czesc z "lewa" to odbicie prawej: te same wierzcholki, a pudelko ma ujemna szerokosc. "tkanka" wyroznia chrzastki i zeby.
Typy: kosc, miesien, P i K (przyczepy), nerw, tlo (galka oczna, pasma i rozciegna) oraz "cialo", czyli uproszczony miesien
do widoku calego ciala. Miesnie bez takiej kopii sa na tyle male, ze w obu widokach sluzy ta sama siatka.
"""
import bpy, json, os, struct, sys, time
import numpy as np
from mathutils import Matrix
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from konfiguracja import KOSCI, MIESNIE, NERWY, NERWY_GALEZIE, SRODEK, TLO, ZESTAWY, _bez_strony, tkanka, tlo_miesnia
import dorobione

OUT, JAKOSC = sys.argv[sys.argv.index("--") + 1:]
OSZCZ = JAKOSC == "oszczedna"; t0 = time.time()
# Najwiecej trojkatow na obiekt miesnia, na miesien w widoku calego ciala i na jedno pole przyczepu.
NA_OBIEKT, NA_CIALO, NA_POLE = (3000, 1500, 500) if OSZCZ else (14000, 2600, 2000)
dorobione.przygotuj()
sc = bpy.data.scenes.new("Eksport"); bpy.context.window.scene = sc

def rurka(k):
    """Nerwy sa krzywymi. Cienkie pogrubiamy, bo na ekranie telefonu bylyby niewidoczne."""
    k.resolution_u = 2 if OSZCZ else 5; k.bevel_resolution = 1 if OSZCZ else 2; k.fill_mode = "FULL"; k.use_fill_caps = True
    for s in k.splines:
        for p in (s.bezier_points if s.type == "BEZIER" else s.points): p.radius = max(1.3, p.radius * 1.5) if p.radius < 3 else p.radius + 1.5

def siatka(nazwa, rodzaj, lustro=False, ident="", wsp=None):
    """Trojkaty obiektu w ukladzie swiata: (pozycje, normalne, indeksy)."""
    o = bpy.data.objects.get(nazwa)
    if o is None or o.type == "MESH" and not len(o.data.polygons): return None
    d = o.copy(); d.data = o.data.copy(); M = o.matrix_world.copy(); d.parent = None
    if lustro: M = Matrix.Diagonal((-1, 1, 1, 1)) @ M
    d.matrix_world = M; d.hide_viewport = False
    if d.type == "CURVE": rurka(d.data)
    n = sum(max(p.loop_total - 2, 0) for p in d.data.polygons) if d.type == "MESH" else 0
    if wsp is not None: pass
    # Male siatki zostaja bez zmian: ich uproszczenie widac najbardziej, a oszczedza najmniej.
    elif ident.startswith(("krazek", "zeby")) or ident in ("rdzen", "chrzastki_zebrowe", "pien_wspolczulny"): wsp = min(1, max(0.12 if OSZCZ else 0.4, 300 / max(n, 1)))   # gladkie i bardzo geste
    elif rodzaj == "miesien": wsp = min(1, NA_OBIEKT / max(n, 1), max(0.25, 1500 / max(n, 1)) if OSZCZ else 1)
    elif rodzaj == "tlo": wsp = min(1, (800 if OSZCZ else 3000) / max(n, 1))
    elif rodzaj in ("kosc", "nerw"): wsp = max(0.25, 1500 / n) if OSZCZ and n > 1500 else 1
    elif nazwa.startswith("fizjo_"): wsp = min(1, NA_POLE / max(n, 1), 0.3 if OSZCZ else 1)   # policzone pola nie maja modyfikatorow
    else: wsp = 0.12 if OSZCZ else 0.4   # pola przyczepow sa zageszczone 8x przez modyfikatory
    if wsp < 1 and n > 60:
        m = d.modifiers.new("dec", "DECIMATE"); m.ratio = wsp
    sc.collection.objects.link(d); bpy.context.view_layer.update()
    ev = d.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
    me.transform(d.matrix_world)
    if d.matrix_world.determinant() < 0: me.flip_normals()
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v)
    nr = np.empty(len(me.vertices) * 3, np.float32); me.vertex_normals.foreach_get("vector", nr)
    t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
    ev.to_mesh_clear(); sc.collection.objects.unlink(d); bpy.data.objects.remove(d)
    v = v.reshape(-1, 3); nr = nr.reshape(-1, 3); t = t.reshape(-1, 3)
    uzyte, odwr = np.unique(t, return_inverse=True)   # bez luznych wierzcholkow
    return v[uzyte], nr[uzyte], odwr.reshape(-1, 3)

czesci = []   # (rodzaj, id, pozycje, normalne, trojkaty, czy rysowac drugi raz jako lewa)
def dodaj(rodzaj, ident, nazwy, lustra=(), odbij=False, wsp=None):
    stos, n = [], 0
    def zrzuc():
        if not stos: return
        off = np.cumsum([0] + [len(s[0]) for s in stos[:-1]])
        czesci.append((rodzaj, ident, np.concatenate([s[0] for s in stos]), np.concatenate([s[1] for s in stos]), np.concatenate([s[2] + o for s, o in zip(stos, off)]), odbij))
        stos.clear()
    for nz in nazwy:
        s = siatka(nz, rodzaj, nz in lustra, ident, wsp)
        if s is None: print("EKSPORT brak", nz); continue
        if n + len(s[0]) > 65000: zrzuc(); n = 0
        stos.append(s); n += len(s[0])
    zrzuc()

def odbicie(nazwa):
    """Czy lewa kosc jest dokladnym odbiciem prawej (do 0,5 mm)."""
    p, l = bpy.data.objects[nazwa], bpy.data.objects.get(nazwa[:-2] + ".l")
    if l is None or len(p.data.vertices) != len(l.data.vertices): return False
    def poz(o):
        v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); M = np.array(o.matrix_world)
        return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    return bool(np.abs(poz(p) * [-1, 1, 1] - poz(l)).max() < 5e-4)

for ident, nazwy in KOSCI.items():
    strona = nazwy[0].endswith(".r"); lustrzana = strona and all(map(odbicie, nazwy))
    dodaj("kosc", ident, nazwy, odbij=lustrzana)
    if strona and not lustrzana: print("EKSPORT osobna lewa", ident); dodaj("kosc", ident + ".l", [n[:-2] + ".l" for n in nazwy])
for ident, (nazwy, _, _) in TLO.items(): dodaj("tlo", ident, nazwy, odbij=nazwy[0].endswith(".r"))
def trojkaty(nazwy): return sum(max(p.loop_total - 2, 0) for n in nazwy if n in bpy.data.objects for p in bpy.data.objects[n].data.polygons)
for mid, k in MIESNIE.items():
    boczne = [n for n in k["ob"] if n not in SRODEK]; srodkowe = [n for n in k["ob"] if n in SRODEK]
    ile = trojkaty(k["ob"]); wsp = NA_CIALO / max(ile, 1); osobno = ile > 1.4 * NA_CIALO
    for nazwy, odbij in ((boczne, True), (srodkowe, False)):
        dodaj("miesien", mid, nazwy, odbij=odbij and not osobno)
        if osobno: dodaj("cialo", mid, nazwy, odbij=odbij, wsp=wsp)
    dodaj("P", mid, k["P"], k["lustro"]); dodaj("K", mid, k["K"], k["lustro"])
for nid, nazwy in NERWY.items():
    if nid == "cz10": dodaj("nerw", nid, nazwy); dodaj("nerw", nid + ".l", [n[:-2] + ".l" for n in nazwy]); continue   # nerwy bledne nie sa symetryczne
    srodkowe = [n for n in nazwy if n in _bez_strony] if nid == "rdzen" else []
    dodaj("nerw", nid, srodkowe); dodaj("nerw", nid, [n for n in nazwy if n not in srodkowe], odbij=True)

czyja = {n: i for i, ns in KOSCI.items() for n in ns}
sa = {i + l for r, i, *_, odbij in czesci if r == "kosc" for l in (("", ".l") if odbij else ("",))}
def kosci_miesnia(mid, k):
    w = []
    for n in ZESTAWY[k["kosci"]]:
        i = czyja.get(n) or czyja.get(n[:-2] + ".r", "") + ".l"
        if n not in k["bez"] and i != ".l" and i in sa: w.append(i)
    return list(dict.fromkeys(w + tlo_miesnia(mid)))
widok = {mid: kosci_miesnia(mid, k) for mid, k in MIESNIE.items()}
warstwy = {i: k["warstwa"] for i, k in MIESNIE.items()} | {i: t[1] for i, t in TLO.items()}
print("EKSPORT siatki", len(czesci), round(time.time() - t0), "s", flush=True)

# Cieniowanie zaglebien (AO) zapieczone w wierzcholkach. Kosci stoja razem, a kazdy miesien osobno
# (rozsuniete co 5 m), bo w aplikacji sasiednie miesnie zwykle sa ukryte. Tak samo kosteczki sluchowe: we wnetrzu czaszki bylyby prawie czarne.
Z_AO = ("kosc", "miesien", "cialo", "tlo"); piec = [c for c in czesci if c[0] in Z_AO]
poz, tr, n, nr_m = [], [], 0, 0
for r, i, v, _, t, _ in piec:
    if r != "kosc" or i == "kosteczki": nr_m += 1; v = v + np.array([5 * (nr_m % 20), 5 * (nr_m // 20), 0], np.float32)
    poz.append(v); tr.append(t + n); n += len(v)
ile = n
for r, _, v, _, t, odbij in piec:   # lewa polowa szkieletu tylko rzuca cien
    if r == "kosc" and odbij: poz.append(v * np.array([-1, 1, 1], np.float32)); tr.append(t[:, ::-1] + n); n += len(v)
poz = np.concatenate(poz); tr = np.concatenate(tr)
me = bpy.data.meshes.new("ao"); me.vertices.add(len(poz)); me.vertices.foreach_set("co", poz.ravel())
me.loops.add(tr.size); me.loops.foreach_set("vertex_index", tr.ravel()); me.polygons.add(len(tr))
me.polygons.foreach_set("loop_start", np.arange(0, tr.size, 3)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", [True] * len(tr))
me.materials.append(bpy.data.materials.new("ao")); me.color_attributes.active_color = me.color_attributes.new("AO", "FLOAT_COLOR", "POINT")
ob = bpy.data.objects.new("ao", me); sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "ONEAPI"; p.get_devices()
if hasattr(p, "use_oneapirt"): p.use_oneapirt = False
gpu = False
for d in p.devices: d.use = d.type == "ONEAPI" and not os.environ.get("ANATOTEKA_CPU"); gpu |= d.use
sc.render.engine = "CYCLES"; sc.cycles.device = "GPU" if gpu else "CPU"; sc.cycles.samples = 128
w = bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = 0.035
bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
ao = np.empty(len(poz) * 4, np.float32); me.color_attributes["AO"].data.foreach_get("color", ao); ao = ao.reshape(-1, 4)[:ile, 0].clip(0, 1)
print("EKSPORT AO", round(float(ao.min()), 2), round(float(ao.mean()), 2), round(float(ao.max()), 2), "gpu", gpu, round(time.time() - t0), "s", flush=True)

wierz, ind, spis, i_ao, nv, ni = [], [], [], 0, 0, 0
for r, ident, v, nr, t, odbij in czesci:
    lo = v.min(0); roz = np.maximum(v.max(0) - lo, 1e-6); b = np.zeros((len(v), 12), np.uint8)
    b[:, :6] = np.round((v - lo) / roz * 65535).astype("<u2").view(np.uint8).reshape(-1, 6)
    if r in Z_AO: b[:, 6] = np.round(ao[i_ao:i_ao + len(v)] * 255); i_ao += len(v)
    else: b[:, 6] = 255
    dl = np.linalg.norm(nr, axis=1); dobre = dl > 1e-6
    for j in np.where(~dobre)[0]:   # zdegenerowane trojkaty: normalna najblizszego sasiada
        nr[j] = nr[dobre][((v[dobre] - v[j]) ** 2).sum(1).argmin()]
    nr = nr / np.linalg.norm(nr, axis=1, keepdims=True)
    b[:, 8:11] = np.round(nr * 127).astype(np.int8).view(np.uint8)
    wierz.append(b.tobytes()); ind.append(t.astype("<u2").tobytes())
    spis.append(dict(typ=r, id=ident, v0=nv, v=len(v), i0=ni, i=t.size, lo=[round(float(x), 6) for x in lo], roz=[round(float(x), 6) for x in roz]))
    if r == "kosc" and (tk := tkanka(KOSCI[ident.removesuffix(".l")][0])) != "kosc": spis[-1]["tkanka"] = tk
    if odbij:
        o = dict(spis[-1]); o["id"] += ".l"; o["lewa"] = True; o["lo"] = [-o["lo"][0]] + o["lo"][1:]; o["roz"] = [-o["roz"][0]] + o["roz"][1:]; spis.append(o)
    nv += len(v); ni += t.size
h = json.dumps(dict(wierzcholki=nv, indeksy=ni, czesci=spis, widok=widok, galezie=NERWY_GALEZIE, warstwy=warstwy), separators=(",", ":")).encode()
h += b" " * (-len(h) % 4)
os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, f"{JAKOSC}.fz3d")
open(f, "wb").write(b"FZ3D" + struct.pack("<I", len(h)) + h + b"".join(wierz) + b"".join(ind))
ile_tr = {}
for c in spis: ile_tr[c["typ"]] = ile_tr.get(c["typ"], 0) + c["i"] // 3
print("EKSPORT rysowane trojkaty z lewa strona", ile_tr)
print("EKSPORT KONIEC", JAKOSC, "trojkaty", ni // 3, "MiB", round(os.path.getsize(f) / 2**20, 1), round(time.time() - t0), "s")
