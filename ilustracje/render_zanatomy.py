"""Renderuje ilustracje miesni z modelu Z-Anatomy (CC BY-SA 4.0).

blender -b --factory-startup --disable-autoexec Startup.blend -P render_zanatomy.py -- KATALOG_PNG [id,id,...|wszystkie] [calosc|zblizenia|oba|podglad]
Zapisuje PNG oraz raport_*.json (co widac na ktorym ujeciu). ANATOTEKA_PLEC=k rysuje model zenski.
"""
import bpy, json, os, re, sys, time
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from konfiguracja import KOLORY_KOSCI, MIESNIE, TLO, ZESTAWY, czyja, obrecz, tkanka, tlo_miesnia
import dorobione, material_kosci, zenski

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; TYLKO = args[1].split(",") if len(args) > 1 and args[1] != "wszystkie" else list(MIESNIE)
CO = args[2] if len(args) > 2 else "oba"
os.makedirs(OUT, exist_ok=True)
PODGLAD = CO == "podglad"   # male i szybkie obrazy do sprawdzenia
if PODGLAD: CO = "oba"
W, H = (360, 450) if PODGLAD else (1200, 1500); PROBKI = 12 if PODGLAD else 40
sys.dont_write_bytecode = True; KOBIETA = os.environ.get("ANATOTEKA_PLEC") == "k"; dorobione.przygotuj(TYLKO, KOBIETA)

prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "ONEAPI"; prefs.get_devices()
if hasattr(prefs, "use_oneapirt"): prefs.use_oneapirt = False  # dziala bez pakietu intel-level-zero-gpu-raytracing
gpu = False
for d in prefs.devices:
    d.use = d.type == "ONEAPI" and not os.environ.get("ANATOTEKA_CPU"); gpu |= d.use

KIER = {"przod": (0, -1, .05), "tyl": (0, 1, .05), "bok": (-1, -.12, .05), "przysrodek": (1, -.25, .05), "gora": (-.1, .35, 1), "dol": (-.15, -1, -.75),
        "podeszwa": (0, -.12, -1), "z_gory": (0, -.5, 1), "z_dolu": (0, -.35, -1), "wnetrze": (0, 1, .05), "wnetrze_bok": (1, -.15, .05), "wnetrze_tyl": (.7, 1, .3), "tyl_dol": (0, 1, -.6), "tyl_gora": (-.25, .8, 1), "oczodol": (-.36, -1, -.2)}

def mat(n, c, r):
    x = bpy.data.materials.new(n); x.use_nodes = True; b = x.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; return x
def mat_kosci(n, c):
    """Widoki od wewnatrz przecinaja kosci: ich wnetrze swieci wlasnym jasnym kolorem, zamiast byc czarne."""
    x = mat(n, c, .6); t = x.node_tree; e, m, g = (t.nodes.new("ShaderNode" + w) for w in ("Emission", "MixShader", "NewGeometry")); e.inputs[0].default_value = (c[0] * .78, c[1] * .5, c[2] * .43, 1)
    t.links.new(g.outputs["Backfacing"], m.inputs[0]); t.links.new(t.nodes["Principled BSDF"].outputs[0], m.inputs[1]); t.links.new(e.outputs[0], m.inputs[2]); t.links.new(m.outputs[0], t.nodes["Material Output"].inputs[0])
    return x
KOSC = {t: mat_kosci("f_" + t, c) for t, c in KOLORY_KOSCI.items()}
KOSC["kosc"] = tuple(mat_kosci(f"f_kosc_{i}", KOLORY_KOSCI["kosc"]) for i in range(3))   # osobny material dla kazdego kierunku wlokien
for i, m in enumerate(KOSC["kosc"]): material_kosci.material_cycles(m, KOLORY_KOSCI["kosc"], i)
MIES = mat("f_miesien", (.50, .040, .032), .42); PASMO = mat("f_pasmo", (.60, .63, .62), .35)
POCZ = mat("f_pocz", (.72, .015, .015), .5); KON = mat("f_kon", (.015, .11, .75), .5)
RODZAJ = {MIES.name: "miesien", PASMO.name: "tlo", POCZ.name: "P", KON.name: "K"}
def zmien_plec(me, M, nazwa, mt):
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); m, p = np.array(M.to_3x3()), np.array(M.translation)
    w, _ = zenski.ksztalt(nazwa, "kosc" if isinstance(mt, tuple) else RODZAJ.get(mt.name, "kosc"), v.reshape(-1, 3) @ m.T + p, np.zeros((0, 3), int))
    me.vertices.foreach_set("co", ((w - p) @ np.linalg.inv(m).T).astype(np.float32).ravel()); me.update()
