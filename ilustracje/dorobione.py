"""Struktury, ktorych model Z-Anatomy nie ma albo ma niepelne. Dziala wewnatrz Blendera.

Pola przyczepow: fragment kosci lezacy najblizej miesnia (sP / sK w miesnie_ciala.py i STYKI nizej).
Miesnie: brakujace brzusce sa kopia jedynego, ktory jest w modelu, przeniesiona na sasiednie palce.
Nerwy: przebieg poprowadzony recznie wedlug sasiednich struktur modelu (polozenia w mm).
"""
import hashlib, os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from konfiguracja import KOSCI, MIESNIE, TLO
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

def pasy():
    """Male miesnie krocza, podniebienia i jezyka. Ksztalt uproszczony: przebieg wedlug przyczepow."""
    pas("fizjo kulszowo-jamisty.r", [(-37, 21, 803, 5, 3), (-29, 5, 806, 10, 5), (-20, -10, 811, 9, 5), (-12, -24, 819, 6, 4), (-6, -34, 826, 3, 2)], (1, .3, -.6))
    pas("fizjo opuszkowo-gabczasty.r", [(-1.5, 41, 807, 3, 3), (-5, 30, 803, 8, 5), (-6.5, 12, 800, 11, 5), (-6, -6, 803, 10, 5), (-5, -20, 811, 6, 4), (-4, -28, 818, 3, 2)], (.5, 0, .85))
    pas("fizjo poprzeczny powierzchowny krocza.r", [(-34, 26, 805, 5, 3), (-24, 31, 806, 7, 4), (-12, 37, 807, 7, 4), (-1.5, 41, 808, 5, 3)], (0, 1, .1))
    pas("fizjo poprzeczny gleboki krocza.r", [(-24, 12, 815, 16, 2), (-15, 19, 815, 20, 3.5), (-7, 25.5, 814, 14, 3.5), (-1, 29, 812.5, 8, 2.5)], (0, 1, 0))
    pas("fizjo dzwigacz podniebienia.r", [(-24, 1, 1570, 4, 3), (-19, -8, 1563, 6, 5), (-11, -18, 1555, 6, 5), (-1, -23, 1549, 9, 3)], (0, 1, .3))
    pas("fizjo napinacz podniebienia.r", [(-27, -9, 1574, 10, 1.5), (-23, -19, 1564, 7, 2), (-17, -27, 1552, 3, 2), (-13, -28, 1549, 3, 2), (-7, -29, 1549, 8, 1.2), (-1, -29, 1549.5, 12, 1)], (0, 1, .2))
    pas("fizjo jezyczka.r", [(-1.2, -30, 1550, 2, 2), (-1.5, -21, 1547, 3, 2.5), (-1.3, -15, 1540, 3, 2.5), (-.8, -13, 1534, 1.5, 1.5)], (1, 0, 0))
    pas("fizjo podniebienno-jezykowy.r", [(-3, -26, 1548, 5, 2), (-12, -27, 1543, 4, 3), (-17, -31, 1533, 4, 3), (-16, -40, 1525, 6, 2)], (0, 1, .3))
    pas("fizjo trabkowo-gardlowy.r", [(-14.5, -17, 1564, 3, 2), (-15, -15, 1550, 4, 2), (-14.5, -13, 1535, 4, 2.5), (-14, -10, 1520, 4, 2.5), (-14, -7, 1508, 6, 1.5)], (.3, 1, 0))
    pas("fizjo rylcowo-jezykowy.r", [(-39, -2, 1550, 2, 2), (-33, -13, 1540, 5, 4), (-24, -28, 1529, 6, 4), (-17, -42, 1523, 8, 3), (-13, -58, 1520, 7, 2), (-9, -70, 1521, 3, 1.5)], (0, .3, 1))
    zwieracz()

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

def zwieracz_cewki(n=64, m=72):
    """Zwieracz zewnetrzny cewki moczowej: pierscien grubszy z przodu, z wloknami od galezi kosci lonowych."""
    srodek, os = np.array([0, 12.6, 817.]), np.array([0, .31, .951]); przod, bok = np.array([0, -.951, .31]), np.array([1., 0, 0])
    t = np.linspace(0, 2 * np.pi, 4000); h, x = 9 * np.sign(np.sin(t)) * abs(np.sin(t)) ** .5, np.sign(np.cos(t)) * abs(np.cos(t)) ** .6
    d = np.r_[0, np.cumsum(np.hypot(np.diff(h), 1.6 * np.diff(x)))]; s = np.linspace(0, d[-1], m, endpoint=False); h, x = np.interp(s, d, h), np.interp(s, d, x)
    kat = np.arange(n) * 2 * np.pi / n; gr = (1.15 + 1.25 * (1 + np.cos(kat)) / 2 + .55 * np.sin(kat) ** 2)[:, None]   # polowa grubosci sciany
    r = 3.5 + gr + x * gr + np.clip(x, 0, 1) * .15 * np.cos(2 * np.pi * h / 1.8)
    v = srodek + os * h[None, :, None] + przod * (r * np.cos(kat)[:, None])[..., None] + bok * (r * np.sin(kat)[:, None])[..., None]
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n), np.arange(m), indexing="ij")); a, b, c, e = i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j
    v = v.reshape(-1, 3); t = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
    if (np.cross(v[t[:, 1]], v[t[:, 2]]) * v[t[:, 0]]).sum() < 0: t = t[:, ::-1]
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

PAMIEC = os.environ.get("ANATOTEKA_PAMIEC")   # katalog na policzone pola, zeby nie liczyc ich przy kazdym uruchomieniu
KOD = open(__file__).read(); KOD = KOD[:KOD.index("# Przyczepy miesni konczyny gornej")] + KOD[KOD.index("def _uklad"):KOD.index("def pas(")]   # zmiana obliczen uniewaznia pamiec

def struktury():
    """Tworzy wszystkie dorobione miesnie, kosci i nerwy."""
    brzusce(); pasy(); miedzypoprzeczne(); drobne(); zwieracz_cewki(); malzowina(); koscne(); nerwy()

def przygotuj(tylko=None):
    """Tworzy brakujace obiekty i dopisuje pola przyczepow do MIESNIE."""
    struktury(); kosci = {}; wszystkie = None
    for mid, k in MIESNIE.items():
        if tylko and mid not in tylko: continue
        lista = {p: k.get("s" + p) or STYKI.get(mid, {}).get(p, []) for p in "PK"}
        if not any(lista.values()): continue
        drzewa = {}
        for p, wpisy in lista.items():
            if not wpisy: continue
            nazwa = f"fizjo_{p}_{mid}"; zrodlo = p == "K" and k.get("dotyk") or k["ob"]
            plik = PAMIEC and os.path.join(PAMIEC, hashlib.md5((KOD + repr((nazwa, zrodlo, wpisy, BOK))).encode()).hexdigest() + ".npz")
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
