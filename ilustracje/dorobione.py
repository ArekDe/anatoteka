"""Struktury, ktorych model Z-Anatomy nie ma albo ma niepelne. Dziala wewnatrz Blendera.

Pola przyczepow: fragment kosci lezacy najblizej miesnia (sP / sK w miesnie_ciala.py i STYKI nizej).
Miesnie: brakujace brzusce sa kopia jedynego, ktory jest w modelu, przeniesiona na sasiednie palce.
Nerwy: przebieg poprowadzony recznie wedlug sasiednich struktur modelu (polozenia w mm).
"""
import hashlib, os
import bmesh, bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from konfiguracja import _KREG, _NR, KOSCI, MIESNIE, TLO
from miesnie_ciala import ZEWN

BOK = 0.0016    # najdluzszy bok trojkata w dorobionych polach (m)
def geometria(nazwa):
    """Wierzcholki i trojkaty obiektu z modyfikatorami, w ukladzie swiata (metry)."""
    o = bpy.data.objects[nazwa]; me = o.data
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v)
    t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t)
    M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = t.reshape(-1, 3)
    return v, t[:, ::-1] if np.linalg.det(M[:3, :3]) < 0 else t

def zlacz(nazwy):
    V, T, n = [], [], 0
    for x in nazwy:
        v, t = geometria(x); V.append(v); T.append(t + n); n += len(v)
    return np.concatenate(V), np.concatenate(T)

NORMALNE = {}   # obiekt -> normalne wierzcholkow (gladkie jak na kosci)
def nowy(nazwa, v, t, nr=None):
    me = bpy.data.meshes.new(nazwa); me.from_pydata(np.asarray(v, float).tolist(), [], np.asarray(t).tolist()); me.update()
    if nr is not None: me.normals_split_custom_set_from_vertices(nr.tolist()); NORMALNE[nazwa] = nr
    o = bpy.data.objects.new(nazwa, me); bpy.context.scene.collection.objects.link(o)
    return nazwa

def zageszcz(v, t, nr, bok, drzewo, mm):
    """Dzieli trojkaty na cztery, az boki beda krotsze niz `bok`; odrzuca te daleko od miesnia."""
    for _ in range(6):
        sr = v[t].mean(1); prom = np.linalg.norm(v[t] - sr[:, None], axis=2).max(1) + mm / 1000 + .003
        t = t[[drzewo.find_nearest(Vector(p), float(r))[0] is not None for p, r in zip(sr, prom)]]
        if not len(t): return v, t, nr
        dl = np.stack([np.linalg.norm(v[t[:, i]] - v[t[:, (i + 1) % 3]], axis=1) for i in range(3)], 1) > bok
        if not dl.any(): break
        kr = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)
        u, odw = np.unique(kr, axis=0, return_inverse=True); odw = odw.reshape(3, -1).T + len(v)
        v = np.concatenate([v, (v[u[:, 0]] + v[u[:, 1]]) / 2]); nr = np.concatenate([nr, nr[u[:, 0]] + nr[u[:, 1]]])
        ile = dl.sum(1); obrot = np.where(ile == 1, dl.argmax(1), np.where(ile == 2, ((~dl).argmax(1) + 1) % 3, 0))   # dzielone krawedzie na poczatek
        k = (np.arange(3) + obrot[:, None]) % 3; t = np.take_along_axis(t, k, 1); m = np.take_along_axis(odw, k, 1)
        a, b, c = t.T; ab, bc, ca = m.T
        def z(n, *tr): return [np.stack(x, 1)[ile == n] for x in tr]
        t = np.concatenate(z(0, (a, b, c)) + z(1, (a, ab, c), (ab, b, c)) + z(2, (a, ab, c), (ab, bc, c), (ab, b, bc)) + z(3, (a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)))
    return v, t, nr / np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)

def scal(v, t):
    """Laczy wierzcholki w tym samym miejscu (modele maja szwy)."""
    _, i, odw = np.unique(np.round(v * 1e5).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    t = odw.reshape(-1)[t]; return v[i], t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]

def normalne(v, t):
    n = np.zeros_like(v, dtype=np.float64); w = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    for i in range(3): np.add.at(n, t[:, i], w)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)

def skladowe(n, grupy):
    """Numer spojnego kawalka dla kazdego z n wierzcholkow; grupy = krawedzie albo trojkaty."""
    e = np.arange(n)
    while True:
        m = e[grupy].min(1); e2 = e.copy()
        for i in range(grupy.shape[1]): np.minimum.at(e2, grupy[:, i], m)
        e2 = e2[e2]
        if (e2 == e).all(): return e
        e = e2

def inne_kosci():
    """Wszystkie kosci razem i numer kosci, do ktorej nalezy kazdy trojkat."""
    V, T, czyj, n = [], [], [], 0
    for i, ns in KOSCI.items():
        for nazwy in (ns, [x[:-2] + ".l" for x in ns if x.endswith(".r")]):
            if not nazwy: continue
            v, t = zlacz(nazwy); V.append(v); T.append(t + n); czyj += [i if nazwy is ns else i + ".l"] * len(t); n += len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(T).tolist()), czyj

def styk(drzewo, pudlo, kosc, mm, war, inne=None):
    """Latka na powierzchni kosci w odleglosci do `mm` od miesnia. inne = (drzewo wszystkich kosci, czyj trojkat, ta kosc)."""
    v, t = scal(*kosc); nr = normalne(v, t); d = (mm + 4) / 1000
    blisko = ((v > pudlo[0] - d) & (v < pudlo[1] + d)).all(1); t = t[blisko[t].any(1)]
    if not len(t): return None
    u, t = np.unique(t, return_inverse=True); v = v[u]; t = t.reshape(-1, 3)
    v, t, nr = zageszcz(v, t, nr[u], BOK, drzewo, mm)
    if not len(t): return None
    u, t = np.unique(t, return_inverse=True); v, nr, t = v[u], nr[u], t.reshape(-1, 3)
    f = np.empty(len(v))
    for i, p in enumerate(v):
        q, n, _, o = drzewo.find_nearest(Vector(p))
        f[i] = -o if (Vector(p) - q).dot(n) < 0 and o < .012 else o
    f = np.clip(f * 1000 - mm, -2.5, 4)   # mocniej licza sie wierzcholki blisko granicy
    x, y, z = v.T * 1000; nx, ny, nz = nr.T
    ok = np.array(np.broadcast_to(np.asarray(eval(war), bool), f.shape))
    if inne:   # w stawie i w szwie, gdzie tuz przed powierzchnia lezy inna kosc, miesien nie moze sie przyczepiac
        for i in np.flatnonzero(ok & (f < 1)):
            j = inne[0].ray_cast(Vector(v[i] + nr[i] * .0003), Vector(nr[i]), .0025)[2]
            if j is not None and inne[1][j] != inne[2]: ok[i] = False
    f = np.where(ok, f, np.maximum(f, 1.0))
    kr, ile = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1), axis=0, return_counts=True)
    for _ in range(14):   # gladsza granica
        s = np.zeros_like(f); c = np.zeros_like(f)
        for a, b in ((0, 1), (1, 0)): np.add.at(s, kr[:, a], f[kr[:, b]]); np.add.at(c, kr[:, a], 1)
        f = (f + s / np.maximum(c, 1)) / 2
    # male dziury calkiem otoczone polem: miesien tylko odstaje tam od kosci
    w = f < 0; e = skladowe(len(v), kr[~w[kr].any(1)]); zle = ~ok; zle[kr[ile == 1]] = True
    f[~w & (np.bincount(e, zle)[e] == 0) & (np.bincount(e)[e] < .2 * w.sum())] = -.5
    w = f < 0; nv, nn, ntr, mapa = list(v), list(nr), [], {}
    def przeciecie(a, b):
        k = (min(a, b), max(a, b))
        if k not in mapa:
            s = f[a] / (f[a] - f[b]); mapa[k] = len(nv); nv.append(v[a] + (v[b] - v[a]) * s); nn.append(nr[a] + (nr[b] - nr[a]) * s)
        return mapa[k]
    for tr in t[w[t].any(1)]:
        wiel = []
        for i in range(3):
            a, b = tr[i], tr[(i + 1) % 3]
            if w[a]: wiel.append(a)
            if w[a] != w[b]: wiel.append(przeciecie(a, b))
        ntr += [(wiel[0], wiel[i], wiel[i + 1]) for i in range(1, len(wiel) - 1)]
    if not ntr: return None
    v, nr, t = np.array(nv), np.array(nn), np.array(ntr)
    # wyspy mniejsze niz 12% najwiekszej to przypadkowe zetkniecia
    et = skladowe(len(v), t); pole = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1) / 2
    suma = np.bincount(et[t[:, 0]], pole, len(v)); t = t[suma[et[t[:, 0]]] >= max(suma.max() * .12, 2e-6)]
    if not len(t): return None
    u, t = np.unique(t, return_inverse=True)
    nr = nr[u] / np.maximum(np.linalg.norm(nr[u], axis=1, keepdims=True), 1e-9)
    return v[u] + nr * .00045, t.reshape(-1, 3), nr

# Przyczepy miesni konczyny gornej, ktorych nie ma w modelu.
def _s(czesci, mm=2.5, war="1"): return [(c, mm, war) for c in czesci.split()]
# Przeciwstawiacz konczy sie na calej dlugosci brzegu promieniowego I kosci srodrecza: od 3 do 37 mm od jej podstawy, tylko z przodu.
_KCIUK = "(ny < -.35) & (abs(-.63 * (x + 285) - .41 * (y + 30) - .65 * (z - 842) - 20) < 17)"
_TH, _BL = " ".join(f"krag_th{i}" for i in range(1, 6)), "paliczek_reki_{}_blizszy"
STYKI = {
    "czworoboczny": dict(P=_s("krag_c7 " + " ".join(f"krag_th{i}" for i in range(1, 13)), 5, "x > -9")), 
    # ponizej Th12 laczy go z kregoslupem powiez piersiowo-ledzwiowa, ktorej w modelu nie ma
    "najszerszy_grzbietu": dict(K=_s("ramienna", 3), P=_s(" ".join(f"krag_th{i}" for i in range(7, 13)), 5, "x > -9") + _s("krag_l1 krag_l2 krag_l3 krag_l4 krag_l5", 16, "(x > -4) & (ny > .3)")
                                + _s("krzyzowa", 14, "(x > -4) & (ny > .3) & (z > 895)") + _s("zebro_10 zebro_11 zebro_12", 2.5, ZEWN + " & (y > 30)")),
    "nawrotny_obly": dict(P=_s("lokciowa", 2.5, "z > 1062")), "zginacz_powierzchowny_palcow": dict(P=_s("lokciowa", 2, "z > 1066")), "odwracacz": dict(P=_s("ramienna", 1)),
    "przywodziciel_kciuka": dict(P=_s("srodrecze_3", 2, "ny < 0") + _s("srodrecze_2", 2, "(ny < 0) & (z > 824)")),
    "rownolegloboczny_wiekszy": dict(P=_s(_TH, 4, "x > -9")), "rownolegloboczny_mniejszy": dict(P=_s("krag_c6 krag_c7 krag_th1", 4, "x > -9")),
    "podobojczykowy": dict(P=_s("zebro_1", 4, "x > -58") + _s("chrzastki_zebrowe", 4, "x < -40")), "obly_wiekszy": dict(K=_s("ramienna", 3)), "kruczo_ramienny": dict(K=_s("ramienna")),
    "zginacz_promieniowy_nadgarstka": dict(K=_s("srodrecze_2 srodrecze_3", 3)), "zginacz_gleboki_palcow": dict(P=_s("lokciowa", 2)),
    "nawrotny_czworoboczny": dict(P=_s("lokciowa", 2), K=_s("promieniowa", 2)), "prostownik_palca_malego": dict(K=_s("paliczek_reki_5_blizszy paliczek_reki_5_srodkowy", 8, "ny > .25")),
    "prostownik_lokciowy_nadgarstka": dict(K=_s("srodrecze_5", 3)), "odwodziciel_krotki_kciuka": dict(P=_s("lodeczkowata czworoboczna_wieksza"), K=_s(_BL.format(1), 8)),
    "zginacz_krotki_kciuka": dict(K=_s(_BL.format(1), 8)), "przeciwstawiacz_kciuka": dict(P=_s("czworoboczna_wieksza", 3), K=_s("srodrecze_1", 8, _KCIUK)), "przeciwstawiacz_palca_malego": dict(K=_s("srodrecze_5", 2)),
    "miedzykostne_grzbietowe": dict(K=_s(" ".join(_BL.format(i) for i in (2, 3, 4)))),
    "miedzykostne_dloniowe": dict(P=_s("srodrecze_2 srodrecze_4 srodrecze_5", 2), K=_s(" ".join(_BL.format(i) for i in (2, 4, 5)))),
}

