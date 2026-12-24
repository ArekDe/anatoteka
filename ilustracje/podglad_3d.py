#!/usr/bin/env python3
"""Rysuje na komputerze to, co rysuje aplikacja: prawdziwym shaderem z Renderer.kt (moderngl, numpy, Pillow).

python3 podglad_3d.py model.fz3d wynik.png "CZESCI" [widok=przod] [zoom=1] [rozmiar=900x1100] [xray=0]
CZESCI: np. "kosc:udowa miesien:naramienny tetnica:* zyla:*"; gwiazdka to wszystkie, a plus po nazwie dodaje lewa strone. Znak ~ przed typem daje przezroczystosc.
Torebki, blony i powiezie sa przezroczyste zawsze.
"""
import json, math, os, re, struct, sys
import numpy as np, moderngl
from PIL import Image
sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__)); APP = os.path.join(TU, "..", "app/src/main")
KT = open(os.path.join(APP, "java/io/github/arekde/anatoteka/three/Renderer.kt"), encoding="utf8").read()
VERTEX, FRAGMENT = (re.search(rf'const val {n} = """(.*?)"""', KT, re.S).group(1) for n in ("VERTEX", "FRAGMENT"))
BARWY = dict(kosc=(.80, .72, .56), chrzastka=(.58, .69, .75), zab=(.88, .86, .80), miesien=(.50, .040, .032), cialo=(.46, .05, .04), tlo=(.60, .63, .62), P=(.72, .015, .015), K=(.015, .11, .75), nerw=(.90, .46, .004),
             tetnica=(.62, .028, .022), zyla=(.05, .13, .46))
GRUPY = dict(kosc=0, staw=1, powiez=1)   # kolejnosc przezroczystych grup w Renderer.kt; reszta ma 2
KU_KAMERZE = dict(powiez=.0025, staw=.0015)   # tez jak w Renderer.kt
WIDOKI = dict(przod=(0, 4), bok=(90, 4), tyl=(180, 4), przysrodek=(270, 4), gora=(0, 70), dol=(0, -60), skos=(35, 12))

def wczytaj(plik):
    b = open(plik, "rb").read(); n, = struct.unpack("<I", b[4:8]); h = json.loads(b[8:8 + n]); o = 8 + n
    return h, np.frombuffer(b, np.uint8, h["wierzcholki"] * 12, o).reshape(-1, 12), np.frombuffer(b, "<u2", h["indeksy"], o + h["wierzcholki"] * 12)

def wybrane(h, opis):
    w = []
    for x in opis.split():
        typ, _, ident = x.lstrip("~").partition(":"); ids = {j for i in ident.split(",") for j in ([i[:-1], i[:-1] + ".l"] if i.endswith("+") else [i])}
        w += [(c, .14 if x[0] == "~" else .42 if c.get("przezroczyste") else 1) for c in h["czesci"] if c["typ"] == typ and (ident == "*" or c["id"] in ids)]
    return w

