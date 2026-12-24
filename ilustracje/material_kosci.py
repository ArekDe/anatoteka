"""Wyglad powierzchni kosci: wspolny dla rysunkow i modelu 3D.

wglebienie(v, n, t)  -1..1: grzbiety ujemne, rowki i dolki dodatnie (skala kilku mm)
gabczastosc(id, v)    0..1: gladka istota zbita trzonu albo porowate nasady i kosci krotkie
cechy(siatka, M, id)  zapisuje obie cechy w siatce Blendera; potrzebuje ich material_cycles
material_cycles(...)  te same wzory co w shaderze aplikacji (Renderer.kt), zapisane w wezlach Cycles
"""
import numpy as np

SKALA = .0035   # wielkosc szczegolow, ktore maja byc jasniejsze albo ciemniejsze (metry)
DLUGIE = ("ramienna", "promieniowa", "lokciowa", "udowa", "piszczelowa", "strzalkowa", "obojczyk", "srodrecze", "srodstopie", "paliczek")
STALE = {"krag": .50, "krzyzowa": .46, "guziczna": .46, "mostek": .50, "zebro": .30, "lopatka": .24, "miedniczna": .32, "rzepka": .42, "zuchwa": .22, "szczeka": .3, "gnykowa": .3}
NADGARSTEK_STEP = ("lodeczkowata", "ksiezycowata", "trojgraniasta", "grochowata", "czworoboczna", "glowkowata", "haczykowata", "skokowa", "pietowa", "lodkowata", "szescienna", "klinowata", "trzeszczki")

def wglebienie(v, n, t):
    if not len(t): return np.zeros(len(v), np.float32)
    v = np.asarray(v, np.float64); n = np.asarray(n, np.float64); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    _, w = np.unique(np.round(v * 2e5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); m = int(w.max()) + 1   # szwy: te same punkty razem
    ile = np.bincount(w, minlength=m); p = np.stack([np.bincount(w, v[:, i], m) for i in range(3)], 1) / ile[:, None]
    e = w[np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])]; e = e[e[:, 0] != e[:, 1]]; e = np.unique(np.sort(e, 1), axis=0)
    dl = float(np.median(np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1))); powt = int(np.clip(round((SKALA / max(dl, 1e-5)) ** 2), 1, 45))
    a, b = np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]]); st = np.maximum(np.bincount(a, minlength=m), 1); q = p
    for _ in range(powt): q = .4 * q + .6 * np.stack([np.bincount(a, q[b, i], m) for i in range(3)], 1) / st[:, None]
    return np.tanh(((q - p)[w] * n).sum(1) / (SKALA * .16)).astype(np.float32)