def _uklad(srod, bliz, do):
    """Uklad wspolrzednych palca: poczatek, osie (wzdluz, w bok, w poprzek) i skala."""
    a, b, c = (geometria(n)[0].mean(0) for n in (srod, bliz, do)); os = b - a; dl = np.linalg.norm(os); os = os / dl
    bok = c - a; bok = bok - os * bok.dot(os); bok /= np.linalg.norm(bok)
    return (a + b) / 2, np.stack([os, bok, np.cross(os, bok)]), dl

def brzusce():
    """Miesnie glistowate stopy II-IV oraz miedzykostne dloniowe I i II."""
    P = "First Second Third Fourth Fifth".split()
    def ukl(czesc, i):
        s, k = (" metacarpal bone.r", "hand") if czesc == "reka" else (" metatarsal bone.r", "foot")
        return _uklad(P[i - 1] + s, f"Proximal phalanx of {P[i - 1].lower()} finger of {k}.r", P[(i - 2) if i > 2 else 0] + s)
    for wzor, czesc, z, kopie in (("Lumbrical muscles of foot.r", "stopa", 2, ((3, 1), (4, 1), (5, 1))), ("Palmar interossei muscles.r", "reka", 5, ((2, -1), (4, 1)))):
        v, t = geometria(wzor); o, R, dl = ukl(czesc, z); w = (v - o) @ R.T / dl
        for i, strona in kopie:
            o2, R2, dl2 = ukl(czesc, i); u = w * [dl2, dl * strona, dl]
            nowy(f"fizjo {wzor[:-2]} {i}.r", u @ R2 + o2, t if strona > 0 else t[:, ::-1])

def pas(nazwa, punkty, bok, pierscienie=26, boki=14):
    """Miesien jako splaszczony walek. Punkty: (x, y, z, szerokosc, grubosc) w mm; `bok` = kierunek szerokosci."""
    p = np.array(punkty, float); n = len(p); s = np.linspace(0, n - 1, pierscienie); i = np.clip(s.astype(int), 0, n - 2); u = (s - i)[:, None]
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); a, b, c, d = (q[i + k] for k in range(4))
    w = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)   # krzywa Catmulla-Roma
    os = np.gradient(w[:, :3], axis=0); os /= np.linalg.norm(os, axis=1, keepdims=True)
    bok = np.asarray(bok, float); x = bok - os * (os @ bok)[:, None]; x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(os, x)
    k = np.arange(boki) * 2 * np.pi / boki; r = np.maximum(w[:, 3:], .3) / 2
    v = w[:, None, :3] + x[:, None] * (np.cos(k)[None, :, None] * r[:, 0, None, None]) + y[:, None] * (np.sin(k)[None, :, None] * r[:, 1, None, None])
    v = np.vstack([v.reshape(-1, 3), w[0, :3], w[-1, :3]]) / 1000; t = []
    for g in range(pierscienie - 1):
        for j in range(boki): e, f = g * boki + j, g * boki + (j + 1) % boki; t += [(e, f, f + boki), (e, f + boki, e + boki)]
    kon = pierscienie * boki
    for j in range(boki): t += [(kon, (j + 1) % boki, j), (kon + 1, kon - boki + j, kon - boki + (j + 1) % boki)]
    nowy(nazwa, v, np.array(t))
    for w_ in bpy.data.objects[nazwa].data.polygons: w_.use_smooth = True

def krocze_zenskie():
    """Miesnie krocza kobiety, w polozeniach modelu meskiego (potem zmienia je zenski.py). Opuszkowo-gabczasty obejmuje z obu stron przedsionek pochwy."""
    pas("fizjo kulszowo-jamisty.r", [(-35, 20.5, 801.5, 4, 2.5), (-27, 4.5, 803.5, 7, 3.6), (-18.3, -10.5, 808.5, 6.5, 3.6), (-9.8, -24, 816.5, 4, 2.8), (-4, -31, 822, 2.2, 1.8)], (1, .3, -.6))
    pas("fizjo opuszkowo-gabczasty.r", [(-2, 39, 807, 3, 3), (-8, 31, 804, 7, 4), (-12.5, 18, 802, 9, 4.5), (-12.5, 4, 803, 9, 4.5), (-8, -10, 807, 6.5, 4), (-3.6, -20, 813.5, 3.6, 2.8), (-2, -26, 819, 2.2, 1.8)], (.5, 0, .85))
    pas("fizjo poprzeczny powierzchowny krocza.r", [(-34, 26, 805, 4.5, 2.6), (-24, 31, 806, 6, 3.4), (-12, 37, 807, 6, 3.4), (-1.5, 41, 808, 4.5, 2.6)], (0, 1, .1))
    pas("fizjo poprzeczny gleboki krocza.r", [(-24, 14, 815, 12, 2), (-17, 23, 815, 13, 2.8), (-12, 31, 813.5, 9, 2.6), (-3, 36, 811.5, 6, 2.2)], (0, 1, 0))
    # Zwieracz cewki, sciskacz cewki (od galezi kosci lonowych przed cewke) i zwieracz cewki i pochwy, ktory obejmuje obie.
    zwieracz_cewki(srodek=(0, 1.5, 819), h=8, ramiona=False); czesci = ["fizjo zwieracz cewki"]
    for q, s in ((1, 1), (2, -1)):
        pas(f"fizjo cewka {q}", [(s * -.4, -5.4, 815, 5, 2), (s * -6, -4.6, 814.5, 6, 2.2), (s * -12, -2, 813.8, 6, 2), (s * -19.5, 1.5, 813.5, 7, 1.2)], (0, .5, 1), 18, 12)
        pas(f"fizjo cewka {q + 2}", [(s * -11.5 * np.sin(k), 14 - 19 * np.cos(k), 812 - 1.5 * k / np.pi, 6, 2.2) for k in np.linspace(.03, np.pi - .03, 11)], (0, 0, 1), 34, 12); czesci += [f"fizjo cewka {q}", f"fizjo cewka {q + 2}"]
    bpy.data.objects[czesci[0]].name = "fizjo cewka 0"; czesci[0] = "fizjo cewka 0"; scalone("fizjo zwieracz cewki", czesci)

def pasy(kobieta=False):
    """Male miesnie krocza, podniebienia i jezyka. Ksztalt uproszczony: przebieg wedlug przyczepow."""
    if kobieta: krocze_zenskie()
    else: krocze_meskie()
    podniebienie(); zwieracz()

def krocze_meskie():
    pas("fizjo kulszowo-jamisty.r", [(-37, 21, 803, 5, 3), (-29, 5, 806, 10, 5), (-20, -10, 811, 9, 5), (-12, -24, 819, 6, 4), (-6, -34, 826, 3, 2)], (1, .3, -.6))
    pas("fizjo opuszkowo-gabczasty.r", [(-1.5, 41, 807, 3, 3), (-5, 30, 803, 8, 5), (-6.5, 12, 800, 11, 5), (-6, -6, 803, 10, 5), (-5, -20, 811, 6, 4), (-4, -28, 818, 3, 2)], (.5, 0, .85))
    pas("fizjo poprzeczny powierzchowny krocza.r", [(-34, 26, 805, 5, 3), (-24, 31, 806, 7, 4), (-12, 37, 807, 7, 4), (-1.5, 41, 808, 5, 3)], (0, 1, .1))
    pas("fizjo poprzeczny gleboki krocza.r", [(-24, 12, 815, 16, 2), (-15, 19, 815, 20, 3.5), (-7, 25.5, 814, 14, 3.5), (-1, 29, 812.5, 8, 2.5)], (0, 1, 0))

def podniebienie():
    pas("fizjo dzwigacz podniebienia.r", [(-24, 1, 1570, 4, 3), (-19, -8, 1563, 6, 5), (-11, -18, 1555, 6, 5), (-1, -23, 1549, 9, 3)], (0, 1, .3))
    pas("fizjo napinacz podniebienia.r", [(-27, -9, 1574, 10, 1.5), (-23, -19, 1564, 7, 2), (-17, -27, 1552, 3, 2), (-13, -28, 1549, 3, 2), (-7, -29, 1549, 8, 1.2), (-1, -29, 1549.5, 12, 1)], (0, 1, .2))
    pas("fizjo jezyczka.r", [(-1.2, -30, 1550, 2, 2), (-1.5, -21, 1547, 3, 2.5), (-1.3, -15, 1540, 3, 2.5), (-.8, -13, 1534, 1.5, 1.5)], (1, 0, 0))
    pas("fizjo podniebienno-jezykowy.r", [(-3, -26, 1548, 5, 2), (-12, -27, 1543, 4, 3), (-17, -31, 1533, 4, 3), (-16, -40, 1525, 6, 2)], (0, 1, .3))
    pas("fizjo trabkowo-gardlowy.r", [(-14.5, -17, 1564, 3, 2), (-15, -15, 1550, 4, 2), (-14.5, -13, 1535, 4, 2.5), (-14, -10, 1520, 4, 2.5), (-14, -7, 1508, 6, 1.5)], (.3, 1, 0))
    pas("fizjo rylcowo-jezykowy.r", [(-39, -2, 1550, 2, 2), (-33, -13, 1540, 5, 4), (-24, -28, 1529, 6, 4), (-17, -42, 1523, 8, 3), (-13, -58, 1520, 7, 2), (-9, -70, 1521, 3, 1.5)], (0, .3, 1))

