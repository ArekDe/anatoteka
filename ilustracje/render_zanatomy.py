"""Renderuje ilustracje miesni z modelu Z-Anatomy (CC BY-SA 4.0).

blender -b --factory-startup --disable-autoexec Startup.blend -P render_zanatomy.py -- KATALOG_PNG [id,id,...|wszystkie] [calosc|zblizenia|oba]
Zapisuje PNG oraz raport_*.json (co widac na ktorym ujeciu).
"""
import bpy, json, os, re, sys, time
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from konfiguracja import MIESNIE

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; TYLKO = args[1].split(",") if len(args) > 1 and args[1] != "wszystkie" else list(MIESNIE)
CO = args[2] if len(args) > 2 else "oba"
os.makedirs(OUT, exist_ok=True)
W, H = 1200, 1500

prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "ONEAPI"; prefs.get_devices()
if hasattr(prefs, "use_oneapirt"): prefs.use_oneapirt = False  # dziala bez pakietu intel-level-zero-gpu-raytracing
gpu = False
for d in prefs.devices:
    d.use = d.type == "ONEAPI"; gpu |= d.use

ORD = "First Second Third Fourth Fifth Sixth Seventh Eighth Ninth Tenth Eleventh Twelfth".split()
PALCE = "first second third fourth fifth".split()
obrecz = ["Scapula.r", "Clavicle.r", "Humerus.r"]
klatka = [f"{o} rib.r" for o in ORD] + [f"Costal cartilage of {o.lower()} rib.r" for o in ORD] + ["Manubrium of sternum", "Body of sternum", "Xiphoid process"]
klatka_l = [n[:-2] + ".l" for n in klatka if n.endswith(".r")] + ["Clavicle.l", "Scapula.l"]
kreg = ["Atlas (C1)", "Axis (C2)"] + [f"Vertebra C{i}" for i in range(3, 8)] + [f"Vertebra T{i}" for i in range(1, 13)]
czaszka = [n + s for n in ("Parietal bone", "Temporal bone", "Zygomatic bone", "Maxilla", "Nasal bone", "Lacrimal bone", "Palatine bone") for s in (".r", ".l")] + ["Occipital bone", "Frontal bone", "Sphenoid bone", "Ethmoid bone", "Mandible", "Vomer"]
miednica = [f"Vertebra L{i}" for i in range(1, 6)] + ["Sacrum", "Coccyx", "Hip bone.r", "Hip bone.l"]
reka = [n + " bone.r" for n in ("Scaphoid", "Lunate", "Triquetrum", "Pisiform", "Trapezium", "Trapezoid", "Capitate", "Hamate")]
reka += [f"{p.capitalize()} metacarpal bone.r" for p in PALCE]
reka += [f"{c} phalanx of {p} finger of hand.r" for p in PALCE for c in ("Proximal", "Middle", "Distal") if not (p == "first" and c == "Middle")]
przed = ["Radius.r", "Ulna.r"]
ZESTAWY = {"obrecz": obrecz, "tulow": obrecz + klatka + klatka_l + kreg, "ramie": obrecz + przed,
           "przedramie": ["Humerus.r"] + przed + reka, "reka": przed + reka}
ZESTAWY["tulow_czaszka"] = ZESTAWY["tulow"] + czaszka
ZESTAWY["tulow_miednica"] = ZESTAWY["tulow"] + miednica
KIER = {"przod": (0, -1, .05), "tyl": (0, 1, .05), "bok": (-1, -.12, .05), "przysrodek": (1, -.25, .05), "gora": (-.1, .35, 1), "dol": (-.15, -1, -.75)}

def mat(n, c, r):
    x = bpy.data.materials.new(n); x.use_nodes = True; b = x.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; return x
