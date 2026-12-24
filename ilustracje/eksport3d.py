"""Eksportuje model 3D dla aplikacji (CC BY-SA 4.0, z modelu Z-Anatomy).

blender -b --factory-startup --disable-autoexec Startup.blend -P eksport3d.py -- KATALOG wysoka|oszczedna [k]

Z „k” na koncu powstaje model zenski (zenski.py).

Format .fz3d (little endian): "FZ3D", u32 dlugosc naglowka JSON, naglowek, dopelnienie do 4 B,
wierzcholki po 12 B (u16x3 pozycja w pudelku czesci, u8 cieniowanie, u8 wglebienie, i8x3 normalna, i8 gabczastosc kosci), indeksy u16.
Czesc z "lewa" to odbicie prawej: te same wierzcholki, a pudelko ma ujemna szerokosc. "tkanka" wyroznia chrzastki i zeby.
Typy: kosc, miesien, P i K (przyczepy), nerw, tetnica, zyla, narzad, staw i powiez (maja wlasny "kolor"), tlo (galka oczna, pasma i rozciegna) oraz "cialo", czyli uproszczony miesien
do widoku calego ciala. "przezroczyste" maja torebki, blony i powiezie, a "osobno" czesci pokazywane tylko na swojej stronie, bo powtarzaja albo zaslaniaja inne. Miesnie bez takiej kopii sa na tyle male, ze w obu widokach sluzy ta sama siatka.
"""
import bmesh, bpy, json, os, struct, sys, time
import numpy as np
from mathutils import Matrix
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from konfiguracja import KOSCI, MIESNIE, NERWY, NERWY_GALEZIE, SRODEK, TLO, ZESTAWY, _bez_strony, tkanka, tlo_miesnia
import dorobione, material_kosci
from naczynia_narzady import BEZ_KOBIETY, MESKIE, NACZYNIA, NARZADY, OSOBNE, PLASTER, PRZEZROCZYSTE, RODZAJE, ZAMIANA_K, ZENSKIE
import stawy

OUT, JAKOSC, *PLEC = sys.argv[sys.argv.index("--") + 1:]; KOBIETA = PLEC == ["k"]
OSZCZ = JAKOSC == "oszczedna"; t0 = time.time()
# Najwiecej trojkatow na obiekt miesnia, na miesien w widoku calego ciala i na jedno pole przyczepu.
NA_OBIEKT, NA_CIALO, NA_POLE = (3000, 1500, 500) if OSZCZ else (14000, 2600, 2000)
TYLKO = os.environ.get("ANATOTEKA_TYPY", "").split()   # do prob: tylko te typy czesci
STRONY = os.environ.get("ANATOTEKA_STRONY", "").split()   # do prob: tylko te strony naczyn i narzadow
dorobione.przygotuj(kobieta=KOBIETA); dorobione.narzady(); dorobione.stawy()
if KOBIETA: dorobione.narzady_zenskie()
if KOBIETA:
    import zenski
    for m in zenski.BRAK: del MIESNIE[m]
    for m in zenski.BRAK_TLA: del TLO[m]
sc = bpy.data.scenes.new("Eksport"); bpy.context.window.scene = sc

def rurka(k):
    """Nerwy sa krzywymi. Cienkie pogrubiamy, bo na ekranie telefonu bylyby niewidoczne."""
    k.resolution_u = 2 if OSZCZ else 5; k.bevel_resolution = 1 if OSZCZ else 2; k.fill_mode = "FULL"; k.use_fill_caps = True
    for s in k.splines:
        for p in (s.bezier_points if s.type == "BEZIER" else s.points): p.radius = max(1.3, p.radius * 1.5) if p.radius < 3 else p.radius + 1.5