def zwieracz(n=64, m=96):
    """Zwieracz zewnetrzny odbytu: zamkniety pierscien z trzech warstw, wyciagniety ku kosci guzicznej i srodkowi krocza."""
    srodek, os = np.array([0, 57, 811.]), np.array([0, .59, -.807])   # kanal odbytu biegnie w dol i do tylu
    bok, tyl = np.array([1., 0, 0]), np.array([0, .807, .59])
    # Przekroj sciany: zaokraglony prostokat o rowno rozlozonych punktach; h = wzdluz kanalu, x = na zewnatrz.
    t = np.linspace(0, 2 * np.pi, 4000); h, x = 1.5 + 12.5 * np.sign(np.sin(t)) * abs(np.sin(t)) ** .5, 3.1 * np.sign(np.cos(t)) * abs(np.cos(t)) ** .6
    d = np.r_[0, np.cumsum(np.hypot(np.diff(h), np.diff(x)))]; s = np.linspace(0, d[-1], m, endpoint=False); h, x = np.interp(s, d, h), np.interp(s, d, x)
    zew = np.clip(x / 3.1, 0, 1)
    x = x + zew * (.16 * np.cos(2 * np.pi * h / 1.9) - .9 * sum(np.exp(-((h - g) / 1.1) ** 2) for g in (-3.5, 6)))
    skala = 1 - .12 * np.clip((h - 5) / 9, 0, 1) ** 2 + .06 * np.clip((-3 - h) / 8, 0, 1)
    kat = np.arange(n) * 2 * np.pi / n; odl = lambda k: np.minimum(abs(kat - k), 2 * np.pi - abs(kat - k))[:, None]
    r = x + zew * (8 * np.exp(-(odl(0) / .33) ** 2 - ((h - 1) / 3.2) ** 2) + 5.5 * np.exp(-(odl(np.pi) / .33) ** 2 - ((h + 4) / 3.2) ** 2))
    v = srodek + os * h[None, :, None] + tyl * ((11.5 * skala + r) * np.cos(kat)[:, None])[..., None] + bok * ((9.3 * skala + r) * np.sin(kat)[:, None])[..., None]
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n), np.arange(m), indexing="ij")); a, b, c, e = i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j
    nowy("fizjo zwieracz odbytu", v.reshape(-1, 3) / 1000, np.concatenate([np.stack([a, c, b], 1), np.stack([a, e, c], 1)]))
    for w in bpy.data.objects["fizjo zwieracz odbytu"].data.polygons: w.use_smooth = True

def _drzewo(nazwa):
    v, t = geometria(nazwa); return BVHTree.FromPolygons(v.tolist(), t.tolist())

def miedzypoprzeczne():
    """Miesnie miedzypoprzeczne szyi: od spodu wyrostka poprzecznego do gornej powierzchni wyrostka nastepnego kregu."""
    # kreg: (wysokosc wyrostka, guzek przedni, guzek tylny), prawa strona, mm
    K = [("Atlas (C1)", 1540, (-38.5, 11.5), (-40.5, 16)), ("Axis (C2)", 1519, (-25, 11), (-25, 14)), ("Vertebra C3", 1505, (-26.5, 10.3), (-26.5, 20)), ("Vertebra C4", 1491.5, (-27, 11.3), (-26, 21)),
         ("Vertebra C5", 1476, (-23.5, 9.5), (-28.5, 16)), ("Vertebra C6", 1462, (-25, 10.5), (-28.5, 18)), ("Vertebra C7", 1455, None, (-34.5, 25.5)), ("Vertebra T1", 1446, None, (-36.5, 34.5))]
    drzewa = [_drzewo(k[0]) for k in K]; czesci = []
    def powierzchnia(i, xy, w_gore):
        for dx in np.arange(0, 6, .5):   # blizej kregoslupa, az promien trafi w wyrostek
            z = K[i][1] - 12 if w_gore else K[i][1] + 9
            p = drzewa[i].ray_cast(Vector(((xy[0] + dx) / 1000, xy[1] / 1000, z / 1000)), Vector((0, 0, 1 if w_gore else -1)), .02)[0]
            if p: return np.array(p) * 1000
        raise ValueError(("brak kosci", K[i][0], xy))
    for i in range(len(K) - 1):
        for j in (2, 3):
            if not (K[i][j] and K[i + 1][j]): continue
            a, b = powierzchnia(i, K[i][j], True), powierzchnia(i + 1, K[i + 1][j], False); n = f"fizjo miedzypoprzeczny szyi {i} {j}"
            k = (a - b) / np.linalg.norm(a - b) * 1.3
            pas(n, [(*(a + k), 5, 2.4), (*(a * .8 + b * .2), 6.5, 3.2), (*((a + b) / 2), 7, 3.6), (*(a * .2 + b * .8), 6.5, 3.2), (*(b - k), 5, 2.4)], (.45, 1, 0), 14, 12); czesci.append(n)
    scalone("fizjo miedzypoprzeczne szyi.r", czesci)

def scalone(nazwa, czesci):
    v, t = zlacz(czesci); nowy(nazwa, v, t)
    for n in czesci: bpy.data.objects.remove(bpy.data.objects[n])
    for w in bpy.data.objects[nazwa].data.polygons: w.use_smooth = True

def _na(drzewo, p, k, nad=0.0):
    """Punkt (mm) na powierzchni trafionej z `p` w kierunku `k`, odsuniety o `nad` mm z powrotem."""
    k = Vector(k).normalized(); t = drzewo.ray_cast(Vector(p) / 1000, k)[0]
    if t is None: raise ValueError(("nic na drodze", tuple(p)))
    return np.array(t - k * (nad / 1000)) * 1000

def tasmy(nazwa, lista, bok, pierscienie=26, boki=10):
    """Miesien z osobnych pasm, z ktorych kazde opisuja punkty jak w `pas`."""
    for i, p in enumerate(lista): pas(f"{nazwa} {i}", p, bok[i] if isinstance(bok, list) else bok, pierscienie, boki)
    scalone(nazwa, [f"{nazwa} {i}" for i in range(len(lista))])

