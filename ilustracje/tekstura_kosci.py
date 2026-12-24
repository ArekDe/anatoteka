#!/usr/bin/env python3
"""Tworzy bezszwowa teksture powierzchni kosci dla aplikacji i dla rysunkow (numpy, Pillow).

python3 tekstura_kosci.py KATALOG      zapisuje kosc.webp

Kafelek 1024 px to 32 mm kosci. Kanaly: R i G = nachylenie powierzchni (normalna), B = odcien, A = otworki naczyniowe.
Kazdy otworek ma wlasny prog w kanale A, wiec ta sama tekstura daje gladki trzon i dziurkowate nasady:
shader pokazuje tylko te otworki, ktorych prog przekracza 1 - gabczastosc (material_kosci.py).
"""
import sys
import numpy as np

N = 1024
los = np.random.default_rng(7)

def szum(potega, od, do, rozciag=1.0):
    """Szum bez szwow: widmo 1/f^potega miedzy czestotliwosciami od i do, rozciagniety w pionie."""
    fy, fx = np.meshgrid(np.fft.fftfreq(N) * N * rozciag, np.fft.fftfreq(N) * N, indexing="ij"); f = np.hypot(fx, fy); f[0, 0] = 1
    w = f ** -potega * (1 / (1 + (od / f) ** 6)) * (1 / (1 + (f / do) ** 6)); w[0, 0] = 0
    s = np.fft.ifft2(np.fft.fft2(los.standard_normal((N, N))) * w).real; return s / s.std()

def otworki(ile, r_mm, skupiska):
    """Eliptyczne otworki wydluzone wzdluz kosci: (glebokosc, pole progow). Bez pojedynczych duzych, bo zdradzalyby powtarzanie kafelka."""
    g = np.zeros((N, N)); p = np.zeros((N, N)); n = 0
    while n < ile:
        x, y = los.integers(0, N, 2)
        if skupiska[y, x] < los.normal(0, .9): continue
        r = r_mm * np.exp(min(los.normal(0, .42), .45)) / 32 * N; a = los.uniform(1.0, 2.6); kat = los.normal(0, .35); k = int(r * a * 1.7) + 2
        yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; u = (xx * np.cos(kat) + yy * np.sin(kat)) / r; v = (-xx * np.sin(kat) + yy * np.cos(kat)) / (r * a)
        d = np.hypot(u, v) + .08 * np.sin(2 * np.arctan2(v, u) + los.uniform(0, 6)) + .05 * np.sin(5 * np.arctan2(v, u) + los.uniform(0, 6)); prof = np.clip((1.35 - d) / .85, 0, 1); prof = prof * prof * (3 - 2 * prof)
        ix = np.ix_((y + yy[:, 0]) % N, (x + xx[0]) % N); prog = los.uniform(.12, 1)
        g[ix] = np.maximum(g[ix], prof); p[ix] = np.maximum(p[ix], prof * prog); n += 1
    return g, p

wlokna = szum(.7, 26, 330, 5.5)          # podluzne prazki istoty zbitej
ziarno = szum(.6, 90, 420)               # drobna chropowatosc
fale = szum(1.6, 4, 40)                  # lagodne nierownosci
plamy = szum(1.9, 1.2, 60) * .75 + szum(1.0, 20, 160, 2.2) * .35   # przebarwienia
skup = szum(1.7, 2, 24)
gl1, p1 = otworki(1900, .07, skup); gl2, p2 = otworki(170, .15, skup)
glebia, prog = np.maximum(gl1, gl2), np.maximum(p1, p2)
bruzdki = np.clip(1 - np.abs(szum(1.2, 6, 90, 3.0)) / .05, 0, 1) * np.clip(szum(1.6, 2, 10), 0, 1.5) / 1.5   # rzadkie wlosowate bruzdy
h = .42 * wlokna + .30 * ziarno + 1.5 * fale - 1.6 * bruzdki - 3.2 * glebia
dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
nx, ny = np.clip(-dx * .62, -.95, .95), np.clip(-dy * .62, -.95, .95)
odcien = np.clip(.5 + .155 * plamy + .035 * wlokna - .22 * bruzdki, 0, 1)

def bajt(x): return np.round(np.clip(x, 0, 1) * 255).astype(np.uint8)
obraz = np.dstack([bajt(nx * .5 + .5), bajt(ny * .5 + .5), bajt(odcien), bajt(prog)])
if __name__ == "__main__":
    from PIL import Image
    f = sys.argv[1] + "/kosc.webp"; Image.fromarray(obraz, "RGBA").save(f, lossless=False, quality=88, alpha_quality=90, method=6, exact=True)
    print("TEKSTURA", f, "odcien", round(float(odcien.mean()), 3), round(float(odcien.std()), 3), "otworki", round(float((prog > .5).mean()), 3))