KOSC = mat("f_kosc", (.80, .72, .56), .6); MIES = mat("f_miesien", (.50, .040, .032), .42)
POCZ = mat("f_pocz", (.72, .015, .015), .5); KON = mat("f_kon", (.015, .11, .75), .5)
kopie = {}
def kopia(n, mt, lustro=False):
    if n not in kopie:
        o = bpy.data.objects.get(n)
        if o is None or not len(o.data.polygons): kopie[n] = None; return None
        # kopia z modyfikatorami: pola przyczepow maja Solidify, bez niego migocza na kosci
        d = o.copy(); me = o.data.copy(); d.data = me; d.name = "f_" + n; M = o.matrix_world.copy()
        d.parent = None; d.hide_render = d.hide_viewport = False
        if lustro: M = Matrix.Diagonal((-1, 1, 1, 1)) @ M
        d.matrix_world = M; me.materials.clear(); me.materials.append(mt)
        me.polygons.foreach_set("material_index", [0] * len(me.polygons)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.update(); kopie[n] = d
    return kopie[n]
def rogi(objs): return [d.matrix_world @ Vector(c) for d in objs for c in d.bound_box]

sc = bpy.data.scenes.new("Fizjo"); bpy.context.window.scene = sc
cam = bpy.data.objects.new("f_kam", bpy.data.cameras.new("f_kam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.clip_start = .01; cam.data.clip_end = 20
slonca = []
for off, e, a in (((-.6, .8, 1), 3.0, .3), ((.9, .1, .8), 1.0, .8)):
    l = bpy.data.objects.new("f_sl", bpy.data.lights.new("f_sl", "SUN")); l.data.energy = e; l.data.angle = a
    sc.collection.objects.link(l); slonca.append((l, Vector(off)))
w = bpy.data.worlds.new("f_w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .45
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "GPU" if gpu else "CPU"; sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.cycles.denoising_use_gpu = gpu
r.film_transparent = True; sc.view_settings.view_transform = "Standard"; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.use_persistent_data = True

def ustaw(kier, objs, margines=1.28, najmniej=.07):
    d = Vector(KIER[kier]).normalized(); cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    R = cam.rotation_euler.to_matrix(); P = [R.transposed() @ p for p in rogi(objs)]
    lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
    sx, sy = hi[0] - lo[0], hi[1] - lo[1]
    cam.data.ortho_scale = max(max(sy, sx * H / W) * margines, najmniej)   # dluzszy bok kadru to wysokosc
    cam.location = R @ Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] + 3))
    for l, off in slonca: l.rotation_euler = (-(R @ off)).to_track_quat("-Z", "Y").to_euler()

def piksele(p):
    im = bpy.data.images.load(p); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    a = a.reshape(-1, 4); a = a[a[:, 3] > .9]
    return int(((a[:, 0] > .45) & (a[:, 1] < .3) & (a[:, 2] < .3)).sum()), int(((a[:, 2] > .45) & (a[:, 0] < .35)).sum())

raport = {}; t0 = time.time()
for mid in TYLKO:
    k = MIESNIE[mid]; ujecia = []; braki = []
    def wez(ns, mt):
        z = []
        for n in ns:
            d = kopia(n, mt, n in k["lustro"])
            (z.append(d) if d else braki.append(n))
        return z
    mies = wez(k["ob"], MIES); P = wez(k["P"], POCZ); K = wez(k["K"], KON)
    kosci = [d for d in (kopia(n, KOSC) for n in ZESTAWY[k["kosci"]] if n not in k["bez"]) if d]
    gole = [d for d in (kopia(n, KOSC) for n in obrecz if n not in k["bez"]) if d]
    if CO == "zblizenia": k = dict(k, tryby=())
    def scena(objs):
        for o in list(sc.collection.objects):
            if o.type == "MESH": sc.collection.objects.unlink(o)
        for o in objs: sc.collection.objects.link(o)
        bpy.context.view_layer.update()
    for tryb in k.get("tryby", ("miesien", "przyczepy")):
        if tryb == "przyczepy" and not (P or K): continue
        kier = k["ujecia"] if tryb == "miesien" else list(dict.fromkeys(k["ujecia"] + ["przod", "tyl"]))
        for u in kier:
            nazwa = u; b = kosci if u in ("przod", "tyl") else [d for d in kosci if not d.name.endswith(".l")]
            scena(b + (mies if tryb == "miesien" else P + K)); ustaw(u, mies + P + K if tryb == "przyczepy" else mies)
            p = os.path.join(OUT, f"{mid}__{tryb}_{nazwa}.png"); r.filepath = p; t1 = time.time(); bpy.ops.render.render(write_still=True, scene=sc.name)
            c, n = piksele(p); ujecia.append(dict(plik=os.path.basename(p), tryb=tryb, ujecie=nazwa, sek=round(time.time() - t1, 1), czerwone=c, niebieskie=n))
    # Zblizenia: osobno poczatkowy i koncowy, ze strony, z ktorej widac najwiecej (proba w malej rozdzielczosci).
    for znak, pola in (("P", P), ("K", K)):
        if CO == "calosc" or not pola: continue
        tlo = gole if znak == "K" and k["goleK"] else [d for d in kosci if not d.name.endswith(".l")]
        if znak == "P": tlo = [d for d in tlo if d.name.removeprefix("f_") not in k["bezP"]]
        scena(tlo + pola); proba = os.path.join(OUT, "_proba.png"); wynik = []
        r.resolution_percentage, sc.cycles.samples, r.filepath = 25, 8, proba
        for u in dict.fromkeys(["przod", "bok", "tyl", "przysrodek"] + k["ujecia"] + k["zbl"]):
            ustaw(u, pola, 1.7, .11); bpy.ops.render.render(write_still=True, scene=sc.name); wynik.append((sum(piksele(proba)), u))
        u = max(wynik)[1]; r.resolution_percentage, sc.cycles.samples = 100, 64
        ustaw(u, pola, 1.7, .11); p = os.path.join(OUT, f"{mid}__zblizenie{znak}_{u}.png"); r.filepath = p; bpy.ops.render.render(write_still=True, scene=sc.name)
        c, n = piksele(p); ujecia.append(dict(plik=os.path.basename(p), tryb="zblizenie" + znak, ujecie=u, czerwone=c, niebieskie=n))
    raport[mid] = dict(ujecia=ujecia, P=len(P), K=len(K), brak=braki)
    print("FIZJO", mid, len(ujecia), "ujec", round(time.time() - t0), "s", "BRAK " + str(braki) if braki else "", flush=True)
    json.dump(raport, open(os.path.join(OUT, f"raport_{CO}_{TYLKO[0]}.json"), "w"), indent=1)
print("FIZJO KONIEC gpu=", gpu)