def drobne():
    """Male miesnie, ktorych w modelu nie ma wcale: reki, ledzwi, kolana, klatki, ucha i jezyka oraz dzwigacz jadra. Sa zlozone z pasm poprowadzonych po powierzchni sasiednich struktur."""
    # Dloniowy krotki lezy tuz pod skora, na miesniach klebiku.
    X, Y, dY, dZ = (-259, -251, -243.5, -237, -232), (-42, -41, -40, -37, -31.5), (-.167, -.22, -.3, -.383, -.4), (0, -.6, -1.4, -2.2, -3)
    tasmy("fizjo dloniowy krotki.r", [[(x + s, y + a * h, 841 - h + b, w, g) for x, y, a, b, w, g in zip(X, Y, dY, dZ, (2.2, 4.3, 4.6, 4.2, 1.6), (.5, 1.4, 1.7, 1.4, .4))] for h, s in zip(np.arange(8) * 4.1, (0, 1.6, .3, 2, .8, 0, 1.8, .6))], (0, 0, 1))
    # Ledzwiowy mniejszy: krotki brzusiec i dlugie sciegno na przedniej powierzchni ledzwiowego wiekszego.
    pas("fizjo ledzwiowy mniejszy.r", [(-19.5, 4, 1143, 5, 2), (-20.5, 1.5, 1128, 9, 3.5), (-22.5, -.5, 1110, 11, 4.5), (-24.5, -5, 1090, 11, 4.5), (-27, -9, 1070, 9, 3.6), (-29, -13.6, 1050, 6.5, 2.4), (-31.5, -15.2, 1030, 4.5, 1.5), (-35, -16.6, 1010, 4, 1.2),
        (-39, -18.2, 990, 4, 1.2), (-43.2, -19.2, 970, 4, 1.2), (-46.3, -17.5, 950, 4, 1.2), (-48.3, -18.5, 930, 4.2, 1.2), (-49.8, -20.5, 910, 5, 1.2), (-49.8, -21.3, 893, 6.5, 1.1), (-48.8, -20, 879, 8, .8)], (1, -.1, 0), 64, 16)
    # Stawowy kolana: peczki miedzy trzonem kosci udowej a gorna czescia kaletki nadrzepkowej.
    udo = _drzewo("Femur.r")
    tasmy("fizjo stawowy kolana.r", [[(*_na(udo, (x, -100, g), (0, 1, 0), .4), 2.4, .8), (*_na(udo, (x + .15 * s, -100, g - 12), (0, 1, 0), 1.6), 5.4, 2.7), (*_na(udo, (x + .4 * s, -100, 527), (0, 1, 0), 2.6), 6.4, 3.3), (*_na(udo, (x + .65 * s, -100, 509), (0, 1, 0), 3.4), 5.8, 2.7),
        (*_na(udo, (x + .85 * s, -100, 494), (0, 1, 0), 3.8), 5.2, 1.6), (*_na(udo, (x + s, -100, d), (0, 1, 0), 3.6), 3.4, .6)] for x, g, d, s in ((-97.5, 556, 487, 2.5), (-91.8, 566, 483, .8), (-86, 562, 484, -.6), (-80.5, 551, 488, -2))], (1, 0, 0), 30, 14)
    # Podzebrowe: od wewnetrznej powierzchni zebra przy kacie, w dol i do srodka, na drugie zebro ponizej.
    zebra = [geometria(f"{n} rib.r")[0] * 1000 for n in "Sixth Seventh Eighth Ninth Tenth Eleventh Twelfth".split()]
    def wewn(i, x, nad, dz):
        v = zebra[i]; v = v[(abs(v[:, 0] - x) < 3) & (v[:, 1] > v[:, 1].max() - 75)]
        return x, v[:, 1].min() - nad, (v[:, 2].min() + v[:, 2].max()) / 2 + dz
    tasmy("fizjo podzebrowe.r", [[(*wewn(i, -73 + d, .3, -3), 2.6, .7), (*(np.add(wewn(i, -73 + d, 1.3, -3), wewn(i + 1, -61 + d, 1.9, 0)) / 2), 7, 2.2), (*wewn(i + 1, -61 + d, 1.9, 0), 7.8, 2.6), (*(np.add(wewn(i + 1, -61 + d, 1.9, 0), wewn(i + 2, -49 + d, 1.3, 3)) / 2), 7, 2.2), (*wewn(i + 2, -49 + d, .3, 3), 2.6, .7)] for i in range(5) for d in (-8, 0, 8)], (.9, 0, .42), 24)
    # Dzwigacz jadra: petle wlokien na powrozku nasiennym i jadrze. Worek ma os i promienie zalezne od wysokosci.
    H = np.array([724, 727, 731, 742, 756, 770, 800, 852.]); os = lambda z: (np.interp(z, (742, 790, 852), (-20.6, -22.3, -25)), np.interp(z, (742, 800, 852), (-56, -57.5, -57.5)))
    rx, ry = (lambda z, r=r: np.interp(z, H, r) for r in ((.5, 6, 9.6, 12.4, 10.8, 7.8, 6, 5), (.5, 6.4, 10.4, 13.3, 11.6, 7.4, 5.5, 4.6)))
    def petla(dno, od, do, n=17):
        """W dol po bocznej stronie, na dnie w poprzek i z powrotem w gore, do guzka lonowego. Krotkie petle maja ksztalt litery V, a dlugie obejmuja jadro."""
        p = []; g, q = np.interp(dno, (735, 800), (3, 1.7)), np.interp(dno, (735, 800), (2.2, 1.3))
        for t in np.linspace(0, 1, n):
            s = 2 * t - 1; u = abs(s); z = dno + (851 - dno) * u ** g; k = np.radians((od + do) / 2 + (do - od) / 2 * np.sign(s) * (1 - (1 - u) ** q)); (x, y), w = os(z), 2.6 - 1.2 * u ** 6
            p.append((x + rx(z) * np.cos(k), y + ry(z) * np.sin(k), z, w, 1.1))
        return p + [(-21.5, -51.5, 854, 1.2, .8)]
    petle = [petla(d, 180 + a, 360 - b) for d, a, b in ((836, 34, 30), (821, 12, 8), (806, 42, 24), (791, 2, 38), (776, 26, 4), (763, 52, 46), (751, 8, 20), (740, 38, 2), (731, 14, 34), (726, 60, 58))]
    petle += [petla(d, 180 - a, b) for d, a, b in ((829, 30, 34), (813, 6, 14), (798, 40, 4), (783, 18, 42), (769, 48, 22), (756, 4, 52), (745, 34, 10), (735, 58, 38), (727, 20, 26))]
    pion = [np.array([0, 0, 1.0])] * len(petle)
    for i, p in enumerate(petle): pas(f"fizjo petla {i}", p, pion[i], 60, 8)
    pas("fizjo petla gora", [(-52, -56.5, 884, 3, .6), (-44, -59, 874, 9, 2), (-36, -60.8, 863, 10, 2.4), (-29.8, -61, 851, 8, 2), (-28.6, -61, 840, 5.5, 1.5), (-28, -61.4, 826, 2.4, .6)], (.6, 0, .8), 30, 12)
    scalone("fizjo dzwigacz jadra.r", [f"fizjo petla {i}" for i in range(len(petle))] + ["fizjo petla gora"])
    # Uszne: wachlarz nad malzowina, pasma przed nia i za nia, na powiezi skroniowej i wyrostku sutkowatym.
    czepiec, skron, sut = _drzewo("Temporoparietalis muscle.r"), _drzewo("Temporalis muscle.r"), _drzewo("Temporal bone.r"); w_bok = (1, 0, 0)
    lista = [[(*_na(czepiec, (-140, y, 1650 - .012 * (y - 12) ** 2), w_bok, .5), 3.4, .5), (*_na(czepiec, (-140, 12 + (y - 12) * .9, 1642 - .009 * (y - 12) ** 2), w_bok, 1), 8, 1.2), (*_na(czepiec, (-140, 11 + (y - 12) * .7, 1628), w_bok, 1.5), 7, 1.7), (*_na(czepiec, (-140, 9.5 + (y - 12) * .45, 1612), w_bok, 2), 4.8, 1.7), (-80.3, 8.4 + (y - 12) * .24, 1600.5, 2.6, 1)] for y in (-15, -7.3, .4, 8.1, 15.8, 23.5, 31.2, 38.9)]
    lista += [[(*_na(skron, (-140, -34, z), w_bok, .6), 2.2, .5), (*_na(skron, (-140, -28, 1600 + (z - 1600) * .88), w_bok, 1.4), 5.4, 1.2), (*_na(skron, (-140, -18, 1599 + (z - 1600) * .6), w_bok, 3), 4.6, 1.6), (-72.5, -6.2, 1594.5 + (z - 1600) * .22, 2.4, .9)] for z in (1613, 1607, 1601, 1595)]
    lista += [[(*_na(sut, (-140, 41, z), w_bok, .3), 2.4, .7), (*_na(sut, (-140, 35, z + .3), w_bok, 1.6), 5.8, 2), (*_na(sut, (-140, 28, z + .5), w_bok, 3), 5.6, 2.4), (-72.6, 18.4, 1582 + (z - 1581) * .66, 2.8, 1)] for z in (1588, 1581, 1574)]
    tasmy("fizjo uszne.r", lista, [np.array([0, 1.0, 0])] * 8 + [np.array([0, .3, 1.0])] * 7, 24)
    # Ucho srodkowe: strzemiaczkowy od wyniosloci piramidowej do strzemiaczka, napinacz blony od trabki do mloteczka.
    pas("fizjo strzemiaczkowy.r", [(-46.6, 13.6, 1574.6, .9, .9), (-46.4, 12.6, 1576.6, 1.7, 1.6), (-46.1, 11.3, 1578.6, 1.7, 1.6), (-45.6, 9.6, 1579.9, 1, .9), (-45, 7.6, 1580.4, .45, .45), (-44.3, 5.7, 1580.4, .5, .5)], (1, 0, 0), 30, 12)
    pas("fizjo napinacz blony bebenkowej.r", [(-22, -5.2, 1583.2, .8, .7), (-25.5, -3.2, 1584.2, 2.2, 1.9), (-30.5, -1.6, 1585, 2.8, 2.3), (-36, -1.2, 1585.3, 2.4, 2), (-41, -.8, 1584.8, 1.3, 1.1), (-43.4, .4, 1583.8, .7, .7), (-45.4, 2.2, 1582.7, .6, .6), (-47.7, 3.8, 1582, .7, .7)], (0, 1, 0), 44, 12)
    # Wewnetrzne jezyka: podluzne pod grzbietem i na spodzie, miedzy nimi peczki poprzeczne i pionowe.
    J = _drzewo("Tongue"); gora = lambda x, y, d: _na(J, (x, y, 1600), (0, 0, -1), -d); dol = lambda x, y, d: _na(J, (x, y, 1450), (0, 0, 1), -d)
    tasmy("fizjo jezyk podluzny gorny.r", [[(*gora(x, y, 2), 2.7 * s, 2 * s) for y, s in zip(np.linspace(a, b, 9), (.4, .85, 1, 1, 1, 1, 1, .9, .4))] for x, a, b in ((-1.5, -75, -26.2), (-3.9, -74.5, -26.2), (-6.3, -73, -26.5), (-8.7, -70, -27.2), (-11.1, -66, -28.4), (-13.3, -60, -31))], (1, 0, 0), 34)
    pas("fizjo jezyk podluzny dolny.r", [(-10, -31, 1507, 3, 2.5), (-10.5, -42, 1512, 5, 4.4), (-10, -52, 1517.5, 5, 4.4), (-8.5, -62, 1521.5, 4.4, 4), (-6, -70, 1525, 3.4, 3), (-3.5, -75, 1527.6, 1.8, 1.6)], (1, 0, 0), 34, 14)
    boki_j = lambda y: np.interp(y, (-72, -70, -64, -58, -50, -40, -30), (-8.2, -9.6, -13, -14.6, -14.6, -13.4, -12.8))
    tasmy("fizjo jezyk poprzeczny.r", [[(*(gora(x, y, 4.9 + p) + [0, 0, -.8 * abs(x) / 13]), 1.7 * s, 1.5 * s) for x, s in zip(np.linspace(-.8, boki_j(y), 5), (.7, 1, 1, 1, .5))] for p in (0, 2.4, 4.8) for y in np.arange(-70.5 + (p == 2.4) * 1.55, -29, 3.1)], (0, 1, 0), 12, 8)
    tasmy("fizjo jezyk pionowy.r", [[(*(g + (d - g) * t), 1.5 * s, 1.3 * s) for t, s in ((0, .6), (.33, 1), (.67, 1), (1, .5))] for x, ys in ((-12, np.arange(-60.5, -34, 3.1)), (-9.4, np.arange(-66, -34, 3.1)), (-6.6, np.arange(-69, -34, 3.1))) for y in ys for g, d in [(gora(x, y, 3), np.maximum(dol(x, y, 1.4), gora(x, y, 19)))]], (0, 1, 0), 10, 8)

def latka(p):
    """Trojkatowanie zamknietej lamanej w przestrzeni o najmniejszym polu."""
    n = len(p); W, K = np.zeros((n, n)), np.zeros((n, n), int)
    for d in range(2, n):
        for i in range(n - d):
            j = i + d; k = np.arange(i + 1, j); w = W[i, k] + W[k, j] + np.linalg.norm(np.cross(p[k] - p[i], p[j] - p[i]), axis=1)
            K[i, j] = k[w.argmin()]; W[i, j] = w.min()
    stos, tr = [(0, n - 1)], []
    while stos:
        i, j = stos.pop()
        if j - i > 1: k = K[i, j]; tr.append((i, k, j)); stos += [(i, k), (k, j)]
    return tr

def malzowina():
    """Malzowina uszna zszyta z czesci modelu. Z tylu miedzy nimi jest luka, ktora trzeba zalatac."""
    import bmesh
    v, t = scal(*zlacz([n + ".r" for n in ("Helix", "Antihelix", "Crura of antihelix", "Anterior notch of auricle", "Apex of auricle", "Concha of auricle", "Lobule of auricle", "Cavity of concha", "Cymba conchae",
                                           "Eminentia conchae", "Eminentia scaphae", "Scapha", "Tragus", "Antitragus", "Auricular tubercle", "Triangular fossa", "Intertragic incisure")]))
    kr, ile = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1), axis=0, return_counts=True)
    brzeg = {}
    for a, b in kr[ile == 1].tolist(): brzeg.setdefault(a, []).append(b); brzeg.setdefault(b, []).append(a)
    styki = [k for k, s in brzeg.items() if len(s) == 4]; drogi = []   # dwa punkty, w ktorych brzeg dotyka sam siebie
    assert len(styki) == 2
    for n in brzeg[styki[0]]:
        d = [styki[0], n]
        while d[-1] not in styki: d.append(next(x for x in brzeg[d[-1]] if x != d[-2]))
        if d[-1] == styki[1]: drogi.append(d)
    petla = drogi[0] + drogi[1][-2:0:-1]; t = np.concatenate([t, np.array(petla)[latka(v[petla])]])
    nowy("fizjo malzowina.r", v, t); me = bpy.data.objects["fizjo malzowina.r"].data
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    for w in me.polygons: w.use_smooth = True

def zwieracz_cewki(n=64, m=72, srodek=(0, 12.6, 817.), h=9, ramiona=True):
    """Zwieracz zewnetrzny cewki moczowej: pierscien grubszy z przodu, z wloknami od galezi kosci lonowych."""
    wys = h; srodek, os = np.array(srodek), np.array([0, .31, .951]); przod, bok = np.array([0, -.951, .31]), np.array([1., 0, 0])
    t = np.linspace(0, 2 * np.pi, 4000); h, x = wys * np.sign(np.sin(t)) * abs(np.sin(t)) ** .5, np.sign(np.cos(t)) * abs(np.cos(t)) ** .6
    d = np.r_[0, np.cumsum(np.hypot(np.diff(h), 1.6 * np.diff(x)))]; s = np.linspace(0, d[-1], m, endpoint=False); h, x = np.interp(s, d, h), np.interp(s, d, x)
    kat = np.arange(n) * 2 * np.pi / n; gr = (1.15 + 1.25 * (1 + np.cos(kat)) / 2 + .55 * np.sin(kat) ** 2)[:, None]   # polowa grubosci sciany
    r = 3.5 + gr + x * gr + np.clip(x, 0, 1) * .15 * np.cos(2 * np.pi * h / 1.8)
    v = srodek + os * h[None, :, None] + przod * (r * np.cos(kat)[:, None])[..., None] + bok * (r * np.sin(kat)[:, None])[..., None]
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n), np.arange(m), indexing="ij")); a, b, c, e = i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j
    v = v.reshape(-1, 3); t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
    if (np.cross(v[t[:, 1]], v[t[:, 2]]) * v[t[:, 0]]).sum() < 0: t = t[:, ::-1]
    if not ramiona:
        nowy("fizjo zwieracz cewki", v / 1000, t); return
    nowy("fizjo cewka 0", v / 1000, t)
    for q, s in ((1, 1), (2, -1)): pas(f"fizjo cewka {q}", [(s * -5, 7.5, 811, 6, 2.4), (s * -10, 5, 811.5, 6, 2), (s * -15, 3, 812.5, 6.5, 1.8), (s * -19.5, 1.5, 813.5, 8, 1.2)], (0, 1, .1), 16, 12)
    scalone("fizjo zwieracz cewki", [f"fizjo cewka {q}" for q in range(3)])