kopie = {}
def kopia(n, mt, lustro=False):
    if n not in kopie:
        o = bpy.data.objects.get(n)
        if o is None or not len(o.data.polygons): kopie[n] = None; return None
        # kopia z modyfikatorami: pola przyczepow maja Solidify, bez niego migocza na kosci
        d = o.copy(); me = o.data.copy(); d.data = me; d.name = "f_" + n; M = o.matrix_world.copy()
        d.parent = None; d.hide_render = d.hide_viewport = False
        if lustro: M = Matrix.Diagonal((-1, 1, 1, 1)) @ M
        if KOBIETA: zmien_plec(me, M, n, mt)
        if isinstance(mt, tuple): mt = mt[material_kosci.cechy(me, M, czyja(n))]
        d.matrix_world = M; me.materials.clear(); me.materials.append(mt)
        me.polygons.foreach_set("material_index", [0] * len(me.polygons)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.update(); kopie[n] = d
    return kopie[n]
def rogi(objs, okno=None):
    if not okno: return [d.matrix_world @ Vector(c) for d in objs for c in d.bound_box]
    p = [d.matrix_world @ w.co for d in objs for w in d.data.vertices]
    return [x for x in p if okno[0] < x.z * 1000 < okno[1]] or p

sc = bpy.data.scenes.new("Anatoteka"); bpy.context.window.scene = sc
cam = bpy.data.objects.new("f_kam", bpy.data.cameras.new("f_kam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.clip_start = .01; cam.data.clip_end = 20
slonca = []
for off, e, a in (((-.6, .8, 1), 3.0, .3), ((.9, .1, .8), 1.0, .8)):
    l = bpy.data.objects.new("f_sl", bpy.data.lights.new("f_sl", "SUN")); l.data.energy = e; l.data.angle = a
    sc.collection.objects.link(l); slonca.append((l, Vector(off)))
w = bpy.data.worlds.new("f_w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .45
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "GPU" if gpu else "CPU"; sc.cycles.samples = PROBKI; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = gpu
r.film_transparent = True; sc.view_settings.view_transform = "Standard"; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.use_persistent_data = True

def ustaw(kier, objs, margines=1.28, najmniej=.07, okno=None):
    d = Vector(KIER[kier]).normalized(); cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    R = cam.rotation_euler.to_matrix(); P = [R.transposed() @ p for p in rogi(objs, okno)]
    lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
    sx, sy = hi[0] - lo[0], hi[1] - lo[1]
    cam.data.ortho_scale = max(max(sy, sx * H / W) * margines, najmniej)   # dluzszy bok kadru to wysokosc
    cam.data.clip_start = 2.99 if kier.startswith("wnetrze") else .01   # widok od wewnatrz przecina to, co zaslania
    cam.location = R @ Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] + 3))
    for l, off in slonca: l.rotation_euler = (-(R @ off)).to_track_quat("-Z", "Y").to_euler()

def piksele(p):
    im = bpy.data.images.load(p); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    a = a.reshape(-1, 4); a = a[a[:, 3] > .9]
    r, g, b = a[:, 0], a[:, 1], a[:, 2]   # odcien, a nie jasnosc: pola w glebi oczodolu leza w cieniu
    return int(((r > .15) & (g < .45 * r) & (b < .45 * r)).sum()), int(((b > .15) & (r < .45 * b) & (g < .75 * b)).sum())

RAPORT = os.path.join(OUT, f"raport_{CO}_{TYLKO[0]}.json"); t0 = time.time()
raport = json.load(open(RAPORT)) if os.path.exists(RAPORT) else {}   # wczesniejsza partia zaczynajaca sie od tego samego miesnia zostaje
for mid in TYLKO:
    k = MIESNIE[mid]; ujecia = []; braki = []
    def wez(ns, mt):
        z = []
        for n in ns:
            d = kopia(n, mt, n in k["lustro"])
            (z.append(d) if d else braki.append(n))
        return z
    mies = wez(k["ob"], MIES); P = wez(k["P"], POCZ); K = wez(k["K"], KON)
    kosci = [d for d in (kopia(n, KOSC[tkanka(n)]) for n in ZESTAWY[k["kosci"]] if n not in k["bez"]) if d]
    pasma = [d for t in tlo_miesnia(mid) if t != "galka_oczna" for d in wez(TLO[t][0], PASMO)]; kadr = [d for d in pasma if d.name.removeprefix("f_") in k["kadr"]]
    # Pasma widac przy samym miesniu, a przy polach tylko wtedy, gdy pole na nich lezy.
    trzyma = pasma if any(c in TLO for c, *_ in k.get("sK") or dorobione.STYKI.get(mid, {}).get("K", [])) else []
    gole = [d for d in (kopia(n, KOSC["kosc"]) for n in obrecz if n not in k["bez"]) if d]
    if CO == "zblizenia": k = dict(k, tryby=())
    def scena(objs):
        for o in list(sc.collection.objects):
            if o.type == "MESH": sc.collection.objects.unlink(o)
        for o in objs: sc.collection.objects.link(o)
        bpy.context.view_layer.update()
    def strona(objs, u):
        """Lewa polowa zaslania widok z boku, ale z przodu i z tylu bez niej brakowaloby pol czaszki albo miednicy."""
        return objs if u in ("przod", "tyl", "wnetrze", "z_gory", "z_dolu", "wnetrze_tyl", "tyl_dol", "tyl_gora", "oczodol") else [d for d in objs if not d.name.endswith(".l")]
    def tlo_dla(u):
        if u == "gora" and k["kosci"] == "stopa": return [d for d in kosci if d.name not in ("f_Tibia.r", "f_Fibula.r")]
        return strona(kosci, u)
    def proba():
        """Ile widac czerwonego i niebieskiego: szybki, maly obraz."""
        p = os.path.join(OUT, f"_proba_{TYLKO[0]}.png"); r.resolution_percentage, sc.cycles.samples, r.filepath = 100 if PODGLAD else 25, 4 if PODGLAD else 8, p
        bpy.ops.render.render(write_still=True, scene=sc.name); r.resolution_percentage, sc.cycles.samples = 100, PROBKI; return piksele(p)
    for tryb in k.get("tryby", ("miesien", "przyczepy")):
        if tryb == "przyczepy" and not (P and K): continue   # jeden przyczep lepiej widac na zblizeniu
        kier = k["ujecia"] if tryb == "miesien" else list(dict.fromkeys(k["ujecia"] + ([] if k["kosci"] in ("stopa", "miednica") else ["przod", "tyl"])))
        kier_pola = None
        if tryb == "przyczepy":   # pelny obraz tylko z tej strony, z ktorej najlepiej widac oba przyczepy
            proby = []
            for u in kier:
                scena(tlo_dla(u) + P + K + trzyma); ustaw(u, mies + P + K); proby.append((min(proba()), u))
            kier_pola = max(proby)[1]
        for u in kier:
            nazwa = u; b = tlo_dla(u)
            scena(b + (mies + pasma if tryb == "miesien" else P + K + trzyma)); ustaw(u, mies + P + K if tryb == "przyczepy" else mies + kadr, najmniej=k["najmniej"] or .07)
            if tryb == "przyczepy" and u != kier_pola: continue
            p = os.path.join(OUT, f"{mid}__{tryb}_{nazwa}.png"); r.filepath = p; t1 = time.time(); bpy.ops.render.render(write_still=True, scene=sc.name)
            c, n = piksele(p); ujecia.append(dict(plik=os.path.basename(p), tryb=tryb, ujecie=nazwa, sek=round(time.time() - t1, 1), czerwone=c, niebieskie=n))
    # Zblizenia: osobno poczatkowy i koncowy, ze strony, z ktorej widac najwiecej (proba w malej rozdzielczosci).
    for znak, pola in (("P", P), ("K", K)):
        if CO == "calosc" or not pola: continue
        tlo = gole if znak == "K" and k["goleK"] else kosci
        if znak == "P": tlo = [d for d in tlo if d.name.removeprefix("f_") not in k["bezP"]] + [kopia(n, KOSC[tkanka(n)]) for n in k["zP"]]
        okno = k["okno"].get(znak) if isinstance(k["okno"], dict) else k["okno"]
        def zblizenie(u):
            scena((tlo if tlo is gole else strona(tlo, u)) + pola + (trzyma if znak == "K" else []))
            ustaw(u, pola, *((1.05, .11, okno) if okno else (1.7, k["blisko"] or .11)))
        wynik = []
        for u in [k["uj" + znak]] if k["uj" + znak] else dict.fromkeys(["przod", "bok", "tyl", "przysrodek"] + k["ujecia"] + k["zbl"]): zblizenie(u); wynik.append((sum(proba()), u))
        u = max(wynik)[1]
        zblizenie(u); p = os.path.join(OUT, f"{mid}__zblizenie{znak}_{u}.png"); r.filepath = p; bpy.ops.render.render(write_still=True, scene=sc.name)
        c, n = piksele(p); ujecia.append(dict(plik=os.path.basename(p), tryb="zblizenie" + znak, ujecie=u, czerwone=c, niebieskie=n))
    raport[mid] = dict(ujecia=ujecia, P=len(P), K=len(K), brak=braki)
    print("ANATOTEKA", mid, len(ujecia), "ujec", round(time.time() - t0), "s", "BRAK " + str(braki) if braki else "", flush=True)
    json.dump(raport, open(RAPORT, "w"), indent=1)
print("ANATOTEKA KONIEC gpu=", gpu)
