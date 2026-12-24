"""Czyta strony zapisane od razu we wszystkich jezykach (naczynia.py, narzady.py).

@id|lacina|dzial|...       poczatek strony; dalsze pola zaleza od rodzaju strony
pl|nazwa|pole|pole|...     to samo dla en, es, de i ru; pola z lista maja pozycje rozdzielone srednikiem
+czesc|lacina|pl|en|es|de|ru   nazwa czesci modelu 3D; sama "+czesc" ma nazwe i lacine strony
Strona bez czesci ma jedna, o tym samym id.
"""
JEZYKI = ("pl", "en", "es", "de", "ru")

def czytaj(tekst, pola):
    """[pola] to nazwy pol po nazwie strony; z gwiazdka sa listami."""
    strony = []
    for w in filter(None, map(str.strip, tekst.splitlines())):
        x = [y.strip() for y in w.lstrip("@+").split("|")]
        if w[0] == "@": strony.append(dict(id=x[0], lat=x[1], dzial=x[2], dalej=x[3:], jezyki={}, czesci=[]))
        elif w[0] == "+": strony[-1]["czesci"].append((x[0], x[1], x[2:]) if len(x) > 1 else (x[0], None, None))
        else:
            assert len(x) == len(pola) + 2, (strony[-1]["id"], x[0], len(x) - 2, "pol zamiast", len(pola))
            strony[-1]["jezyki"][x[0]] = [x[1]] + [[z.strip() for z in y.split(";") if z.strip()] if p[-1] == "*" else y for p, y in zip(pola, x[2:])]
    for s in strony:
        assert set(s["jezyki"]) == set(JEZYKI), s["id"]
        s["czesci"] = s["czesci"] or [(s["id"], None, None)]
        assert all(n is None or len(n) == len(JEZYKI) for _, _, n in s["czesci"]), s["id"]
        for i, p in enumerate(pola): assert len({len(j[i + 1]) for j in s["jezyki"].values()}) == 1 if p[-1] == "*" else True, (s["id"], p, "rozna liczba pozycji")
    assert len({s["id"] for s in strony}) == len(strony) and len({c[0] for s in strony for c in s["czesci"]}) == sum(len(s["czesci"]) for s in strony)
    return strony

def w_jezyku(strony, jezyk, pola, dodatki):
    """Strony w jednym jezyku, gotowe do zapisania w JSON; [dodatki] zwraca pola wspolne dla jezykow."""
    n = JEZYKI.index(jezyk)
    return [dict(id=s["id"], nazwa=s["jezyki"][jezyk][0], lat=s["lat"], dzial=s["dzial"], **{p.rstrip("*"): x for p, x in zip(pola, s["jezyki"][jezyk][1:])},
                 czesci=[dict(id=i, nazwa=nazwy[n] if nazwy else s["jezyki"][jezyk][0], lat=lat or s["lat"]) for i, lat, nazwy in s["czesci"]], **dodatki(s)) for s in strony]