def koscne():
    """Chrzastki na koncach zeber XI i XII, chrzastki klinowate krtani i trzecie zeby trzonowe, po obu stronach."""
    def lewa(n):
        v, t = geometria(n + ".r"); nowy(n + ".l", v * [-1, 1, 1], t[:, ::-1])
        for q in bpy.data.objects[n + ".l"].data.polygons: q.use_smooth = True
    for zebro, w, g in (("Eleventh", 9.5, 6), ("Twelfth", 7.5, 5)):
        v = geometria(f"{zebro} rib.r")[0] * 1000; d = np.linalg.norm(v - v[v[:, 2].argmin()], axis=1)
        kon, os = v[d < 8].mean(0), v[d < 8].mean(0) - v[(d > 14) & (d < 24)].mean(0); os /= np.linalg.norm(os)
        p = [(*(kon + os * x + [0, -.02 * x * x, .015 * x * x]), w * a, g * a) for x, a in ((-2, .9), (3, 1), (7, .85), (11, .6), (13.5, .3))]
        pas(f"Costal cartilage of {zebro.lower()} rib.r", p, np.array([0, 0, 1.0]) - os * os[2])
        lewa(f"Costal cartilage of {zebro.lower()} rib")
    pas("Cuneiform cartilage.r", [(-4.9, -8.2, 1484, 1.2, 1.2), (-5.2, -9.3, 1486.5, 1.8, 1.6), (-5.6, -10.6, 1489, 2, 1.7), (-6, -11.9, 1491.3, 1.2, 1.1)], (1, 0, 0), 12, 10); lewa("Cuneiform cartilage")
    for n in ("eleventh", "twelfth"):   # model nie ma wlasnych obiektow o tych nazwach
        assert f"Costal cartilage of {n} rib.r" in bpy.data.objects and f"Costal cartilage of {n} rib.r.001" not in bpy.data.objects
    for luk, dal, skala in (("Upper", .84, .84), ("Lower", .92, .88)):
        for s in (".r", ".l"):
            a = geometria(f"{luk} first molar tooth{s}")[0].mean(0); v, t = geometria(f"{luk} second molar tooth{s}"); b = v.mean(0)
            nowy(f"{luk} third molar tooth{s}", (v - b) * skala + b + (b - a) * dal, t)
            for q in bpy.data.objects[f"{luk} third molar tooth{s}"].data.polygons: q.use_smooth = True

def krzywa(nazwa, *galezie, grubosc=1.0):
    k = bpy.data.curves.new(nazwa, "CURVE"); k.dimensions = "3D"; k.bevel_depth = 0.0005
    for g in galezie:
        s = k.splines.new("BEZIER"); s.bezier_points.add(len(g) - 1)
        for p, w in zip(s.bezier_points, g): p.co = [x / 1000 for x in w]; p.handle_left_type = p.handle_right_type = "AUTO"; p.radius = grubosc
    o = bpy.data.objects.new(nazwa, k); bpy.context.scene.collection.objects.link(o)

def nerwy():
    C1, C2, C3, C4, C5 = (-25, 24, 1535), (-14, 24, 1527), (-14, 18, 1518), (-13, 16, 1504), (-13, 16, 1490)
    PK = (-45, 9, 1494)    # punkt nerwowy: srodek tylnego brzegu miesnia mostkowo-obojczykowo-sutkowego
    krzywa("fizjo przeponowy.r", [C3, (-26, 6, 1506), (-30, -6, 1488)], [C4, (-25, 5, 1496), (-30, -6, 1484)], [C5, (-26, 4, 1482), (-31, -7, 1473)],
           [(-30, -6, 1488), (-31, -8, 1470), (-34, -10, 1450), (-36, -12, 1432), (-32, -16, 1412), (-28, -22, 1390), (-30, -29, 1360), (-36, -34, 1325), (-41, -34, 1290), (-44, -30, 1266)],
           [(-44, -30, 1266), (-58, -38, 1264), (-76, -46, 1260), (-90, -58, 1250)], [(-44, -30, 1266), (-60, -20, 1264), (-80, -8, 1261), (-98, 2, 1250)], [(-44, -30, 1266), (-40, -48, 1262), (-38, -64, 1252)], grubosc=1.4)
    krzywa("fizjo splot szyjny.r", [C2, (-26, 14, 1520), (-34, 12, 1510), PK], [C3, (-26, 10, 1512), (-34, 10, 1504), PK], [C4, (-25, 8, 1500), (-34, 8, 1498), PK],
           [PK, (-52, 13, 1506), (-56, 24, 1530), (-61, 38, 1556), (-66, 52, 1585), (-66, 58, 1610)],                                       # potyliczny mniejszy
           [PK, (-52, 4, 1503), (-56, 4, 1522), (-60, 8, 1545), (-65, 10, 1565)], [(-56, 4, 1522), (-60, -6, 1538), (-62, -12, 1552)],        # uszny wielki
           [PK, (-49, -4, 1490), (-44, -18, 1486), (-36, -32, 1486), (-24, -42, 1492)], [(-44, -18, 1486), (-36, -30, 1474), (-22, -38, 1462)], # poprzeczny szyi
           [PK, (-50, 4, 1475), (-54, -4, 1450), (-56, -14, 1428)], [(-56, -14, 1428), (-44, -40, 1410), (-36, -58, 1392)],                    # nadobojczykowe
           [(-56, -14, 1428), (-76, -28, 1420), (-82, -50, 1398)], [(-54, -4, 1450), (-84, 8, 1434), (-118, 12, 1428), (-140, 14, 1412)], grubosc=1.2)
    krzywa("fizjo petla szyjna.r", [(-26, -6, 1545), (-30, -12, 1525), (-31, -16, 1500), (-30, -18, 1478), (-28, -19, 1464), (-31, -14, 1458), (-33, -8, 1470), (-32, 0, 1490), (-27, 10, 1508)],
           [(-30, -18, 1478), (-24, -26, 1484), (-18, -30, 1488)], [(-28, -19, 1464), (-22, -26, 1450), (-18, -28, 1432)], [(-28, -19, 1464), (-20, -22, 1440), (-15, -24, 1420)], [(-31, -14, 1458), (-40, -16, 1444), (-52, -10, 1430)])
    krzywa("fizjo podpotyliczny.r", [C1, (-20, 34, 1547), (-22, 41, 1548)], [(-22, 41, 1548), (-20, 47, 1540), (-19, 46, 1534)], [(-22, 41, 1548), (-30, 40, 1553)], [(-22, 41, 1548), (-15, 48, 1550), (-10, 52, 1553)], [(-22, 41, 1548), (-19, 48, 1547)])
    g = []
    for w in [(-14, 24, 1527), (-14, 18, 1518), (-13, 16, 1504), (-13, 16, 1490), (-17, 17, 1473), (-15, 23, 1458), (-14, 29, 1448), (-14, 35, 1435), (-14, 44, 1416), (-14, 55, 1397), (-12, 63, 1374), (-14, 69, 1348), (-14, 72, 1321), (-14, 73, 1290),
              (-13, 68, 1260), (-12, 64, 1232), (-15, 58, 1200), (-13, 50, 1169), (-14, 38, 1132), (-12, 29, 1101), (-14, 24, 1068), (-16, 22, 1036), (-18, 30, 1002), (-20, 46, 972)]:
        x, y, zz = w; r = (x - 8, y + 11, zz - 1); t = 1 if zz > 1130 else 1.35
        g += [[w, r], [r, (x - 4, y + 22 * t, zz - 5), (x + 3, y + 33 * t, zz - 10)], [r, (x - 16, y + 18 * t, zz - 7), (x - 26, y + 25 * t, zz - 16)]]
    krzywa("fizjo galezie tylne.r", *g)
    krzywa("fizjo potyliczny wiekszy.r", [(-22, 29, 1526), (-24, 44, 1522), (-17, 56, 1530), (-18, 68, 1550), (-26, 84, 1580), (-32, 90, 1612)], grubosc=1.2)
    krzywa("fizjo posladkowy dolny.r", [(-30, 33, 924), (-41, 43, 899), (-49, 51, 882), (-54, 57, 868)], [(-54, 57, 868), (-66, 62, 874), (-80, 60, 880), (-94, 52, 878)], [(-54, 57, 868), (-66, 64, 856), (-82, 60, 846), (-96, 48, 832)],
           [(-54, 57, 868), (-60, 64, 846), (-68, 64, 826), (-80, 56, 806)], [(-54, 57, 868), (-46, 68, 868), (-40, 76, 878)], grubosc=1.4)
    krzywa("fizjo zaslaniacz wewnetrzny.r", [(-30, 33, 924), (-42, 43, 893), (-47, 49, 874), (-45, 47, 860), (-38, 34, 852), (-32, 20, 848)], [(-47, 49, 874), (-54, 50, 868)])
    krzywa("fizjo posladkowy gorny.r", [(-117, 32, 931), (-128, 14, 933), (-135, -6, 930), (-136, -22, 918)])
    krzywa("fizjo podzebrowy.r", [(-14, 38, 1132), (-32, 48, 1122), (-60, 52, 1088), (-88, 36, 1048), (-112, 6, 1015), (-121, -30, 985), (-100, -72, 950), (-62, -86, 925), (-30, -84, 908), (-16, -74, 896)])
    krzywa("fizjo peczki.r", [(-111, 14, 1399), (-130, 9, 1378), (-148, 8, 1359), (-160, 9, 1338), (-175, 9, 1310)], [(-101, 10, 1399), (-120, 6, 1380), (-138, 6, 1360)], grubosc=1.6)
    p = [(-24, 49, 1133), (-23, 36, 1118), (-22, 12, 1100), (-21, -1, 1075), (-21, -5, 1048), (-21, -6, 1020), (-21, -4, 1000), (-21, -2, 986), (-21, 3, 972), (-21, 5, 960), (-20, 9, 950), (-19, 19, 940),
         (-18, 38, 928), (-17, 60, 916), (-13, 70, 904), (-7, 71, 890), (-2, 73, 880)]
    krzywa("fizjo pien ledzwiowy.r", p, *[[(x - 1.5, y, zz + 4), (x, y - .5, zz), (x - .5, y, zz - 4)] for x, y, zz in p[2:15:2]], grubosc=1.2)

