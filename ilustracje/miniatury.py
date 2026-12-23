"""Miniatury kosci, nerwow i calego szkieletu do listy w atlasie (WebP z przezroczystym tlem).

blender -b --factory-startup --disable-autoexec Startup.blend -P miniatury.py -- KATALOG_WEBP [czesc ile_czesci | plik,plik]
"""
import bpy, math, os, sys
from mathutils import Matrix, Vector
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tresc"))
from konfiguracja import KOLORY_KOSCI, KOSCI, MIESNIE, NERWY, NERWY_GALEZIE, TLO, tkanka
import dorobione, kosci as opisy, nerwy as opisy_nerwow
dorobione.struktury()

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; NR, ILE = (int(args[1]), int(args[2])) if len(args) > 2 else (0, 1); TYLKO = args[1].split(",") if len(args) == 2 else []
sc = bpy.data.scenes.new("Miniatury"); bpy.context.window.scene = sc

def mat(nazwa, kolor, alfa=1.0):
    m = bpy.data.materials.new(nazwa); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*kolor, 1); b.inputs["Roughness"].default_value = 0.55; b.inputs["Alpha"].default_value = alfa
    return m
MIES = mat("miesien", (.50, .045, .035))
KOSC, NERW, PASMO = {t: mat(t, c) for t, c in KOLORY_KOSCI.items()}, mat("nerw", (.90, .46, .004)), mat("pasmo", (.60, .63, .62))

def zlacz(nazwa, obiekty, material, grubosc=None):
    """Jedna siatka z kopii obiektow; nerwy (krzywe) dostaja podana grubosc."""
    kopie = []
    for n in obiekty:
        o = bpy.data.objects[n]; d = o.copy(); d.data = o.data.copy(); M = o.matrix_world.copy(); d.parent = None; d.matrix_world = M
        d.hide_render = d.hide_viewport = False
        if d.type == "CURVE":
            d.data.bevel_depth = grubosc; d.data.resolution_u = 4; d.data.bevel_resolution = 2
            for sp in d.data.splines:   # najgrubsze nerwy najwyzej 2,5 raza grubsze od reszty
                for q in (sp.bezier_points if sp.type == "BEZIER" else sp.points): q.radius = min(max(q.radius, 0.8), 2.5)
        d.data.materials.clear(); d.data.materials.append(KOSC[tkanka(n)] if material is KOSC else material)
        if d.type == "MESH": d.data.polygons.foreach_set("material_index", [0] * len(d.data.polygons))
        sc.collection.objects.link(d); kopie.append(d)
    bpy.ops.object.select_all(action="DESELECT")
    for d in kopie: d.select_set(True)
    bpy.context.view_layer.objects.active = kopie[0]
    bpy.ops.object.convert(target="MESH")
    if len(kopie) > 1: bpy.ops.object.join()
    r = bpy.context.view_layer.objects.active; r.name = nazwa; r.hide_render = True
    return r

def obie(nazwy): return [x for n in nazwy for x in ([n, n[:-2] + ".l"] if n.endswith(".r") else [n])]
def punkty(d):   # bound_box krzywych utworzonych przed chwila jest jeszcze nieprzeliczony
    return [v.co for v in d.vertices] if hasattr(d, "vertices") else [q.co.to_3d() for sp in d.splines for q in (sp.bezier_points if sp.type == "BEZIER" else sp.points)]
def pudlo(nazwy):
    p = [bpy.data.objects[n].matrix_world @ q for n in nazwy for q in punkty(bpy.data.objects[n].data)]
    return Vector([min(v[i] for v in p) for i in range(3)]), Vector([max(v[i] for v in p) for i in range(3)])

BOK = "skroniowa ciemieniowa pietowa skokowa lodkowata szescienna klinowate zuchwa sitowa klinowa lemiesz podniebienna chrzastki_nosa cz1 cz2 cz3 cz4 cz5 cz6 cz7 cz8 cz9 cz12 splot_szyjny".split()
TYL = """potyliczna lopatka krzyzowa guziczna grzbietowy_lopatki nadlopatkowy pachowy promieniowy miedzykostny_tylny rdzen posladkowy_gorny
         krotkie_biodra posladkowy_dolny splot_krzyzowy podpotyliczny galezie_tylne skorny_tylny_uda kulszowy piszczelowy strzalkowy_wspolny lydkowy dodatkowy""".split()
