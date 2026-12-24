"""Czytanie fragmentow zdalnego archiwum ZIP przez zapytania o zakres bajtow."""
import io, requests, threading
URL = "https://zenodo.org/api/records/10047292/files/Totalsegmentator_dataset_v201.zip/content"
DBX = "https://www.dropbox.com/scl/fi/oq0fsz8oauory204g8o6f/Totalsegmentator_dataset_v201.zip?rlkey=afnl2ixhqca2ukkf1v9p6jz7p&dl=1"
_l = threading.local()
def sesja():
    if not hasattr(_l, "s"): _l.s = requests.Session(); _l.s.headers["User-Agent"] = "python-requests"
    return _l.s
def zakres(a, b, url=DBX, prob=10):
    import time
    for i in range(prob):
        u = (url, URL)[i % 2]   # na zmiane: kopia na Dropboksie i oryginal w Zenodo
        try:
            with sesja().get(u, headers={"Range": f"bytes={a}-{b}"}, timeout=60, stream=True) as r:
                if r.status_code == 206:
                    t = r.content
                    if len(t) == b - a + 1: return t
                if r.status_code == 429: time.sleep(20)
        except requests.RequestException: pass
        time.sleep(1 + i)
    raise RuntimeError(f"nie pobrano {a}-{b}")
class Plik(io.RawIOBase):
    def __init__(s, rozmiar, url=DBX, blok=4 << 20): s.n, s.p, s.url, s.blok, s.b = rozmiar, 0, url, blok, {}
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o if w == 0 else s.p + o if w == 1 else s.n + o; return s.p
    def readinto(s, buf):
        ile = min(len(buf), s.n - s.p); w = bytearray()
        while len(w) < ile:
            i = (s.p + len(w)) // s.blok; o = (s.p + len(w)) - i * s.blok
            if i not in s.b: s.b[i] = zakres(i * s.blok, min(s.n, (i + 1) * s.blok) - 1, s.url)
            w += s.b[i][o:o + ile - len(w)]
        buf[:ile] = bytes(w); s.p += ile; return ile