def naczynie(k):
    """Naczynia maja prawdziwe srednice; tylko najciensze sa pogrubione do 0,8 mm, zeby bylo je widac."""
    r = [p for s in k.splines for p in (s.bezier_points if s.type == "BEZIER" else s.points)]; d = max((p.radius for p in r), default=0) * k.bevel_depth * 1000
    k.resolution_u = (1 if d < 3 else 2) if OSZCZ else (2 if d < 2 else 3); k.bevel_resolution = (0 if d < 1 else 1 if d < 4 else 3) if OSZCZ else (1 if d < 1.2 else 2 if d < 3 else 4 if d < 7 else 6)
    k.fill_mode = "FULL"; k.use_fill_caps = True
    for p in r: p.radius = max(p.radius, .0004 / k.bevel_depth)

def plaster(v, nr, t, od, do):
    """Wycinek siatki miedzy dwiema wysokosciami, z zamknietym i plaskim przekrojem u gory i u dolu."""
    bm = bmesh.new(); w = [bm.verts.new(p) for p in v.tolist()]; bm.verts.index_update()
    for a, b, c in t.tolist():
        try: bm.faces.new((w[a], w[b], w[c]))
        except ValueError: pass   # powtorzony trojkat
    kd = [(p, n) for p, n in zip(v, nr) if od - 3 < p[2] < do + 3]; P, N = np.array([k[0] for k in kd]), np.array([k[1] for k in kd]); wv, wn, wt, n = [], [], [], 0
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5); denka = []
    for z_, znak in ((od, -1), (do, 1)):
        c = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z_), plane_no=(0, 0, znak), clear_outer=True)["geom_cut"]
        d = bmesh.ops.triangle_fill(bm, edges=[e for e in c if isinstance(e, bmesh.types.BMEdge)], use_beauty=True, use_dissolve=False, normal=(0, 0, znak))["geom"]
        denka.append((znak, [np.array([x.co for x in f.verts]) for f in d if isinstance(f, bmesh.types.BMFace)])); bmesh.ops.delete(bm, geom=[f for f in d if isinstance(f, bmesh.types.BMFace)], context="FACES_ONLY")
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update()
    q = np.array([x.co for x in bm.verts]); wv.append(q); wn.append(np.array([N[((P - x) ** 2).sum(1).argmin()] for x in q])); wt.append(np.array([[x.index for x in f.verts] for f in bm.faces])); n = len(q); bm.free()
    for znak, tr in denka:
        if not tr: continue
        x = np.concatenate(tr); i = np.arange(len(x)).reshape(-1, 3); odwrotnie = np.cross(x[i[:, 1]] - x[i[:, 0]], x[i[:, 2]] - x[i[:, 0]])[:, 2] * znak < 0; i[odwrotnie] = i[odwrotnie][:, ::-1]
        wv.append(x); wn.append(np.tile([0., 0, znak], (len(x), 1))); wt.append(i + n); n += len(x)
    return np.concatenate(wv).astype(np.float32), np.concatenate(wn).astype(np.float32), np.concatenate(wt).astype(np.int32)