GORA = ["krag_c1", "krag_c2", "srodstopie", "paliczki_stopy"]
zadania = []   # (plik, obiekty nerwu, obiekty kosci, polowa kadru w metrach albo None, strona)
for k in opisy.KOSCI: zadania.append(("kosc_" + k["id"], [], [n for c in k["czesci"] for n in KOSCI[c["id"]]], k["id"]))
for nid in [n["id"] for n in opisy_nerwow.NERWY]:
    ob = NERWY.get(nid, [])   # splot ledzwiowy i krzyzowy skladaja sie z samych galezi
    zadania.append(("nerw_" + nid, ob + [n for g in NERWY_GALEZIE.get(nid, []) for n in NERWY[g]], None, nid))
caly = [n for v in KOSCI.values() for n in obie(v)]
zadania.append(("szkielet", [], caly, "szkielet"))
polowa = [n for k in MIESNIE.values() for n in k["ob"]]
zadania.append(("miesnie", polowa, None, "miesnie"))
zadania.append(("nerwy", [n for i, v in NERWY.items() if i != "rdzen" for n in v], None, "nerwy"))

cale = zlacz("CALE", caly, KOSC)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
s = bpy.data.lights.new("s", "SUN"); s.energy = 2.2; s.angle = 0.3; so = bpy.data.objects.new("s", s); sc.collection.objects.link(so)
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "ONEAPI"; p.get_devices(); gpu = False
if hasattr(p, "use_oneapirt"): p.use_oneapirt = False
for d in p.devices: d.use = d.type == "ONEAPI"; gpu |= d.use
sc.render.engine = "CYCLES"; sc.cycles.device = "GPU" if gpu else "CPU"; sc.cycles.samples = 96; sc.cycles.transparent_max_bounces = 32; sc.cycles.use_denoising = False
sc.view_settings.view_transform = "Standard"; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 240
sc.render.image_settings.file_format = "WEBP"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.quality = 82
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co

for i, (plik, nerw, kosc, ident) in enumerate(zadania):
    if i % ILE != NR or TYLKO and plik not in TYLKO: continue
    lo, hi = pudlo(nerw or kosc); srodek = (lo + hi) / 2
    yaw = 90 if ident in BOK else 180 if ident in TYL else 0
    r = max(hi.z - lo.z, (hi.y - lo.y) if yaw == 90 else (hi.x - lo.x)) * 1.12
    if ident == "spojenie_lonowe": kosc = kosc + obie(KOSCI["miedniczna"]); r *= 5   # sam krazek nic nie mowi
    if ident in GORA: r = max(hi.x - lo.x, hi.y - lo.y, (hi.z - lo.z) * 0.9) * 1.15
    czaszkowy = ident.startswith("cz") and ident != "cz10"
    if czaszkowy: r = max(r, 0.2)
    przeswietl = czaszkowy or ident in ("rdzen", "pien_wspolczulny", "sromowy", "cz10", "przeponowy", "splot_ledzwiowy", "splot_krzyzowy")
    if len(nerw) and r > 0.5 and ident not in ("nerwy", "miesnie"): r *= 0.8   # dlugie nerwy: srodkowa czesc, zeby cos bylo widac
    moje = []
    if ident == "miesnie":   # obie strony: lewa to odbicie prawej
        moje += [zlacz(plik, nerw, MIES), zlacz("pasma", [n for v in TLO.values() if v[1] for n in v[0]], PASMO), cale]
        for d in moje[:2]:
            l = d.copy(); l.data = d.data.copy(); sc.collection.objects.link(l); l.matrix_world = Matrix.Diagonal((-1, 1, 1, 1)) @ l.matrix_world; moje.append(l)
    elif nerw: moje.append(zlacz(plik, nerw, NERW, max(0.0006, r * 0.0075) if ident != "nerwy" else 0.004)); moje.append(cale)
    else: moje.append(zlacz(plik, kosc, KOSC))
    for m in moje: m.hide_render = False
    if przeswietl:
        for m in KOSC.values(): m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.16
    a = math.radians(yaw); kier = Vector((-math.sin(a), -math.cos(a), 1.6 if ident in GORA else 0.08)).normalized()
    co.location = srodek + kier * 3; co.rotation_euler = (-kier).to_track_quat("-Z", "Y").to_euler(); c.ortho_scale = r
    so.rotation_euler = (co.rotation_euler.x - 0.6, 0.0, co.rotation_euler.z - 0.6)
    sc.render.filepath = os.path.join(OUT, plik + ".webp"); bpy.ops.render.render(write_still=True)
    for m in moje: m.hide_render = True
    for m in KOSC.values(): m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0
print("MINIATURY KONIEC", NR)
