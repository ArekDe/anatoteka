"""Model zenski: gladkie przeksztalcenie modelu meskiego wedlug zmierzonych srednich roznic miedzy kobietami i mezczyznami.

zenski.npz zawiera punkty na kosciach (kp), ich przesuniecia (kd), grubosc miesni wzgledem kosci (kg) i wspolczynniki pola.
Skad sa liczby: README, rozdzial o modelu zenskim. Pole jest symetryczne, wiec lewa strona nadal jest odbiciem prawej.
"""
import os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
_watki = ThreadPoolExecutor(max(1, (os.cpu_count() or 2) - 2))
_d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "zenski.npz"))
_p, _c, _sr, _sk = _d["p"], _d["c"].astype(np.float64), _d["sr"], float(_d["sk"]); _p2 = (_p * _p).sum(1); _B = ((_d["kp"] + _d["kd"] - _sr) / _sk).astype(np.float32); _g = _d["kg"]
BRAK = {"dzwigacz_jadra"}; BRAK_TLA = {"jadro"}
CIENSZE = {"Psoas major muscle": 5, "Iliacus muscle": 5}   # miesien biodrowo-ledzwiowy rozni sie miedzy plciami bardziej niz sasiednie
OKO = ("Sclera", "Cornea", "Iris", "fizjo zrenica", "Lens", "Zonular fibres", "Retina", "Vitreous body", "Suspensory ligament of eyeball")
DZWIGACZ = ("Pubococcygeus muscle", "Pubo-analis muscle", "Iliococcygeus muscle")

def pole(v, miekkie=0, kawalek=3000):
    """Polozenia (metry) w modelu zenskim. miekkie = 1 dla miesni i nerwow, ktore dodatkowo przylegaja blizej kosci, bo miesnie kobiet sa ciensze (moze byc osobno dla kazdego punktu)."""
    miekkie = np.broadcast_to(np.asarray(miekkie, np.float32), len(v))
    v = np.asarray(v, float) * 1000; w = np.empty_like(v); n = len(_p); c = _c[:n].astype(np.float32); s2 = 2 * (12 / _sk) ** 2
    def licz(i):
        x = (v[i:i + kawalek] - _sr) / _sk; f = x.astype(np.float32); r2 = np.maximum((f * f).sum(1)[:, None] + _p2[None] - 2 * f @ _p.T, 0)
        y = x - np.sqrt(r2) @ c / _sk + (np.hstack([x, np.ones((len(x), 1))]) @ _c[n:] + [0, 0, float(_d["dz"])]) / _sk
        if miekkie[i:i + kawalek].any():   # srodek ciezkosci najblizszych punktow kosci po przeksztalceniu
            q = np.exp(-(r2 - r2.min(1, keepdims=True)) / s2); q /= q.sum(1, keepdims=True); b = q @ _B; y = b + (y - b) * (1 - miekkie[i:i + kawalek] * (1 - q @ _g))[:, None]
        w[i:i + kawalek] = y * _sk + _sr
    list(_watki.map(licz, range(0, len(v), kawalek)))
    return w / 1000

def _w_tulowiu(v):
    """1 w konczynach i szyi, 0 wewnatrz klatki piersiowej, brzucha i czaszki: narzady i naczynia tulowia nie sa sciagane do kosci."""
    x, z = np.abs(v[:, 0]) * 1000, v[:, 2] * 1000; p = lambda a, b, q: np.clip((q - a) / (b - a), 0, 1)
    return np.maximum(1 - p(870, 930, z) * p(1450, 1405, z) * p(150, 115, x), 0) * (1 - .8 * p(1540, 1575, z))

def _pecherz(v):
    """Bez gruczolu krokowego pecherz lezy nizej i bardziej z przodu, bo za nim jest pochwa z macica."""
    x, y, z = (v * 1000).T; w = np.clip((905 - z) / 25, 0, 1); return np.stack([x * (1 + .05 * w), y + w * (-40 + (y + 42) * .66 - y), z + w * (834 + (z - 830) * .86 - z)], 1) / 1000

def ksztalt(nazwa, rodzaj, v, t):
    """Siatka jednego obiektu w modelu zenskim: polozenia i trojkaty."""
    baza = nazwa.rsplit(".", 1)[0]
    if baza.startswith("Genital branch of genitofemoral"): t = t[(v[t][:, :, 2] > .838).any(1)]   # nie schodzi do moszny
    if baza in DZWIGACZ:   # rozwor moczowo-plciowy jest szerszy, bo przechodzi przez niego takze pochwa
        x, y = v[:, 0] * 1000, v[:, 1] * 1000; b = np.clip((y + 25) / 15, 0, 1) * np.clip((48 - y) / 15, 0, 1); v = v.copy(); v[:, 0] += np.sign(x) * 5 * np.exp(-(x / 18) ** 2) * b / 1000
    if baza in OKO:   # galka oczna zostaje kula o prawie tej samej wielkosci
        o = np.array([.03055 * np.sign(v[0, 0]), -.06331, 1.5907]); return pole(o[None]) + (v - o) * .985, t
    if baza in ("Urinary bladder", "Ureter"): v = _pecherz(v)
    if baza == "Jejunum":   # petle jelita ustepuja miejsca macicy
        x, y, z = (v * 1000).T; w = 26 * np.exp(-(x / 45) ** 2) * np.clip((940 - z) / 40, 0, 1); v = np.stack([x, y - .35 * w, z + .94 * w], 1) / 1000
    if baza in ("Sigmoid colon", "Free taenia", "Mesocolic taenia", "Omental taenia"):   # petla esicy lezy nad macica, a nie w niej
        x, y, z = (v * 1000).T; a = 27 * np.clip((50 - y) / 35, 0, 1) * np.exp(-(x / 32) ** 2); v = np.stack([x, y, z + a * np.clip((z - 850) / 24, 0, 1) * (1 - np.clip((z - 874) / 57, 0, 1))], 1) / 1000
    if baza == "Thyroid gland":   # u kobiet jest mniejsza o okolo jedna czwarta, a szyja maleje bardziej
        w = pole(v, .35 * _w_tulowiu(v)); return w.mean(0) + (w - w.mean(0)) * [1.04, 1, 1.18], t
    if rodzaj in ("tetnica", "zyla", "narzad"): return pole(v, 0 if nazwa.startswith(("fizjo gruczol", "fizjo brodawka", "fizjo przewod")) else _w_tulowiu(v)), t
    return pole(v, 0 if rodzaj in ("kosc", "P", "K", "staw") else CIENSZE.get(baza, 1)), t