class Podglad:
    """Okno OpenGL bez ekranu. Trzyma siatki czesci, wiec kolejne obrazy tego samego modelu powstaja szybko."""
    def __init__(self, V, I, rozmiar=(900, 1100)):
        self.V, self.I, self.rozmiar, self.siatki = V, I, rozmiar, {}; self.ctx = ctx = moderngl.create_context(standalone=True, backend="egl")
        self.pr = ctx.program(vertex_shader=VERTEX, fragment_shader=FRAGMENT)
        im = Image.open(os.path.join(APP, "assets/model/kosc.webp")).convert("RGBA"); self.tx = tx = ctx.texture(im.size, 4, im.tobytes()); tx.build_mipmaps(); tx.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); tx.anisotropy = 4; tx.use(0); self.ustaw("uBone", 0)
        self.fbo = ctx.framebuffer([ctx.renderbuffer(rozmiar, 4, samples=4)], ctx.depth_renderbuffer(rozmiar, samples=4)); self.wy = ctx.simple_framebuffer(rozmiar, 4); ctx.depth_func = "<="
        ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA

    def ustaw(self, nazwa, wartosc):   # shader moze nie uzywac wszystkich
        if nazwa in self.pr: self.pr[nazwa] = wartosc

    def siatka(self, c):
        klucz = c["v0"], c["i0"], c.get("grubiej", 0), c.get("jasniej", 0)
        if klucz not in self.siatki:
            w = self.V[c["v0"]:c["v0"] + c["v"]]; n = w[:, 8:].copy().view(np.int8) / 127   # indeksy licza sie od pierwszego wierzcholka czesci
            q = w[:, :6].copy().view("<u2") / 65535 + n[:, :3] * c.get("grubiej", 0) / np.abs(c["roz"])
            cien = w[:, 6:8] / 255; cien[:, 0] += (1 - cien[:, 0]) * c.get("jasniej", 0)
            v = self.ctx.buffer(np.hstack([q, cien, n]).astype("f4").tobytes()); i = self.ctx.buffer(np.asarray(self.I[c["i0"]:c["i0"] + c["i"]], "<u2").tobytes())
            self.siatki[klucz] = self.ctx.vertex_array(self.pr, [(v, "3f 2f 4f", "aPos", "aShade", "aNormal")], index_buffer=i, index_element_size=2)
        return self.siatki[klucz]

    def czesc(self, c, alfa):
        kolor = c.get("kolor") or BARWY[c.get("tkanka", "kosc") if c["typ"] == "kosc" else c["typ"]]
        self.pr["uLo"], self.pr["uSize"], self.pr["uColor"] = tuple(c["lo"]), tuple(c["roz"]), (*kolor, alfa); self.ustaw("uMirror", bool(c.get("lewa")))
        self.ustaw("uLift", tuple(self.do_kamery * KU_KAMERZE.get(c["typ"], 0)))
        self.ustaw("uGloss", dict(kosc=.05, miesien=.22, cialo=.16, tlo=.2, nerw=.1, tetnica=.3, zyla=.25, staw=.2, powiez=.2, narzad=c.get("polysk", .25)).get(c["typ"], .05)); self.ustaw("uGrain", int(np.argmax(np.abs(c["roz"]))) if c["typ"] == "kosc" and c.get("tkanka", "kosc") == "kosc" else -1)
        self.siatka(c).render(moderngl.TRIANGLES)

    def rysuj(self, czesci, widok="przod", zoom=1.0, tlo=(1, 1, 1), kadr=None, przesun=(0, 0)):
        """czesci: [(czesc, alfa)]; klucze czesci: "grubiej" odsuwa jej powierzchnie o tyle metrow, "jasniej" (0..1) usuwa cien sasiadow. tlo=None daje obraz z przezroczystoscia (barwy pomnozone przez alfe)."""
        W, H = self.rozmiar; ctx, fbo = self.ctx, self.fbo
        lo, hi = kadr or zakres([c for c, _ in czesci])
        yaw, pitch = (math.radians(x) for x in (WIDOKI[widok] if isinstance(widok, str) else widok)); t = math.tan(math.radians(13)); e = hi - lo; szer = math.hypot(e[0], e[1])
        dist = (max(max(e[2], .04) / 2 / t, szer / 2 / (t * W / H)) * 1.18 + szer / 2) / zoom
        back = np.array([-math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)]); right = np.array([math.cos(yaw), -math.sin(yaw), 0]); up = np.cross(back, right)
        self.do_kamery = back; cel = (lo + hi) / 2 + right * przesun[0] + up * przesun[1]; oko = cel + back * dist; R = np.stack([right, up, back]); near, far = max(.02, dist - 1.4), dist + 1.6
        M = np.zeros((4, 4)); M[:3, :3] = R; M[:3, 3] = -R @ oko; M[3, 3] = 1; f = 1 / t
        P = np.array([[f * H / W, 0, 0, 0], [0, f, 0, 0], [0, 0, (far + near) / (near - far), 2 * far * near / (near - far)], [0, 0, -1, 0]])
        self.pr["uMvp"].write((P @ M).T.astype("f4").tobytes()); self.pr["uRot"].write(R.T.astype("f4").tobytes())
        fbo.color_mask, fbo.depth_mask = (True,) * 4, True; fbo.use(); ctx.clear(*(tlo or (0, 0, 0)), 1 if tlo else 0); ctx.enable_only(moderngl.DEPTH_TEST)
        pelne = [x for x in czesci if x[1] == 1]; [self.czesc(*x) for x in pelne]
        # Jak w aplikacji: przezroczyste kosci, stawy i reszta osobno, a w kazdej grupie najpierw sama glebia, zeby bylo widac tylko przednia powierzchnie. Maski dzialaja dopiero po use().
        grupy = [[x for x in czesci if x[1] < 1 and GRUPY.get(x[0]["typ"], 2) == g] for g in range(3)]
        for nr, duchy in enumerate(filter(None, grupy)):
            fbo.color_mask, fbo.depth_mask = (False,) * 4, True; fbo.use(); ctx.disable(moderngl.BLEND)
            if nr: fbo.clear(depth=1.0); [self.czesc(*x) for x in pelne]   # clear() z maska koloru czysci sama glebie
            [self.czesc(*x) for x in duchy]
            fbo.color_mask, fbo.depth_mask = (True,) * 4, False; fbo.use(); ctx.enable(moderngl.BLEND); [self.czesc(*x) for x in duchy]
        fbo.depth_mask = True
        ctx.copy_framebuffer(self.wy, fbo); im = Image.frombytes("RGBA", (W, H), self.wy.read(components=4)).transpose(Image.FLIP_TOP_BOTTOM); return im.convert("RGB") if tlo else im

def zakres(czesci):
    a = np.array([np.sort([c["lo"], np.add(c["lo"], c["roz"])], 0) for c in czesci]); return a[:, 0].min(0), a[:, 1].max(0)

if __name__ == "__main__":
    o = dict(x.split("=") for x in sys.argv[4:]); h, V, I = wczytaj(sys.argv[1])
    Podglad(V, I, tuple(map(int, o.get("rozmiar", "900x1100").split("x")))).rysuj(wybrane(h, sys.argv[3]), o.get("widok", "przod"), float(o.get("zoom", 1))).save(sys.argv[2])