def zaszyj(nazwa, zrodlo, srodek, pierscienie=8):
    """Kopia narzadu z zaszytym otworem, ktory lezy najblizej punktu `srodek` (mm). Latka przedluza krzywizne otoczenia (plytka cienkosprezysta)."""
    z = bpy.data.objects[zrodlo]; o = z.copy(); o.data = z.data.copy(); o.name = nazwa; bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    M = np.array(o.matrix_world); bm = bmesh.new(); bm.from_mesh(o.data); zb = {e for e in bm.edges if e.is_boundary}; petle = []
    while zb:
        k = list(zb.pop().verts)
        while n := [e for e in k[-1].link_edges if e in zb]: zb.discard(n[0]); k.append(n[0].other_vert(k[-1]))
        petle.append(k[:-1])
    xyz = lambda k: np.array([v.co[:] for v in k]); k = min(petle, key=lambda k: np.linalg.norm(M[:3, :3] @ xyz(k).mean(0) + M[:3, 3] - np.array(srodek) / 1000)); m = len(k)
    ot = set(k); [ot.update([e.other_vert(v) for v in list(ot) for e in v.link_edges]) for _ in range(3)]; Q = xyz(k); c = Q.mean(0); osie = np.linalg.svd(Q - c)[2]; skala = np.ptp(Q, 0).max()
    q = (xyz(ot) - c) @ osie.T / skala; fi = lambda a, b: (lambda d: d * np.log(d + 1e-12) / 2)(((a[:, None] - b[None]) ** 2).sum(2)); wiel = lambda a: np.hstack([np.ones((len(a), 1)), a]); n = len(q)
    A = np.zeros((n + 3, n + 3)); A[:n, :n] = fi(q[:, :2], q[:, :2]) + 1e-4 * np.eye(n); A[:n, n:] = wiel(q[:, :2]); A[n:, :n] = A[:n, n:].T; w = np.linalg.solve(A, np.r_[q[:, 2], 0, 0, 0]); uv = ((Q - c) @ osie.T / skala)[:, :2]
    nowe = lambda a: [bm.verts.new((c + r * skala @ osie).tolist()) for r in np.hstack([a, (fi(a, q[:, :2]) @ w[:n] + wiel(a) @ w[n:])[:, None]])]
    P = [k] + [nowe(uv * (1 - i / pierscienie)) for i in range(1, pierscienie)]; s = nowe(np.zeros((1, 2)))[0]
    for a, b in zip(P, P[1:]):
        for j in range(m): bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))
    for j in range(m): bm.faces.new((P[-1][j], P[-1][(j + 1) % m], s))
    for f in bm.faces: f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return nazwa

def narzady():
    """Poprawki narzadow wspolnych dla obu plci."""
    zaszyj("fizjo zoladek", "Stomach", (61, -81, 1153)); zatoka("fizjo zatoka szczekowa.r", (-27.5, -57, 1560), (13, 17, 17), ["Maxilla.r"])
    # W modelu zrodlowym migdalki sa za male i leza wewnatrz miesnia skrzydlowego. Miejsce migdalka jest miedzy lukiem podniebienno-jezykowym a sciana gardla.
    pas("fizjo migdalek.r", [(-17.4, -21.6, 1541.2, 4, 3), (-17.5, -21.9, 1539.6, 9.5, 6.5), (-17.5, -22.3, 1535.8, 14, 9.4), (-17.3, -22.8, 1531, 15.2, 10), (-16.9, -23.4, 1526.4, 13.4, 9), (-16.5, -24, 1522.4, 9, 6.4), (-16.3, -24.3, 1520.6, 4, 3)], (0, 1, 0), 60, 56)
    v, t = geometria("fizjo migdalek.r"); n = normalne(v, t); f = v * 1000; bpy.data.objects.remove(bpy.data.objects["fizjo migdalek.r"]); los = np.random.default_rng(4)
    d = .5 * np.sin(f[:, 0] * .9 + 1) * np.sin(f[:, 1] * .75) * np.sin(f[:, 2] * .7 + 2) + .18 * np.sin(f[:, 1] * 2.1) * np.sin(f[:, 2] * 1.9)   # guzkowata powierzchnia z ujsciami krypt
    for q in los.choice(np.flatnonzero(n[:, 0] > .3), 14, replace=False): d -= 1.1 * np.exp(-((f - f[q]) ** 2).sum(1) / .55)
    nowy("fizjo migdalek.r", v + n * d[:, None] / 1000, t)
    for q in bpy.data.objects["fizjo migdalek.r"].data.polygons: q.use_smooth = True
    # Zrenica jest otworem, przez ktory widac by bylo jasna soczewke. Wypelnia go ciemny krazek, schowany brzegiem w teczowce.
    f = geometria("Iris.r")[0] * 1000; s = f.mean(0); a, b, os_ = np.linalg.svd(f - s, full_matrices=False)[2]; os_ = os_ * -np.sign(os_[1]); k = np.linspace(0, 2 * np.pi, 48, endpoint=False)[:, None]; m = len(k)
    p = s + 1.75 * (np.cos(k) * a + np.sin(k) * b); j = np.arange(m); i = (j + 1) % m; srodek = np.full(m, m); t = np.stack([j, i, srodek], 1); z_przodu = np.cross(p[1] - p[0], s - p[0]) @ os_ > 0
    nowy("fizjo zrenica.r", np.concatenate([p + .3 * os_, [s + .3 * os_], p + .2 * os_, [s + .2 * os_]]) / 1000, np.concatenate([t if z_przodu else t[:, ::-1], (t[:, ::-1] if z_przodu else t) + m + 1]))

def zatoka(nazwa, srodek, osie, kosci, scianka=2.2):
    """Jama w litej kosci: elipsoida (mm) przycieta tak, zeby zostala scianka kosci."""
    v, t = zlacz(kosci); drzewo = BVHTree.FromPolygons(v.tolist(), t.tolist()); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); s = Vector(srodek) / 1000
    for x in bm.verts:
        d = x.co.normalized(); h = drzewo.ray_cast(s, d)[3]; r = 1 / np.linalg.norm(np.array(d) / osie); x.co = d * float(min(r, h * 1000 - scianka if h else r))
    for _ in range(18): bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.verts.index_update(); nowy(nazwa, (np.array([x.co for x in bm.verts]) + srodek) / 1000, np.array([[x.index for x in f.verts] for f in bm.faces])); bm.free()
    for w in bpy.data.objects[nazwa].data.polygons: w.use_smooth = True

def plachta(nazwa, p, grubosc=.9):
    """Cienka blona z siatki punktow p[i, j] (mm), zamknieta po obu stronach."""
    p = np.asarray(p, float); a, b, _ = p.shape; n = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    g = grubosc / 2 * np.minimum(1, .35 + np.minimum.outer(np.minimum(np.arange(a), np.arange(a)[::-1]), np.full(b, 9)).clip(0, 1) * np.minimum(np.arange(b), np.arange(b)[::-1]).clip(0, 1))[..., None]
    v = np.concatenate([(p + n * g).reshape(-1, 3), (p - n * g).reshape(-1, 3)]) / 1000; t = []; m = a * b
    for i in range(a - 1):
        for j in range(b - 1): q = i * b + j; t += [(q, q + b, q + b + 1), (q, q + b + 1, q + 1), (m + q, m + q + b + 1, m + q + b), (m + q, m + q + 1, m + q + b + 1)]
    brzeg = [j for j in range(b)] + [i * b + b - 1 for i in range(1, a)] + [(a - 1) * b + j for j in range(b - 2, -1, -1)] + [i * b for i in range(a - 2, 0, -1)]
    for q, r in zip(brzeg, brzeg[1:] + brzeg[:1]): t += [(q, r, m + r), (q, m + r, m + q)]
    nowy(nazwa, v, np.array(t))
    for w in bpy.data.objects[nazwa].data.polygons: w.use_smooth = True

def miedzy(dol, gora, ile=9, wypukla=0.0):
    """Siatka punktow miedzy dwiema krzywymi [(x, y, z)] w mm, podanymi dla x >= 0 i odbijanymi; wypukla = wygiecie do tylu w polowie wysokosci."""
    def krzywa(k): k = np.array(k, float); k = np.concatenate([k[:0:-1] * [-1, 1, 1], k]); s = np.linspace(0, len(k) - 1, 25); return np.stack([np.interp(s, np.arange(len(k)), k[:, i]) for i in range(3)], 1)
    a, b = krzywa(dol), krzywa(gora); u = np.linspace(0, 1, ile)[:, None, None]; return a * (1 - u) + b * u + np.array([0, 1, 0]) * wypukla * np.sin(u * np.pi)

def styk_kosci(a, b, mm, gdzie=lambda x, y, z: x < 1e9):
    """Punkty (mm) na obu kosciach, ktore leza blizej niz mm od drugiej kosci."""
    w = []; (va, ta), (vb, tb) = zlacz(a), zlacz(b)
    for (v, t), (q, s) in (((va, ta), (vb, tb)), ((vb, tb), (va, ta))):
        drzewo = BVHTree.FromPolygons(q.tolist(), s.tolist()); m = np.concatenate([v, v[t].mean(1), (v[t[:, 0]] + v[t[:, 1]]) / 2, (v[t[:, 1]] + v[t[:, 2]]) / 2]); m = m[gdzie(*(m * 1000).T)]
        w.append(m[[drzewo.find_nearest(Vector(x), mm / 1000)[0] is not None for x in m]])
    return np.concatenate(w) * 1000