wycinek = None   # (od, do) w metrach dla stron z PLASTER
ile_obiektow = 1   # w jednej czesci narzadu: im wiecej, tym prostsze moga byc
def najwiecej(rodzaj, n):
    """Limit trojkatow obiektu, ktory modyfikatory zageszczaja. Wiezadla sa male, wiec traca najmniej."""
    if rodzaj == "narzad": return max(300 if OSZCZ else 1100, (3000 if OSZCZ else 14000) // max(1, ile_obiektow))
    return max(300, min(1500, n * .4)) if OSZCZ else 6000
def siatka(nazwa, rodzaj, lustro=False, ident="", wsp=None):
    """Trojkaty obiektu w ukladzie swiata: (pozycje, normalne, indeksy)."""
    o = bpy.data.objects.get(nazwa)
    if o is None or o.type == "MESH" and not len(o.data.polygons): return None
    d = o.copy(); d.data = o.data.copy(); M = o.matrix_world.copy(); d.parent = None
    if lustro: M = Matrix.Diagonal((-1, 1, 1, 1)) @ M
    d.matrix_world = M; d.hide_viewport = False
    if d.type == "CURVE" and rodzaj in ("tetnica", "zyla"): naczynie(d.data)
    elif d.type == "CURVE" and rodzaj == "nerw": rurka(d.data)
    elif d.type == "CURVE":   # przewody i rurowate narzady: gesciej tylko tam, gdzie punktow jest malo albo rura jest gruba
        r = [p for s in d.data.splines for p in (s.bezier_points if s.type == "BEZIER" else s.points)]; g = max((p.radius for p in r), default=0) * d.data.bevel_depth * 1000
        d.data.resolution_u = max(2 if g < 2 else 5, min(12, (300 if g >= 2 else 150) // max(1, len(r)))) // (2 if OSZCZ else 1); d.data.bevel_resolution = (1 if g < 2 else 3) if OSZCZ else (3 if g < 2 else 6)
        d.data.fill_mode = "FULL"; d.data.use_fill_caps = True
    n = sum(max(p.loop_total - 2, 0) for p in d.data.polygons) if d.type == "MESH" else 0
    if wsp is not None: pass
    # Male siatki zostaja bez zmian: ich uproszczenie widac najbardziej, a oszczedza najmniej.
    elif ident.startswith(("krazek", "zeby")) or ident in ("rdzen", "chrzastki_zebrowe", "pien_wspolczulny"): wsp = min(1, max(0.12 if OSZCZ else 0.4, 300 / max(n, 1)))   # gladkie i bardzo geste
    elif rodzaj == "miesien": wsp = min(1, NA_OBIEKT / max(n, 1), max(0.25, 1500 / max(n, 1)) if OSZCZ else 1)
    elif rodzaj in ("narzad", "staw", "powiez"): wsp = 1   # uproszczenie ponizej, bo modyfikatory dopiero zageszczaja siatke
    elif rodzaj in ("tetnica", "zyla"): wsp = 1
    elif rodzaj == "tlo": wsp = min(1, (800 if OSZCZ else 3000) / max(n, 1))
    elif rodzaj in ("kosc", "nerw"): wsp = max(0.25, 1500 / n) if OSZCZ and n > 1500 else 1
    elif nazwa.startswith("fizjo_"): wsp = min(1, NA_POLE / max(n, 1), 0.3 if OSZCZ else 1)   # policzone pola nie maja modyfikatorow
    else: wsp = 0.12 if OSZCZ else 0.4   # pola przyczepow sa zageszczone 8x przez modyfikatory
    if wsp < 1 and n > 60:
        m = d.modifiers.new("dec", "DECIMATE"); m.ratio = wsp
    sc.collection.objects.link(d); bpy.context.view_layer.update()
    ev = d.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
    if rodzaj in ("narzad", "staw", "powiez") and d.type == "MESH" and not wycinek and (n := sum(max(p.loop_total - 2, 0) for p in me.polygons)) > (g := najwiecej(rodzaj, n)):
        ev.to_mesh_clear(); m = d.modifiers.new("dec", "DECIMATE"); m.ratio = g / n; bpy.context.view_layer.update(); ev = d.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
    me.transform(d.matrix_world)
    if d.matrix_world.determinant() < 0: me.flip_normals()
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v)
    nr = np.empty(len(me.vertices) * 3, np.float32); me.vertex_normals.foreach_get("vector", nr)
    t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
    ev.to_mesh_clear(); sc.collection.objects.unlink(d); bpy.data.objects.remove(d)
    v = v.reshape(-1, 3); nr = nr.reshape(-1, 3); t = t.reshape(-1, 3)
    uzyte, odwr = np.unique(t, return_inverse=True)   # bez luznych wierzcholkow
    v, nr, t = v[uzyte], nr[uzyte], odwr.reshape(-1, 3)
    if wycinek: v, nr, t = plaster(v, nr, t, *wycinek)
    if KOBIETA:
        if ident.startswith(("pochewk", "trocz", "bloczk")) or ident == "w_rzepki": rodzaj = "powiez"   # poruszaja sie razem z miesniami, a kaletki z koscmi
        t0_ = len(t); u, t = zenski.ksztalt(nazwa, rodzaj, v, t); nr2 = dorobione.normalne(u, t)
        # Szwy siatki zostaja gladkie: normalne obraca to samo przeksztalcenie, ktore przesuwa wierzcholki.
        h = 4e-4; a = np.cross(nr, np.where(abs(nr[:, :1]) < .9, [[1., 0, 0]], [[0, 1., 0]])); a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9); b = np.cross(nr, a); ruch = lambda q: zenski.ksztalt(nazwa, rodzaj, q, t)[0]
        n = np.cross(ruch(v + a * h) - u, ruch(v + b * h) - u); dl = np.linalg.norm(n, axis=1, keepdims=True); nr = np.where(dl > 1e-12, n / np.maximum(dl, 1e-12), nr2).astype(np.float32)
        v = u.astype(np.float32)
        if len(t) < t0_: q, t = np.unique(t, return_inverse=True); v, nr, t = v[q], nr[q], t.reshape(-1, 3)
    return v, nr, t

czesci = []   # (rodzaj, id, pozycje, normalne, trojkaty, czy rysowac drugi raz jako lewa)
barwy = {}; strona_narzadu = {}
def dodaj(rodzaj, ident, nazwy, lustra=(), odbij=False, wsp=None):
    if TYLKO and rodzaj not in TYLKO: return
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

def odbicie(nazwa, prog=5e-4):
    """Czy lewy obiekt jest dokladnym odbiciem prawego."""
    p, l = bpy.data.objects[nazwa], bpy.data.objects.get(nazwa[:-2] + ".l")
    def poz(o):
        if o.type == "CURVE": v = np.array([q.co[:3] for s in o.data.splines for q in (s.bezier_points if s.type == "BEZIER" else s.points)], np.float32)
        else: v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        M = np.array(o.matrix_world); return v @ M[:3, :3].T + M[:3, 3]
    if l is None: return False
    a, b = poz(p), poz(l); return len(a) == len(b) and bool(np.abs(a * [-1, 1, 1] - b).max() < prog)

def obiekty(opisy, lustro=False):
    """Nazwy z naczynia_narzady.py -> (srodkowe i osobne prawe, osobne lewe, prawe do odbicia). [lustro]: lewa strona zawsze jest odbiciem prawej, bo tak jest z koscmi."""
    S, L, O = [], [], []
    for x in opisy:
        if KOBIETA: x = ZAMIANA_K.get(x, x)
        if x[0] == "@":   # cala kolekcja, po minusie wyjatki
            kol, *bez = x[1:].split(" -"); nz = [o.name for o in bpy.data.collections[kol].all_objects if o.type in ("MESH", "CURVE") and not o.name.endswith(".l") and o.name not in bez and (o.type == "CURVE" or len(o.data.polygons))]
        else: nz = [x if x in bpy.data.objects else x + ".r"]
        for n in dict.fromkeys(nz):
            if KOBIETA and n.removesuffix(".r") in BEZ_KOBIETY: continue
            if not n.endswith(".r") or n == x: S.append(n)   # nazwa podana ze strona nie ma pary
            elif lustro or n[:-2] + ".l" not in bpy.data.objects or odbicie(n, 1.5e-3): O.append(n)
            else: S.append(n); L.append(n[:-2] + ".l")
    return S, L, O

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

przezroczyste, osobne = set(PRZEZROCZYSTE), set()
for spis_ in (NACZYNIA, NARZADY, stawy.STAWY):
    for strona, cz in spis_.items():
        if strona in (MESKIE if KOBIETA else ZENSKIE) or STRONY and strona not in STRONY: continue
        if strona in OSOBNE: osobne |= set(cz)
        for nr, (ident, (r, nazwy)) in enumerate(cz.items()):
            if r == "tlo": continue   # jest juz w TLO
            if spis_ is stawy.STAWY:
                typ, barwa, przeswituje = stawy.RODZAJE[r]; barwy[ident] = [round(a * b, 3) for a, b in zip(barwa, stawy.ODCIENIE[nr % len(stawy.ODCIENIE)] if not przeswituje else (1, 1, 1))]
                if przeswituje: przezroczyste.add(ident)
            else: typ, barwa = RODZAJE[r] if spis_ is NACZYNIA else ("narzad", r); barwy[ident] = barwa; strona_narzadu[ident] = strona
            wycinek = tuple(x / 1000 for x in PLASTER[strona]) if strona in PLASTER else None; S, L, O = obiekty(nazwy, spis_ is stawy.STAWY or strona in ("oko", "aparat_lzowy", "ucho")); ile_obiektow = len(S) + len(O); dodaj(typ, ident, S); dodaj(typ, ident + ".l", L); dodaj(typ, ident, O, odbij=True)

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
Z_AO = ("kosc", "miesien", "cialo", "tlo", "narzad", "staw", "powiez"); piec = [c for c in czesci if c[0] in Z_AO]
poz, tr, n, nr_m, strony_ao = [], [], 0, 0, {}
for r, i, v, _, t, _ in piec:
    if r != "kosc" or i == "kosteczki":   # czesci jednego narzadu stoja razem
        s_ = strona_narzadu.get(i.removesuffix(".l")) if r == "narzad" else None
        if s_ not in strony_ao or s_ is None: nr_m += 1
        if s_: strony_ao.setdefault(s_, nr_m)
        m_ = strony_ao[s_] if s_ else nr_m; v = v + np.array([5 * (m_ % 20), 5 * (m_ // 20), 0], np.float32)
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
    b[:, 7] = np.round((material_kosci.wglebienie(v, nr, t) * .5 + .5) * 255) if r in ("kosc", "narzad", "staw") else 128
    if r == "kosc": b[:, 11] = np.round(material_kosci.gabczastosc(ident, v) * 127)
    wierz.append(b.tobytes()); ind.append(t.astype("<u2").tobytes())
    spis.append(dict(typ=r, id=ident, v0=nv, v=len(v), i0=ni, i=t.size, lo=[round(float(x), 6) for x in lo], roz=[round(float(x), 6) for x in roz]))
    if r == "kosc" and (tk := tkanka(KOSCI[ident.removesuffix(".l")][0])) != "kosc": spis[-1]["tkanka"] = tk
    if (k_ := barwy.get(ident.removesuffix(".l"))) and r in ("tetnica", "zyla", "narzad", "staw", "powiez"): spis[-1]["kolor"] = k_
    if r in ("narzad", "staw", "powiez"): spis[-1] |= {k_: True for k_, z_ in (("przezroczyste", przezroczyste), ("osobno", osobne)) if ident.removesuffix(".l") in z_}
    if odbij:
        o = dict(spis[-1]); o["id"] += ".l"; o["lewa"] = True; o["lo"] = [-o["lo"][0]] + o["lo"][1:]; o["roz"] = [-o["roz"][0]] + o["roz"][1:]; spis.append(o)
    nv += len(v); ni += t.size
h = json.dumps(dict(wierzcholki=nv, indeksy=ni, czesci=spis, widok=widok, galezie=NERWY_GALEZIE, warstwy=warstwy), separators=(",", ":")).encode()
h += b" " * (-len(h) % 4)
os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, f"{JAKOSC}{'_k' if KOBIETA else ''}.fz3d")
open(f, "wb").write(b"FZ3D" + struct.pack("<I", len(h)) + h + b"".join(wierz) + b"".join(ind))
ile_tr = {}
for c in spis: ile_tr[c["typ"]] = ile_tr.get(c["typ"], 0) + c["i"] // 3
print("EKSPORT rysowane trojkaty z lewa strona", ile_tr)
print("EKSPORT KONIEC", JAKOSC, "trojkaty", ni // 3, "MiB", round(os.path.getsize(f) / 2**20, 1), round(time.time() - t0), "s")