def gabczastosc(ident, v):
    ident = ident.removesuffix(".l")
    if ident.startswith(NADGARSTEK_STEP): return np.full(len(v), .46, np.float32)
    for k, x in STALE.items():
        if ident.startswith(k): return np.full(len(v), x, np.float32)
    if not ident.startswith(DLUGIE): return np.full(len(v), .16, np.float32)   # czaszka
    s = v - v.mean(0); os = np.linalg.svd(s[::max(1, len(s) // 4000)], full_matrices=False)[2][0]; x = s @ os; x = np.abs((x - x.min()) / max(np.ptp(x), 1e-9) - .5) * 2
    # Najwiecej otworkow jest tuz przy nasadach, a same powierzchnie stawowe sa znowu gladsze.
    e = np.clip((x - .52) / .32, 0, 1); k = np.clip((x - .90) / .08, 0, 1); drobna = ident.startswith(("srodrecze", "srodstopie", "paliczek", "obojczyk"))
    return (.10 + (.34 if drobna else .46) * e * e * (3 - 2 * e) * (1 - .45 * k)).astype(np.float32)

def os_kosci(v):
    """Kierunek wlokien: 0 = x, 1 = y, 2 = z, czyli najdluzsza strona pudelka."""
    return int(np.ptp(v, axis=0).argmax())

def cechy(me, M, ident):
    """Zapisuje w siatce Blendera cechy potrzebne materialowi. Zwraca kierunek wlokien."""
    m = np.array(M.to_3x3()); v, n = (np.empty(len(me.vertices) * 3, np.float32) for _ in range(2)); me.vertices.foreach_get("co", v); me.vertices.foreach_get("normal", n)
    v = v.reshape(-1, 3) @ m.T + np.array(M.translation); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
    for nazwa, x in (("wglebienie", wglebienie(v, n.reshape(-1, 3) @ np.linalg.inv(m), t.reshape(-1, 3))), ("gabczastosc", gabczastosc(ident, v))):
        a = me.attributes.get(nazwa) or me.attributes.new(nazwa, "FLOAT", "POINT"); a.data.foreach_set("value", x)
    return os_kosci(v)

def material_cycles(m, kolor, os_):
    """Podlacza do wezla Principled materialu [m] barwe, polysk i nierownosci kosci. Wlokna biegna wzdluz osi [os_]."""
    import bpy, tekstura_kosci as tk
    im = bpy.data.images.get("fizjo kosc")
    if im is None:
        im = bpy.data.images.new("fizjo kosc", tk.N, tk.N, alpha=False, float_buffer=True, is_data=True); im.pixels.foreach_set(np.dstack([tk.odcien, tk.prog, tk.h, np.ones_like(tk.h)]).astype(np.float32).ravel()); im.update()
    t = m.node_tree
    def w(typ, *wej, wy=0, **cechy_):
        q = t.nodes.new("ShaderNode" + typ)
        for a, b in cechy_.items(): setattr(q, a, b)
        for i, x in enumerate(wej):
            if isinstance(x, bpy.types.NodeSocket): t.links.new(x, q.inputs[i])
            elif x is not None: q.inputs[i].default_value = x
        return q.outputs[wy]
    def L(op, *a): return w("Math", *a, operation=op)
    def V(op, *a): return w("VectorMath", *a, operation=op)
    def razy(v, s): return V("SCALE", v, None, None, s)
    def mix(a, b, f): return V("ADD", a, razy([y - x for x, y in zip(a, b)], f))
    def smooth(a, b, x): return w("MapRange", x, a, b, 0.0, 1.0, interpolation_type="SMOOTHSTEP")
    def xyz(v): q = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(v, q.inputs[0]); q = list(q.outputs); return q[os_ - 2:] + q[:os_ - 2] if os_ < 2 else q   # os wlokien na koniec
    geo = t.nodes.new("ShaderNodeNewGeometry"); n = [L("POWER", L("ABSOLUTE", x), 5.0) for x in xyz(geo.outputs["Normal"])]; suma = L("ADD", L("ADD", n[0], n[1]), n[2]); n = [L("DIVIDE", x, suma) for x in n]
    p = xyz(razy(geo.outputs["Position"], 31.25))
    def tekstura(p):
        k = [razy(w("TexImage", w("CombineXYZ", p[a], p[b], 0.0), image=im), n[c]) for a, b, c in ((1, 2, 0), (0, 2, 1), (0, 1, 2))]; q = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(V("ADD", V("ADD", k[0], k[1]), k[2]), q.inputs[0]); return q.outputs
    odcien, prog, wys = tekstura(p); plama = tekstura([L("MULTIPLY_ADD", x, .19, .37) for x in p])[0]
    gab, wgl = (w("Attribute", wy=2, attribute_name=x) for x in ("gabczastosc", "wglebienie"))
    otwarte = w("Clamp", L("MULTIPLY", gab, L("MULTIPLY_ADD", plama, 3.0, -.5)), 0.0, .8); por = smooth(L("SUBTRACT", 1.0, otwarte), L("SUBTRACT", 1.45, otwarte), prog)
    ton = w("Clamp", L("SUBTRACT", L("SUBTRACT", 1.5, L("MULTIPLY", plama, 1.5)), L("MULTIPLY", odcien, .9)))   # .30 - 1.5 * (plama - .5) - .9 * (odcien - .5)
    zaciemnienie = w("AmbientOcclusion", None, .03, wy=1, samples=3)
    b = [float(x) for x in kolor]
    for c in (mix((1.05, 1.04, 1.02), (.80, .68, .50), ton), mix((1, 1, 1), (.95, .88, .78), gab), mix((1, 1, 1), (.60, .43, .27), L("MULTIPLY", L("MAXIMUM", wgl, 0.0), .62)), mix((1, 1, 1), (1.13, 1.13, 1.13), L("MAXIMUM", L("MULTIPLY", wgl, -1.0), 0.0)),
              mix((.80, .64, .48), (1, 1, 1), smooth(.05, .70, zaciemnienie)), mix((1, 1, 1), (.42, .29, .19), L("MULTIPLY", por, .68))): b = V("MULTIPLY", b, c)
    bs = t.nodes["Principled BSDF"]; t.links.new(b, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .55
    t.links.new(L("MULTIPLY", L("MULTIPLY", L("SUBTRACT", 1.35, gab), L("SUBTRACT", 1.0, por)), .3), bs.inputs["Specular IOR Level"])
    g = t.nodes.new("ShaderNodeBump"); g.inputs["Strength"].default_value = 1; g.inputs["Distance"].default_value = 1   # wysokosc w metrach: kafelek 1024 px ma 32 mm, a nachylenie w teksturze to .62 roznicy wysokosci
    t.links.new(L("MULTIPLY", wys, L("MULTIPLY", L("MULTIPLY_ADD", gab, .40, .34), .62 * .032 / tk.N)), g.inputs["Height"]); t.links.new(g.outputs[0], bs.inputs["Normal"])