def torebka(nazwa, stawy_, nad=1.2, bok=2.0):
    """Torebki stawowe: gladka otoczka punktow styku kosci (mm) kazdego stawu, odsunieta na zewnatrz o nad mm."""
    V, T, n = [], [], 0
    for p in stawy_:
        bm = bmesh.new(); [bm.verts.new(x) for x in p]; r = bmesh.ops.convex_hull(bm, input=bm.verts[:]); zb = {x for k in ("geom_interior", "geom_unused") for x in r[k] if isinstance(x, bmesh.types.BMVert)}
        bmesh.ops.delete(bm, geom=list(zb), context="VERTS")
        for _ in range(5):
            dl = [e for e in bm.edges if e.calc_length() > bok]
            if not dl: break
            bmesh.ops.subdivide_edges(bm, edges=dl, cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for _ in range(8): bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update(); bm.verts.index_update()
        V.append(np.array([x.co + x.normal * nad for x in bm.verts])); T.append(np.array([[x.index for x in f.verts] for f in bm.faces]) + n); n += len(V[-1]); bm.free()
    nowy(nazwa, np.concatenate(V) / 1000, np.concatenate(T))
    for w in bpy.data.objects[nazwa].data.polygons: w.use_smooth = True

def stawy():
    """Wiezadla, torebki i kaletka, ktorych model nie ma. Miejsca zmierzone na kosciach modelu, wymiary wedlug podrecznikow (mm)."""
    # Polaczenia glowy z kregoslupem. Zab obrotnika: czubek (0; 9; 1551), tylna sciana y = 15.
    pas("fizjo skrzydlowate.r", [(-2.4, 10, 1548.4, 5, 3.2), (-5.2, 10, 1550.6, 5.6, 3.3), (-7.8, 9.8, 1553.2, 6.2, 3.4), (-10.2, 9.6, 1555.8, 6.8, 3.6)], (0, 1, .3), 16, 12)
    pas("fizjo poprzeczne atlasu", [(x * q, y, 1545.2, w, 2.4) for q, lista in ((-1, ((11, 7), (9, 11), (6, 15))), (1, ((0, 17), (6, 15), (9, 11), (11, 7)))) for x, y in lista for w in [{0: 9.5, 6: 8, 9: 5.5, 11: 4.5}[x]]], (0, 0, 1), 40, 12)
    pas("fizjo pasma podluzne", [(0, 15.4, 1531.5, 5, 1), (0, 16.8, 1538, 3.6, 1.2), (0, 18.5, 1545, 4, 1.2), (0, 16.6, 1553, 3.2, 1.2), (0, 13.4, 1559.4, 3.6, 1.2), (0, 10.8, 1564.8, 4.6, 1.1), (0, 8.6, 1568.4, 5, .8)], (1, 0, 0), 34, 12)
    pas("fizjo szczytu zeba", [(0, 9.6, 1550.4, 2.6, 2.2), (0, 9.6, 1555.6, 2.2, 1.6), (0, 9, 1561.2, 3.2, 2)], (1, 0, 0), 14, 10)
    pas("fizjo blona pokrywajaca", [(0, 16, 1527, 13, 1), (0, 17.6, 1537, 14, 1), (0, 20.2, 1545, 16, 1), (0, 18.8, 1552.5, 19, 1), (0, 15.2, 1559.5, 22, 1), (0, 12, 1565.6, 25, 1), (0, 7.6, 1572.4, 24, 1), (0, 5, 1577, 19, .8)], (1, 0, 0), 36, 20)
    plachta("fizjo blona przednia", miedzy([(0, -1.6, 1547.2), (4.5, -.9, 1547.6), (8, .7, 1548.4), (12, 2.7, 1550)], [(0, -1.8, 1566), (5, -1.6, 1566.2), (9, -1, 1567.4), (11.5, 0, 1568.2)], wypukla=-.8))
    plachta("fizjo blona tylna", miedzy([(0, 41, 1543.4), (6, 40, 1543.3), (11, 36.8, 1543), (15, 31.5, 1543.6), (17.5, 27, 1546)], [(0, 48, 1555.6), (5, 46.4, 1555), (10, 42.6, 1553.4), (13.5, 37.5, 1553.6), (15.5, 32, 1554.6)], wypukla=1))
    glowa = ["Occipital bone"], ["Atlas (C1)"], ["Axis (C2)"]
    torebka("fizjo torebki szczytowe.r", [styk_kosci(glowa[0], glowa[1], 3.2, lambda x, y, z: (x < -6) & (y < 24)), styk_kosci(glowa[1], glowa[2], 3.2, lambda x, y, z: (x < -6) & (y < 26))])
    # Torebki stawow miedzykregowych: styk wyrostkow stawowych, czyli za tylna sciana trzonow.
    pl = geometria("Posterior longitudinal ligament")[0] * 1000; os_ = pl[np.argsort(pl[:, 2])]; kregi = _NR[1:]; w = []
    for a, b in zip(kregi, kregi[1:]):
        for mm in (2.6, 3.4, 4.4):
            p = styk_kosci([_KREG.get(a, f"Vertebra {a}")], [_KREG.get(b, f"Vertebra {b}")], mm, lambda x, y, z: (x < -4) & (y > np.interp(z, os_[:, 2], os_[:, 1]) + 1))
            for _ in range(3): p = p[np.linalg.norm(p - np.median(p, 0), axis=1) < 10]   # bez styku blaszek i lukow
            if len(p) > 150: break
        w.append(p)
    torebka("fizjo torebki miedzykregowe.r", w)
    # Wiezadla mostkowo-zebrowe promieniste: wachlarz od chrzastki zebra na przednia powierzchnie mostka.
    mostek = ["Manubrium of sternum", "Body of sternum", "Xiphoid process"]; chrz = [f"Costal cartilage of {o} rib.r" for o in "first second third fourth fifth sixth seventh".split()]
    v, t = zlacz(mostek + chrz); drzewo = BVHTree.FromPolygons(v.tolist(), t.tolist()); czesci = []
    for c in chrz:
        p = styk_kosci([c], mostek, 3).mean(0); ch = geometria(c)[0] * 1000; d = np.linalg.norm(ch - p, axis=1); q = ch[(d > 9) & (d < 18)].mean(0); k = (p - q)[[0, 2]]; k /= np.linalg.norm(k); n = np.array([-k[1], k[0]]); G = np.full((13, 13, 3), np.nan); xz = lambda i, r: p[[0, 2]] + k * (-9 + 23 * i / 12 * (1 - .42 * r ** 4) - 1.5 * r * r) + n * r * (4.5 + 7 * (i / 12) ** .8)
        for i in range(13):
            for j, r in enumerate(np.linspace(-1, 1, 13)):
                x, z = xz(i, r); tr = drzewo.ray_cast(Vector((min(x, -.5) / 1000, -.4, z / 1000)), Vector((0, 1, 0)))[0]
                if tr: G[i, j] = np.array(tr) * 1000 - [0, .7, 0]
        for os2 in (0, 1):   # punkty poza koscia: wysokosc najblizszego sasiada
            for i in range(13):
                for j in range(13):
                    if np.isnan(G[i, j, 0]):
                        m = [G[i + di, j + dj] for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)) if 0 <= i + di < 13 and 0 <= j + dj < 13 and not np.isnan(G[i + di, j + dj, 0])]
                        if m: x, z = xz(i, np.linspace(-1, 1, 13)[j]); G[i, j] = (x, np.mean(m, 0)[1], z)
        y = G[..., 1].copy()
        for _ in range(2): y[1:-1, 1:-1] = np.minimum(y[1:-1, 1:-1], (y[:-2, 1:-1] + y[2:, 1:-1] + y[1:-1, :-2] + y[1:-1, 2:]) / 4)
        G[..., 1] = y; plachta(c + " promieniste", G); czesci.append(c + " promieniste")
    scalone("fizjo mostkowo zebrowe.r", czesci)
    # Wiezadlo rzepki jest w modelu dolna czescia miesnia prostego uda.
    v, t = geometria("Rectus femoris muscle.r"); nowy("fizjo wiezadlo rzepki.r", v, t[(v[t][:, :, 2].max(1) < .436) & (v[t][:, :, 1].min(1) < .02)])
    me = bpy.data.objects["fizjo wiezadlo rzepki.r"].data
    for w in me.polygons: w.use_smooth = True
    me.vertices.foreach_set("co", (np.array([x.co for x in me.vertices]) + np.array([x.normal for x in me.vertices]) * 4e-4).astype(np.float32).ravel()); me.update()
    torebka("fizjo torebka skokowa.r", [styk_kosci(["Tibia.r", "Fibula.r"], ["Talus.r"], 3.6)], 1.6)
    torebka("fizjo torebka kciuka.r", [styk_kosci(["Trapezium bone.r"], ["First metacarpal bone.r"], 3)], 1.4)
    # Troczek zginaczy: od kosci grochowatej i haczyka kosci haczykowatej do guzkow kosci lodeczkowatej i czworobocznej wiekszej, przed pochewka zginaczy. Pas z modelu lezy blizej przedramienia.
    lok, prom = np.array([(-252, -34.2, 833), (-249, -35.8, 840), (-245.6, -37.4, 846), (-246, -37, 852), (-247.5, -36, 857)]), np.array([(-280, -34.8, 834), (-279.6, -35, 842), (-279, -34.4, 848), (-278.6, -28, 854), (-278.6, -26.6, 858)])
    u = np.linspace(0, 1, 21)[None, :, None]; p = lok[:, None] * (1 - u) + prom[:, None] * u; s = np.linspace(0, 4, 13); przod = np.array([-45.4, -44.4, -43.2, -41.6, -40])
    p[..., 1] += (przod[:, None] - p[:, 10:11, 1]) * np.sin(u[..., 0] * np.pi) ** .7; plachta("fizjo troczek zginaczy.r", np.stack([[np.interp(s, range(5), p[:, j, k]) for j in range(21)] for k in range(3)], 2).transpose(1, 0, 2), 1.4)
    pas("fizjo kaletka lokcia.r", [(-213.5, 60, 1103, 5, 1.2), (-213.5, 62, 1098, 13, 3), (-214.5, 62.2, 1092, 16, 3.4), (-215.5, 60.8, 1085, 15, 3.2), (-217, 58.8, 1079, 9, 2.2), (-217.5, 58.2, 1076, 3, 1)], (1, 0, 0), 24, 18)

def narzady_zenskie():
    """Narzady, ktorych nie ma w modelu meskim, w jego polozeniach (potem zmienia je zenski.py). Ksztalt i wymiary wedlug podrecznikow: macica nierodki ok. 7,5 cm, w przodozgieciu."""
    pas("fizjo macica", [(0, y, z, w, g) for y, z, w, g in ((31.5, 862.5, 15, 13), (29.5, 865.5, 24, 21), (26, 871, 26, 24), (20, 879.5, 25, 23), (13, 887, 22, 20), (4, 892, 30, 26), (-7, 895.5, 41, 33), (-17, 897.2, 50, 36), (-25, 898, 48, 33), (-30, 898.4, 36, 25), (-33, 898.6, 15, 10))], (1, 0, 0), 56, 40)
    krzywa_jajowodu = [(-20, -19, 900, 5, 5), (-29, -17, 903, 3.6, 3.6), (-39, -9, 905, 4.2, 4.2), (-49, 2, 905, 6.4, 6.4), (-57, 13, 901, 8, 8), (-58.5, 21, 894, 9.5, 9.5), (-56.5, 25.5, 888, 15, 15), (-55.8, 26.8, 886.3, 13, 13)]
    pas("fizjo jajowod 0", krzywa_jajowodu, (0, 0, 1), 44, 20); czesci = ["fizjo jajowod 0"]; sr, os = np.array([-55.8, 26.8, 886.3]), np.array([.32, .56, -.76]); os /= np.linalg.norm(os); a = np.cross(os, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(os, a)
    for i, k in enumerate(np.linspace(0, 2 * np.pi, 19)[:-1]):   # strzepki
        r = a * np.cos(k) + b * np.sin(k); st = np.cross(os, r); dl = 7 + 6 * ((i * 7) % 5) / 4; f = 1.4 * (-1) ** i; p = [sr + r * 5 - os * 2, sr + r * 7.6 + os * dl * .3, sr + r * 9.6 + os * dl * .62 + st * f, sr + r * 10.4 + os * dl * .85 + st * f * .4, sr + r * 10.6 + os * dl - st * f * .6]
        pas(f"fizjo jajowod {i + 1}", [(*p[0], 3.2, 1.8), (*p[1], 2.7, 1.5), (*p[2], 2.2, 1.2), (*p[3], 1.7, 1), (*p[4], .8, .6)], st, 12, 8); czesci.append(f"fizjo jajowod {i + 1}")
    scalone("fizjo jajowod.r", czesci)
    pas("fizjo jajnik.r", [(-49, 8.5, 897, 5, 4), (-49.7, 10.5, 896, 12, 9), (-50.7, 15, 893.5, 17, 12.5), (-51.7, 20.5, 890, 18, 13), (-52, 25.5, 886.5, 15, 11), (-51.8, 28.5, 884.4, 6, 5)], (0, .5, .87), 30, 26)
    v, t = geometria("fizjo jajnik.r"); n = normalne(v, t); f = v * 1000; bpy.data.objects.remove(bpy.data.objects["fizjo jajnik.r"])   # nierowna powierzchnia z pecherzykami
    nowy("fizjo jajnik.r", v + n * (.45 * np.sin(f[:, :1] * 1.1 + 1) * np.sin(f[:, 1:2] * .95) * np.sin(f[:, 2:] * 1.05) + .2 * np.sin(f[:, :1] * 2.3) * np.sin(f[:, 2:] * 2.1)) / 1000, t)
    for q in bpy.data.objects["fizjo jajnik.r"].data.polygons: q.use_smooth = True
    pas("fizjo pochwa", [(0, 12.5, 803, 13, 8), (0, 13.8, 806, 17, 9), (0, 16.5, 813, 21, 9), (0, 19.6, 823, 25, 9), (0, 23, 835, 28, 9.5), (0, 26.2, 848, 30, 11), (0, 28.8, 858, 33, 17), (0, 30, 865, 34, 24), (0, 30.4, 869.5, 30, 24), (0, 30.4, 871.5, 24, 20)], (1, 0, 0), 48, 36)
    krzywa("fizjo cewka moczowa", [(0, 1, 838), (0, .6, 828), (0, 1.3, 819), (0, -1.5, 810), (0, -4, 802)], grubosc=7)
    for s, k in ((-1, "r"), (1, "l")):   # naczynia jajnikowe: gorny odcinek jak jadrowe, dalej przez brzeg miednicy do jajnika
        dol = [(s * 60, 11, 940), (s * 62, 18, 917), (s * 59, 19, 904), (s * 54, 20, 896), (s * 52, 17, 893)]
        for baza, nazwa, gr in ((("Right testicular artery.r", "Left testicular artery")[s > 0], f"fizjo jajnikowa t {k}", 1.1), (("Right testicular vein", "Left testicular vein")[s > 0], f"fizjo jajnikowa z {k}", 1.8)):
            o = bpy.data.objects[baza]; p = [tuple(np.array(o.matrix_world @ q.co.to_3d()) * 1000) for q in max(o.data.splines, key=lambda x: len(x.bezier_points) or len(x.points)).bezier_points or max(o.data.splines, key=lambda x: len(x.points)).points]
            p = sorted([q for q in p if q[2] > 962], key=lambda q: -q[2]); krzywa(nazwa, p + [(x, y + (2.5 if "z" == nazwa[-3] else 0), z) for x, y, z in dol], grubosc=gr)
    piers()

def piers(nr=44, nk=240, platow=16):
    """Gruczol piersiowy jako preparat (bez skory i tluszczu): platy zbiegajace sie promieniscie do brodawki, z przewodami mlecznymi. Lezy na miesniu piersiowym wiekszym od II do VI zebra, z ogonem ku pasze; brodawka w IV przestrzeni miedzyzebrowej."""
    los = np.random.default_rng(3); C, N = np.array([-75, 0, 1281.]), np.array([-.20, -.979, -.03]); N /= np.linalg.norm(N); S = np.cross(N, [0, 0, 1.]); S /= np.linalg.norm(S); U = np.cross(S, N)
    if S[0] > 0: S = -S   # S = w bok, U = w gore
    if U[2] < 0: U = -U
    v, t = zlacz(MIESNIE["piersiowy_wiekszy"]["ob"] + MIESNIE["zebaty_przedni"]["ob"] + [n for i in range(1, 9) for n in KOSCI[f"zebro_{i}"]]); drzewo = BVHTree.FromPolygons(v.tolist(), t.tolist())
    kat = np.arange(nk) * 2 * np.pi / nk; sn, cs = np.sin(kat), np.cos(kat); ogon = np.exp(-(((kat - .72 + np.pi) % (2 * np.pi) - np.pi) / .36) ** 2); granice = np.sort((np.arange(platow) + los.uniform(-.2, .2, platow)) * 2 * np.pi / platow); granice = np.r_[granice, granice[0] + 2 * np.pi]
    kk = (kat - granice[0]) % (2 * np.pi) + granice[0]; i = np.clip(np.searchsorted(granice, kk, "right") - 1, 0, platow - 1); w = (kk - granice[i]) / (granice[i + 1] - granice[i]); rowek = 1 - np.sqrt(np.sin(np.pi * np.clip(w, 0, 1)))   # 1 = szczelina miedzy platami
    R = (1 / np.sqrt((cs / np.where(cs > 0, 50, 55)) ** 2 + (sn / np.where(sn > 0, 74, 50)) ** 2) + 24 * ogon) * (1 - .17 * rowek) * (1 + .05 * np.sin(kat * 5 + 1)); ro = np.linspace(0, 1, nr) ** .9; q = C + (ro[:, None] * R)[..., None] * (cs[None, :, None] * S + sn[None, :, None] * U)
    def grunt(p): h = drzewo.ray_cast(Vector((p + N * 260) / 1000), Vector((-N).tolist()), .5)[3]; return np.nan if h is None else 260 - h * 1000
    g = np.full((nr, nk), np.nan); g[::2, ::5] = [[grunt(p) for p in w_] for w_ in q[::2, ::5]]; x, y = ((q - C) @ S / 60, (q - C) @ U / 60); W = np.stack([x ** i * y ** j for i in range(5) for j in range(5 - i)], -1); ok = np.isfinite(g); wa = np.ones(ok.sum())
    for _ in range(12): z = W[ok] @ (wsp := np.linalg.lstsq(W[ok] * wa[:, None], g[ok] * wa, rcond=None)[0]); d = g[ok] - z; wa = np.where(d > 0, 1, np.where(d < -8, .02, .35))   # gladka sciana klatki piersiowej: szczeliny miedzy zebrami sie nie licza
    g = W @ wsp; g[0] = g[0].mean(); r = ro[:, None]; gora = np.clip(1 - r, 0, 1) ** 1.05 * (1 + .8 * r); dol = np.sqrt(np.clip(1 - r ** 2.3, 0, 1)); s = (1 + sn[None]) / 2; f = gora * s + dol * (1 - s); f = f * (1 - .5 * rowek[None] * np.clip((r - .2) / .35, 0, 1))
    ile = 260; k_ = los.uniform(0, 2 * np.pi, ile); zr = C + (np.sqrt(los.uniform(.05, 1, ile)) * np.interp(k_, kat, R))[:, None] * (np.cos(k_)[:, None] * S + np.sin(k_)[:, None] * U); d = np.sort(np.linalg.norm(q[:, :, None] - zr, axis=3), axis=2)
    guz = np.clip((d[..., 1] - d[..., 0]) / 5.5, 0, 1) ** .6 * 3.4 * np.clip((r * R - 16) / 8, 0, 1) * np.clip((1 - r) / .1, 0, 1); zew = q + (g + 1 + 33 * f + guz)[..., None] * N; spod = q + (g + .4)[..., None] * N
    def siatka(w): nk = w.shape[1]; a, b = (x.ravel() for x in np.meshgrid(np.arange(len(w) - 1), np.arange(nk), indexing="ij")); c = (b + 1) % nk; return np.concatenate([np.stack([a * nk + b, (a + 1) * nk + b, (a + 1) * nk + c], 1), np.stack([a * nk + b, (a + 1) * nk + c, a * nk + c], 1)])
    t1 = siatka(zew); v = np.vstack([zew.reshape(-1, 3), spod.reshape(-1, 3)]); m = nr * nk; k = (nr - 1) * nk + np.arange(nk); k2 = (nr - 1) * nk + (np.arange(nk) + 1) % nk
    nowy("fizjo gruczol piersiowy.r", *scal(v / 1000, np.concatenate([t1, t1[:, ::-1] + m, np.stack([k, k + m, k2 + m], 1), np.stack([k, k2 + m, k2], 1)])))
    r2 = np.linspace(0, 14, 28); i = r2[:, None] / R[None]; h = np.stack([np.interp(i[:, j], ro, (g + 1 + 33 * f)[:, j]) for j in range(nk)], 1); b = np.clip((5.4 - r2) / 1.6, 0, 1)[:, None]
    p = C + r2[:, None, None] * (cs[None, :, None] * S + sn[None, :, None] * U) + (h + .9 * np.clip((14 - r2) / 2, 0, 1)[:, None] + 7 * b * b * (3 - 2 * b) - .5)[..., None] * N; p = p[:, ::4]; nowy("fizjo brodawka.r", *scal(p.reshape(-1, 3) / 1000, siatka(p)))
    for n in ("fizjo gruczol piersiowy.r", "fizjo brodawka.r"):
        me = bpy.data.objects[n].data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    czesci = []
    for i in range(platow):   # przewody mleczne: od miazszu plata pod otoczke, tuz przed nia rozszerzone w zatoke
        j = int(np.argmin(np.abs((kat - (granice[i] + granice[i + 1]) / 2 + np.pi) % (2 * np.pi) - np.pi))); kon = min(.66, 46 / R[j]); pk = []
        for u, sz in ((kon, 1.1), (kon * .85, 1.8), (kon * .68, 2.1), (kon * .52, 2.6), (.5 * (kon * .52 + 13 / R[j]), 3.6), (13 / R[j], 2.4)):
            l = (j + int(3 * np.sin(u * 21 + i * 2))) % nk; pk.append((*(C + u * R[l] * (cs[l] * S + sn[l] * U) + (np.interp(u, ro, (g + 1 + 33 * f + guz)[:, l]) + .35 * sz - .4) * N), sz, sz))
        pas(f"fizjo przewod mleczny {i}", pk, np.cross(cs[j] * S + sn[j] * U, N), 26, 8); czesci.append(f"fizjo przewod mleczny {i}")
    scalone("fizjo przewody mleczne.r", czesci)

PAMIEC = os.environ.get("ANATOTEKA_PAMIEC")   # katalog na policzone pola, zeby nie liczyc ich przy kazdym uruchomieniu
KOD = open(__file__).read(); KOD = KOD[:KOD.index("# Przyczepy miesni konczyny gornej")] + KOD[KOD.index("def _uklad"):KOD.index("def pas(")]   # zmiana obliczen uniewaznia pamiec

def struktury(kobieta=False):
    """Tworzy wszystkie dorobione miesnie, kosci i nerwy."""
    brzusce(); pasy(kobieta); miedzypoprzeczne(); drobne(); kobieta or zwieracz_cewki(); malzowina(); koscne(); nerwy()

def przygotuj(tylko=None, kobieta=False):
    """Tworzy brakujace obiekty i dopisuje pola przyczepow do MIESNIE."""
    struktury(kobieta); kosci = {}; wszystkie = None
    for mid, k in MIESNIE.items():
        if tylko and mid not in tylko: continue
        lista = {p: k.get("s" + p) or STYKI.get(mid, {}).get(p, []) for p in "PK"}
        if not any(lista.values()): continue
        drzewa = {}
        for p, wpisy in lista.items():
            if not wpisy: continue
            nazwa = f"fizjo_{p}_{mid}"; zrodlo = p == "K" and k.get("dotyk") or k["ob"]
            plik = PAMIEC and os.path.join(PAMIEC, hashlib.md5((KOD + repr((nazwa, zrodlo, wpisy, BOK) + (("k3",) if kobieta and mid in ("krocza", "zwieracz_cewki") else ()))).encode()).hexdigest() + ".npz")
            if plik and os.path.exists(plik):
                d = np.load(plik); k[p] = k[p] + ([nowy(nazwa, d["v"], d["t"], d["n"])] if len(d["t"]) else []); continue
            if tuple(zrodlo) not in drzewa: v, t = zlacz(zrodlo); drzewa[tuple(zrodlo)] = BVHTree.FromPolygons(v.tolist(), t.tolist()), (v.min(0), v.max(0))
            drzewo, pudlo = drzewa[tuple(zrodlo)]
            V, T, N, n = [], [], [], 0
            for czesc, mm, war in wpisy:
                if czesc not in kosci: kosci[czesc] = zlacz(KOSCI.get(czesc) or (TLO[czesc][0] if czesc in TLO else [czesc]))
                if wszystkie is None: wszystkie = inne_kosci()
                l = styk(drzewo, pudlo, kosci[czesc], mm, war, (*wszystkie, czesc) if czesc in KOSCI else None)
                if l is None: continue
                V.append(l[0]); T.append(l[1] + n); N.append(l[2]); n += len(l[0])
            V, T, N = (np.concatenate(a) if a else np.zeros((0, 3)) for a in (V, T, N))
            if plik: np.savez(plik, v=V, t=T, n=N)
            if len(T): k[p] = k[p] + [nowy(nazwa, V, T, N)]
            else: print("DOROBIONE pusto", mid, p)
