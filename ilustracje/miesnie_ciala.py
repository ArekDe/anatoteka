"""Mapa miesni poza konczyna gorna: miesien w aplikacji -> obiekty modelu Z-Anatomy.

Zasady jak w konfiguracja.py. Dodatkowo sP / sK to przyczepy, ktorych model nie ma:
dorobione.py wyznacza je z miejsca styku miesnia z koscia. Wpis: (czesc szkieletu, mm od miesnia, warunek).
Warunek to wyrazenie w Pythonie od polozenia x, y, z w mm (prawa strona ma x < 0) i normalnej nx, ny, nz.
"""
def pola(n, *s): return [f"{n}.{x}r" for x in s]
def nr(n, ile, od=0): return pola(n, *([("o" if od else "e")] + [("o" if od else "e") + str(i) for i in range(1, ile + 1)]))
C, TH, L = [f"krag_c{i}" for i in range(1, 8)], [f"krag_th{i}" for i in range(1, 13)], [f"krag_l{i}" for i in range(1, 6)]
Z = [f"zebro_{i}" for i in range(1, 13)]
def styk(czesci, mm=2.0, war="1"): return [(c, mm, war) for c in czesci]
KRET, TRIC = ["Trochanteric insertion.er"], ["Triceps surae muscle.er"]
KOLCZ, POPRZ = "x > -9", "x < -14"     # wyrostki kolczyste i poprzeczne
ZEWN, WEWN = "(nx * x + ny * y > .1 * np.hypot(x, y))", "(nx * x + ny * y < 0)"   # powierzchnia zebra od zewnatrz i od wewnatrz klatki
KATY = dict(zip(Z[2:], (-65, -73, -81, -79, -84, -81, -76, -72, -65, -54)))   # srodek kata zebra (x w mm): przysrodkowo miesien sie zaczyna, bocznie konczy

# Guzki wyrostkow poprzecznych kregow szyjnych (mm): srodek tylnego oraz y, przed ktorym zaczyna sie przedni
GUZKI = dict(krag_c3=(-28, 11.9, 1506.6, 8.5), krag_c4=(-28.9, 12, 1491.1, 8.5), krag_c5=(-30.7, 15, 1476.4, 11.5), krag_c6=(-30.6, 17.2, 1463.2, 13.5), krag_c7=(-35.6, 26, 1455.5, 0))
def tylne(kregi, mm=15): return [(k, mm, f"(x < {x + 4:.1f}) & (abs(y - {y}) < 3) & (abs(z - {z}) < 3.5)") for k in kregi for x, y, z, _ in [GUZKI[k]]]
def przednie(kregi, mm, x=-14): return [(k, mm, f"(x < {x}) & (y < {GUZKI[k][3]})") for k in kregi]

# Kosci twarzy i kregi, ktore zaslaniaja miesnie lezace za nimi.
TWARZ = ["Mandible", "Hyoid bone", "Vomer", "Thyroid cartilage", "Cricoid cartilage", "Epiglottis"] + [n + s for n in ("Maxilla", "Palatine bone", "Zygomatic bone", "Nasal bone", "Lacrimal bone", "Inferior nasal concha bone", "Arytenoid cartilage", "Corniculate cartilage", "Cuneiform cartilage") for s in (".r", ".l")]

def buduj(m, twarz, KREGI_SZYI):
    M = {}; TWARZ_ = TWARZ + twarz   # razem z zebami i chrzastkami nosa
    def d(id, ob, P=(), K=(), kosci="udo", ujecia=("przod", "bok", "tyl"), warstwa=1, sP=(), sK=(), dotyk=(), kadr=(), **r):
        # dotyk = obiekty, ktorych zetkniecie z koscia wyznacza przyczep koncowy zamiast samego miesnia; kadr = co jeszcze ma sie zmiescic na rysunku
        M[id] = dict(m(ob, P, K, kosci=kosci, ujecia=list(ujecia), **r), warstwa=warstwa, sP=list(sP), sK=list(sK), dotyk=list(dotyk), kadr=list(kadr))
    PB, TB, PP, B = ("przod", "bok"), ("tyl", "bok"), ("przod", "przysrodek"), ("przod", "bok", "przysrodek")

    # ================= KONCZYNA DOLNA: biodro
    d("biodrowo_ledzwiowy", ["Iliacus muscle", "Psoas major"], ["Iliacus muscle.or"], ["Iliopsoas muscle.er"], "ledzwie", PB, 3, sP=styk(["krag_th12"] + L, 3, "x < -12"))
    d("posladkowy_wielki", ["Gluteus maximus muscle"], ["Gluteus maximus muscle.or"], ["Gluteus maximus muscle.er"], "biodro", TB, 1, sP=styk(["krzyzowa", "guziczna"], 4, "(x < -8) & (ny > -.2)"))
    d("posladkowy_sredni", ["Gluteus medius muscle"], ["Gluteus medius muscle.or"], ["Gluteus medius muscle.er"], "biodro", ("bok", "tyl"), 2)
    d("posladkowy_maly", ["Gluteus minimus muscle"], ["Gluteus minimus muscle.or"], [], "biodro", ("bok", "tyl"), 3, sK=styk(["udowa"], 3))
    d("naprezacz_powiezi", ["Tensor fasciae latae"], ["Tensor fasciae latae.or"], [], "udo", ("bok", "przod"), 1, sK=styk(["piszczelowa"], 1.5), dotyk=["Iliotibial tract.r"], kadr=["Iliotibial tract.r"])
    d("gruszkowaty", ["Piriformis muscle"], ["Piriformis muscle.or"], KRET, "biodro", ("tyl", "przod"), 3, lustro=["Piriformis muscle.or"])
    d("zaslaniacz_wewnetrzny", ["Obturator internus"], ["Obturator internus.or"], KRET, "biodro", ("tyl", "przysrodek"), 3)
    d("blizniacze", ["Superior gemellus muscle", "Inferior gemellus muscle"], ["Superior gemellus muscle.or", "Inferior gemellus muscle.or"], KRET, "biodro", ("tyl",), 3)
    d("czworoboczny_uda", ["Quadratus femoris muscle"], ["Quadratus femoris muscle.or"], ["Quadratus femoris muscle.er"], "biodro", ("tyl", "bok"), 3)
    d("zaslaniacz_zewnetrzny", ["Obturator externus"], ["Obturator externus.or"], [], "biodro", ("przod", "tyl"), 3, sK=styk(["udowa"], 3, "x < -108"))
    d("ledzwiowy_mniejszy", ["fizjo ledzwiowy mniejszy"], [], [], "ledzwie", PB, 3, sP=styk(["krag_th12", "krag_l1"], 2.5), sK=styk(["miedniczna"], 2.5))
    # udo
    d("krawiecki", ["Sartorius muscle"], ["Sartorius muscle.or"], ["Sartorius muscle.er"], "udo", ("przod", "przysrodek", "bok"), 1)
    d("czworoglowy_uda", ["Rectus femoris muscle", "Vastus lateralis muscle", "Vastus medialis muscle", "Vastus intermedius muscle"],
      ["Rectus femoris muscle.or", "Vastus lateralis muscle.or", "Vastus medialis muscle.or", "Vastus intermedius muscle.or"], ["Quadriceps femoris muscle.er", "Patellar ligament.er"], "udo", B, 1)
    d("stawowy_kolana", ["fizjo stawowy kolana"], [], [], "udo", PB, 3, sP=styk(["udowa"], 1.6, "z > 520"), najmniej=.19)
    d("grzebieniowy", ["Pectineus muscle"], ["Pectineus muscle.or"], [], "udo", PP, 2, sK=styk(["udowa"], 3))
    d("przywodziciel_dlugi", ["Adductor longus"], ["Adductor longus.or"], ["Adductor longus.er"], "udo", PP, 2)
    d("przywodziciel_krotki", ["Adductor brevis"], [], [], "udo", PP, 3, sP=styk(["miedniczna"], 3), sK=styk(["udowa"], 3))
    d("przywodziciel_wielki", ["Adductor magnus", "(Adductor minimus)"], ["Adductor magnus.or"], ["Adductor magnus.er"], "udo", ("tyl", "przysrodek", "przod"), 3)
    d("smukly", ["Gracilis muscle"], ["Gracilis muscle.or"], ["Gracilis muscle.er"], "udo", ("przysrodek", "przod"), 1)
    d("dwuglowy_uda", ["Long head of biceps femoris", "Short head of biceps femoris"], ["Long head of biceps femoris.or"], ["Biceps femoris muscle.er"], "udo", TB, 1, sP=styk(["udowa"], 2.5, "z > 480"))
    d("polsciegnisty", ["Semitendinosus muscle"], ["Semitendinosus muscle.or"], ["Semitendinosus muscle.er"], "udo", ("tyl", "przysrodek"), 1)
    d("polbloniasty", ["Semimembranosus muscle"], ["Semimembranosus muscle.or"], ["Semimembranosus muscle.er"], "udo", ("tyl", "przysrodek"), 2)
    # golen
    d("piszczelowy_przedni", ["Tibialis anterior muscle"], ["Tibialis anterior muscle.or"], ["Tibialis anterior muscle.er", "Tibialis anterior muscle.e1r"], "golen", B, 1)
    d("prostownik_dlugi_palcow", ["Extensor digitorum longus", "Tendon of extensor digitorum longus"], pola("Extensor digitorum longus", "o", "o1"), nr("Extensor digitorum longus", 4), "golen", PB, 1)
    d("prostownik_dlugi_palucha", ["Extensor hallucis longus"], ["Extensor hallucis longus.or"], [], "golen", PB, 2, sK=styk(["paliczek_stopy_1_dalszy"], 17, "(y > -115) & (nz > .2)"))
    d("strzalkowy_trzeci", ["Fibularis tertius muscle"], ["Fibularis tertius muscle.or"], ["Fibularis tertius muscle.er"], "golen", PB, 2)
    d("strzalkowy_dlugi", ["Fibularis longus muscle"], ["Fibularis longus muscle.or"], [], "golen", ("bok", "tyl", "podeszwa"), 1, sK=styk(["klinowata_1", "srodstopie_1"], 3))
    d("strzalkowy_krotki", ["Fibularis brevis muscle"], ["Fibularis brevis muscle.or"], ["Fibularis brevis muscle.er"], "golen", ("bok", "tyl"), 2)
    d("brzuchaty_lydki", ["Lateral head of gastrocnemius", "Medial head of gastrocnemius", "Calcaneal tendon"], ["Lateral head of gastrocnemius.or", "Medial head of gastrocnemius.or"], TRIC, "golen", ("tyl", "bok", "przysrodek"), 1)
    d("plaszczkowaty", ["Soleus muscle", "Calcaneal tendon"], pola("Soleus muscle", "o", "o1"), TRIC, "golen", ("tyl", "bok", "przysrodek"), 2)
    d("podeszwowy", ["Plantaris muscle"], ["Plantaris muscle.or"], [], "golen", ("tyl", "przysrodek"), 2, sK=styk(["pietowa"], 4))
    d("podkolanowy", ["Popliteus muscle"], ["Popliteus muscle.or"], ["Popliteus muscle.er"], "golen", ("tyl", "bok"), 3)
    d("piszczelowy_tylny", ["Tibialis posterior muscle"], ["Tibialis posterior muscle.or"], [], "golen", ("tyl", "przysrodek", "podeszwa"), 3,
      sK=styk(["lodkowata", "klinowata_1"], 3) + styk(["klinowata_2", "klinowata_3"], 2.5, "nz < 0") + styk([f"srodstopie_{i}" for i in (2, 3, 4)], 3.5, "nz < 0"))
    d("zginacz_dlugi_palcow", ["Flexor digitorum longus"], ["Flexor digitorum longus.or"], nr("Flexor digitorum longus", 3), "golen", ("tyl", "przysrodek", "podeszwa"), 3)
    d("zginacz_dlugi_palucha", ["Flexor hallucis longus"], ["Flexor hallucis longus.or"], ["Flexor hallucis longus.er"], "golen", ("tyl", "przysrodek", "podeszwa"), 3)
    # stopa
    EHB = "Extensor hallucis brevis.or"
    d("prostownik_krotki_palcow", ["Extensor digitorum brevis"], [EHB], nr("Extensor digitorum brevis", 2), "stopa", ("bok", "przod", "gora"), 2)
    d("prostownik_krotki_palucha", ["Extensor hallucis brevis"], [EHB], ["Extensor hallucis longus.er"], "stopa", ("bok", "przod", "gora"), 2)
    d("odwodziciel_palucha", ["Abductor hallucis"], ["Abductor hallucis.or"], ["Abductor hallucis.er"], "stopa", ("podeszwa", "przysrodek"), 1)
    d("zginacz_krotki_palucha", ["Lateral head of flexor hallucis brevis", "Medial head of flexor hallucis brevis"], ["Lateral head of flexor hallucis brevis.or"],
      ["Lateral head of flexor hallucis brevis.er", "Medial head of flexor hallucis brevis.er"], "stopa", ("podeszwa", "przysrodek"), 2, sP=styk(["szescienna"], 20, "nz < -.3") + styk(["klinowata_3"], 14, "nz < -.3"))
    d("przywodziciel_palucha", ["Oblique head of adductor hallucis", "Transverse head of adductor hallucis"], pola("Oblique head of adductor hallucis", "o", "o1") + pola("Transverse head of adductor hallucis", "e1", "e2", "e3"),
      ["Oblique head of adductor hallucis.er", "Transverse head of adductor hallucis.or"], "stopa", ("podeszwa",), 3, sK=styk(["paliczek_stopy_1_blizszy"], 10, "(nx < -.3) & (y > -90)") + styk(["trzeszczki_stopy"], 2.5))
    d("zginacz_krotki_palcow", ["Flexor digitorum brevis"], ["Flexor digitorum brevis.or"], nr("Flexor digitorum brevis", 2), "stopa", ("podeszwa", "przysrodek"), 1)
    d("czworoboczny_podeszwy", ["Quadratus plantae muscle"], [], [], "stopa", ("podeszwa", "przysrodek"), 2, sP=styk(["pietowa"], 2.5))
    d("glistowate_stopy", ["Lumbrical muscles of foot"] + [f"fizjo Lumbrical muscles of foot {i}" for i in (3, 4, 5)], [], [], "stopa", ("podeszwa",), 2, sK=styk([f"paliczek_stopy_{i}_blizszy" for i in (2, 3, 4, 5)], 3.5, "nx > .1"))
    d("odwodziciel_palca_malego_stopy", ["Abductor digiti minimi of foot"], [], ["Abductor digiti minimi of foot.er"], "stopa", ("podeszwa", "bok"), 1, sP=styk(["pietowa"], 3))
    d("zginacz_krotki_palca_malego_stopy", ["Flexor digiti minimi of foot", "(Opponens digiti minimi muscle of foot)"], [], ["Flexor digiti minimi of foot.er"], "stopa", ("podeszwa", "bok"), 2, sP=styk(["srodstopie_5"], 2.5, "y > -25"))
    d("miedzykostne_grzbietowe_stopy", ["Dorsal interossei muscles of foot"], [], [], "stopa", ("przod", "gora", "podeszwa"), 3,
      sP=styk([f"srodstopie_{i}" for i in range(1, 6)], 1.5), sK=styk([f"paliczek_stopy_{i}_blizszy" for i in (2, 3, 4)], 2.5))
    d("miedzykostne_podeszwowe", ["Plantar interossei muscles"], [], [], "stopa", ("podeszwa",), 3, sP=styk([f"srodstopie_{i}" for i in (3, 4, 5)], 2), sK=styk([f"paliczek_stopy_{i}_blizszy" for i in (3, 4, 5)], 3))

    # ================= TULOW: gleboki grzbiet
    T = ("tyl", "bok")
    d("zebaty_tylny_gorny", ["Serratus posterior superior muscle"], [], [], "os", T, 2, sP=styk(C[5:] + TH[:4], 4, KOLCZ), sK=styk(Z[1:5], 2.5, ZEWN))
    d("zebaty_tylny_dolny", ["Serratus posterior inferior muscle"], [], [], "os", T, 2, sP=styk(TH[10:] + L[:3], 4, KOLCZ), sK=styk(Z[8:], 2.5, ZEWN))
    d("platowaty_glowy", ["Splenius capitis muscle"], [], [], "os", T, 2, sP=styk(C[5:] + TH[:4], 4, KOLCZ), sK=styk(["skroniowa", "potyliczna"], 3))
    d("platowaty_szyi", ["Splenius colli muscle"], [], pola("Splenius colli muscle", "e", "e1"), "os", T, 2, sP=styk(TH[1:7], 4, KOLCZ), sK=styk(C[:2], 2.5, "x < -18") + tylne(C[2:3]))
    d("biodrowo_zebrowy", ["Iliocostalis lumborum muscle", "Iliocostalis thoracis muscle", "Iliocostalis colli muscle"], ["Erector spinae.or"], ["Iliocostalis colli muscle.er"], "os", T, 2, okno=dict(P=(880, 1010), K=(1100, 1330)),
      sP=styk(["krzyzowa"], 2.5, "(x < -4) & (ny > 0)") + [(z, 2, f"{ZEWN} & (x > {x})") for z, x in KATY.items()],
      sK=styk(Z[:2], 2, ZEWN) + [(z, 2, f"{ZEWN} & (x < {x})") for z, x in KATY.items()] + tylne(C[3:6]))
    d("najdluzszy", ["Longissimus thoracis muscle", "Longissimus colli muscle", "Longissimus capitis muscle"], ["Erector spinae.or"], nr("Longissimus thoracis muscle", 26), "os", T, 2, okno=dict(P=(880, 1100), K=(1230, 1440)),
      sP=styk(["krzyzowa"], 2.5, "(x < -3) & (ny > 0)") + styk(L, 2.5, KOLCZ) + [(k, 3, f"(x < -14) & (x > {x})") for k, x in zip(TH, (-37, -35, -31.8, -33, -35))] + styk(C[3:], 3, "(x < -14) & (y > 22)"),
      sK=styk(["skroniowa"], 3) + styk(["krag_c2"], 2, "x < -20") + tylne(C[2:6]))
    d("kolcowy", ["Spinalis thoracis muscle", "Spinalis colli muscle"], [], [], "os", T, 3, sP=styk(TH[9:] + L[:2] + ["krag_c7", "krag_th1"], 2.5, KOLCZ), sK=styk(TH[1:8] + C[1:4], 2.5, KOLCZ), okno=(1100, 1400))
    d("polkolcowy", ["Semispinalis thoracis muscle", "Semispinalis colli muscle", "Spinalis capitis muscle"], [], ["Spinalis capitis muscle.er"], "os", T, 3, sP=styk(TH + C[3:], 2, POPRZ), sK=styk(TH[:5] + C[2:7], 2, KOLCZ) + styk(["krag_c2"], 9, "(x > -7) & (y > 40)"), okno=(1330, 1580))
    d("wielodzielny", ["Multifidus lumborum muscle", "Multifidus thoracis muscle", "Multifidus colli muscle"], [], [], "os", T, 3, okno=dict(P=(900, 1100), K=(960, 1130)),
      sP=styk(["krzyzowa"], 110, "(ny > .3) & (x < -5) & (x > -20) & (z > 905) & (z < 968)") + styk(L + TH + C[3:], 2, POPRZ), sK=styk(L + TH + C[1:], 2, KOLCZ))
    d("skrecajace", ["Rotatores"], [], [], "os", T, 3, sP=styk(L + TH + C, 1.5, POPRZ), sK=styk(L + TH + C, 1.5, KOLCZ), okno=(1000, 1130))
    d("miedzykolcowe", ["Interspinales lumborum muscles", "Interspinales thoracis muscles", "Interspinales colli muscles"], [], [], "os", T, 3, sP=styk(L + TH + C[1:], 2, "nz < 0"), sK=styk(L + TH + C[1:], 2, "nz >= 0"), okno=(1000, 1130))
    d("miedzypoprzeczne", ["Dorsal parts of lateral intertransversarii lumborum muscles", "Ventral parts of lateral intertransversarii lumborum muscles", "fizjo miedzypoprzeczne szyi"], [], [], "os", ("tyl", "przod"), 3,
      sP=styk(L + C + ["krag_th1"], 2, "nz < 0"), sK=styk(L + C + ["krag_th1"], 2, "nz >= 0"), okno=(1000, 1130))
    d("dzwigacze_zeber", ["Levatores longi costarum", "Levatores breves costarum"], [], nr("Levatores longi costarum", 10), "os", T, 3, sP=styk(C[6:] + TH[:11], 2, POPRZ), okno=(1200, 1400))
    # podpotyliczne
    d("prosty_tylny_wiekszy_glowy", ["Rectus posterior major capitis muscle"], ["Rectus posterior major capitis muscle.er"], ["Rectus posterior major capitis muscle.or"], "szyja", T, 3, lustro=pola("Rectus posterior major capitis muscle", "e", "o"), zbl=["tyl_dol"])
    d("prosty_tylny_mniejszy_glowy", ["Rectus posterior minor capitis muscle"], ["Rectus posterior minor capitis muscle.er"], ["Rectus posterior minor capitis muscle.or"], "szyja", T, 3, lustro=pola("Rectus posterior minor capitis muscle", "e", "o"), zbl=["tyl_dol"])
    d("skosny_gorny_glowy", ["Obliquus superior capitis muscle"], [], ["Obliquus superior capitis muscle.or"], "szyja", T, 3, sP=styk(["krag_c1"], 3), zbl=["tyl_dol"])
    d("skosny_dolny_glowy", ["Obliquus inferior capitis muscle"], ["Obliquus inferior capitis muscle.er"], ["Obliquus inferior capitis muscle.or"], "szyja", T, 3)
    # klatka i brzuch
    d("miedzyzebrowe_zewnetrzne", ["External intercostal muscles"], [], [], "brzuch", ("przod", "bok", "tyl"), 2, sP=styk(Z[:11], 1.5, "nz < -.2"), sK=styk(Z[1:], 1.5, "nz > .2"))
    d("miedzyzebrowe_wewnetrzne", ["Internal intercostal muscles", "Innermost intercostal muscles"], [], [], "brzuch", ("przod", "bok", "tyl"), 3, sP=styk(Z[1:], 1.5, "nz > .2"), sK=styk(Z[:11], 1.5, "nz < -.2"))
    d("podzebrowe", ["fizjo podzebrowe"], [], [], "brzuch", ("przod",), 3, sP=styk(Z[5:6], 7, "x < -62") + styk(Z[6:10], 3.5, "x < -62"), sK=styk(Z[7:], 4, "x > -58"),
      bez=["Manubrium of sternum", "Body of sternum", "Xiphoid process"] + [f"Costal cartilage of {o} rib{s}" for o in "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth".split() for s in (".r", ".l")] + [f"{o} rib{s}" for o in "First Second Third Fourth".split() for s in (".r", ".l")])
    d("poprzeczny_klatki", ["Transversus thoracis muscle"], pola("Transversus thoracis muscle", "o", "o1"), [], "brzuch", ("wnetrze", "przod"), 3, sK=styk(["chrzastki_zebrowe"], 2.5, "(x < -30) & " + WEWN))
    d("przepona", ["Diaphragm"], nr("Diaphragm", 5, 1), [], "brzuch", ("przod", "bok", "z_dolu"), 3, sP=styk(["mostek_wyrostek"], 2.5, "ny > 0"))
    d("prosty_brzucha", ["Rectus abdominis muscle"], [], ["Rectus abdominis muscle.or"], "brzuch", PB, 1, sP=styk(["miedniczna"], 4), sK=styk(["mostek_wyrostek"], 2.5, "(ny < 0) & (x < 1)"), ujK="przod")
    d("piramidowy", ["Pyramidalis muscle"], [], [], "brzuch", ("przod",), 2, sP=styk(["miedniczna"], 4), sK=styk(["kresa_biala"], 5))
    d("skosny_zewnetrzny_brzucha", ["External abdominal oblique muscle"], pola("External abdominal oblique muscle", "o", "o1", "o2", "o3"), pola("External abdominal oblique muscle", "o4", "o5"), "brzuch", ("przod", "bok", "tyl"), 1,
      sP=[(z, 2, f"{ZEWN} & (nz < .1) & (y > {y})") for z, y in zip(Z[8:], (-10, 0, 12, 30))])   # dalej do przodu miesien tylko przylega do zeber
    d("skosny_wewnetrzny_brzucha", ["Internal abdominal oblique muscle"], ["Internal abdominal oblique muscle.o3r"], pola("Internal abdominal oblique muscle", "o", "o1", "o2", "o4"), "brzuch", ("przod", "bok", "tyl"), 2)
    d("poprzeczny_brzucha", ["Transversus abdominis muscle"], ["Transversus abdominis muscle.or"], [], "brzuch", ("przod", "bok", "tyl"), 3, sP=styk(["chrzastki_zebrowe"], 2.5, WEWN) + styk(["chrzastki_zebrowe"], 2.5, WEWN + " & (y > -12)"), sK=styk(["miedniczna"], 4, "x > -45") + styk(["kresa_biala"], 5))
    d("dzwigacz_jadra", ["fizjo dzwigacz jadra"], [], [], "miednica", PB, 2, sK=styk(["miedniczna"], 2))
    d("czworoboczny_ledzwi", ["Quadratus lumborum muscle"], [], [], "brzuch", ("tyl", "przod"), 3, sP=styk(["miedniczna"], 4), sK=styk(["zebro_12"], 3) + styk(L[:4], 3))
    # dno miednicy
    d("dzwigacz_odbytu", ["Pubococcygeus muscle", "Iliococcygeus muscle", "Pubo-analis muscle"], ["Levator ani.or"], [], "miednica", ("z_gory", "z_dolu", "przod"), 3, sK=styk(["guziczna"], 4))
    d("guziczny", ["Coccygeus muscle"], [], [], "miednica", ("tyl", "przysrodek"), 3, sP=styk(["miedniczna"], 3), sK=styk(["guziczna", "krzyzowa"], 3))
    d("zwieracz_odbytu", ["fizjo zwieracz odbytu"], [], [], "miednica", ("z_dolu", "tyl"), 2)
    d("zwieracz_cewki", ["fizjo zwieracz cewki"], [], [], "miednica", ("z_dolu", "z_gory"), 3, sP=styk(["miedniczna", "Hip bone.l"], 1.5))
    d("krocza", ["fizjo kulszowo-jamisty", "fizjo opuszkowo-gabczasty", "fizjo poprzeczny powierzchowny krocza", "fizjo poprzeczny gleboki krocza"], [], [], "miednica", ("z_dolu", "przysrodek"), 2, sP=styk(["miedniczna"], 1.5))

    # ================= SZYJA
    d("szeroki_szyi", ["Platysma"], [], [], "szyja", PB, 1, sK=styk(["zuchwa"], 3, "(nz < .15) & (z < 1504 + .42 * (y + 82))"))   # tylko wzdluz dolnego brzegu
    d("mostkowo_obojczykowo_sutkowy", ["Sternocleidomastoid muscle"], pola("Sternocleidomastoid muscle", "o", "o1"), ["Sternocleidomastoid muscle.er"], "szyja", ("bok", "przod", "tyl"), 1)
    ps = "Scalenus anterior muscle"; pm = "Scalenus medius muscle"
    d("pochyly_przedni", [ps], pola(ps, "e", "e1", "e2"), [ps + ".or"], "szyja", PB, 3, lustro=pola(ps, "e", "e1", "e2"))
    d("pochyly_srodkowy", [pm], pola(pm, "e", "e1"), [pm + ".or"], "szyja", ("bok", "przod"), 3, lustro=pola(pm, "e", "e1"), sP=styk(C[1:2], 2.5, "x < -18") + tylne(C[2:]))
    d("pochyly_tylny", ["Scalenus posterior muscle"], [], [], "szyja", ("bok", "tyl"), 3, sP=tylne(C[4:]), sK=styk(["zebro_2"], 3))
    # Czesc pionowa: trzony C5-Th3 -> C2-C4; skosna gorna: wyrostki poprzeczne C3-C5 -> C1; skosna dolna: trzony Th1-Th3 -> wyrostki poprzeczne C5-C6.
    d("dlugi_szyi", ["Longus colli muscle"], [], [], "szyja", PB, 3, bez=TWARZ_,
      sP=przednie(C[2:4], 2, -13) + styk(C[4:5], 2, "(x > -13) | (z > 1481.8)") + styk(C[5:6], 2, "x > -14.5") + styk(C[6:] + TH[:3], 2),
      sK=styk(C[:1], 2) + styk(C[1:2], 2, "(x > -7) & (z < 1530)") + styk(C[2:4], 2, "x > -11") + styk(C[4:5], 2, "(x < -13) & (z < 1481.8)") + styk(C[5:6], 2, "x < -14.5"))
    d("dlugi_glowy", ["Longus capitis muscle"], [], ["Longus capitis muscle.or"], "szyja", PB, 3, sP=przednie(C[2:3], 8) + przednie(C[3:6], 2.5), bez=TWARZ_)
    d("prosty_przedni_glowy", ["Rectus anterior capitis muscle"], ["Rectus anterior capitis muscle.er"], ["Rectus anterior capitis muscle.or"], "szyja", PB, 3, lustro=pola("Rectus anterior capitis muscle", "e", "o"), bez=TWARZ_)
    d("prosty_boczny_glowy", ["Rectus lateralis capitis muscle"], [], ["Rectus lateralis capitis muscle.or"], "szyja", PB, 3, lustro=["Rectus lateralis capitis muscle.or"], sP=styk(["krag_c1"], 3), bez=TWARZ_, zbl=["tyl_dol", "dol"])
    d("dwubrzuscowy", ["Anterior belly of digastric muscle", "Intermediate tendon of digastric muscle", "Posterior belly of digastric muscle"], ["Anterior belly of digastric muscle.er"], [], "szyja", ("bok", "przod"), 2, sP=styk(["skroniowa"], 3), sK=styk(["gnykowa"], 4))
    d("rylcowo_gnykowy", ["Stylohyoid muscle"], [], [], "szyja", ("bok", "tyl"), 2, sP=styk(["skroniowa"], 3), sK=styk(["gnykowa"], 3, "(abs(x + 13) < 4) & (z < 1501.5)"))
    d("zuchwowo_gnykowy", ["Mylohyoid muscle"], ["Mylohyoid muscle.or"], [], "szyja", ("dol", "bok"), 2, sK=styk(["gnykowa"], 3), zbl=["wnetrze_bok", "dol"])
    d("brodkowo_gnykowy", ["Geniohyoid muscle"], ["Geniohyoid muscle.or"], ["Geniohyoid muscle.er"], "szyja", ("dol", "bok"), 3, sP=styk(["zuchwa"], 5), sK=styk(["gnykowa"], 3), zbl=["wnetrze_bok", "dol", "wnetrze"], bezP=KREGI_SZYI + ["Hyoid bone"])
    d("mostkowo_gnykowy", ["Sternohyoid muscle"], ["Sternohyoid muscle.or"], ["Sternohyoid muscle.er"], "szyja", PB, 2)
    d("mostkowo_tarczowy", ["Sternothyroid muscle"], [], [], "szyja", PB, 3, sP=styk(["mostek_rekojesc", "chrzastki_zebrowe"], 4), sK=styk(["chrz_tarczowata"], 2.5, "nx < -.2"))
    d("tarczowo_gnykowy", ["Thyrohyoid muscle"], ["Thyrohyoid muscle.er"], ["Thyrohyoid muscle.or"], "szyja", PB, 3, sK=styk(["gnykowa"], 2.5))
    d("lopatkowo_gnykowy", ["Omohyoid muscle"], ["Omohyoid muscle.or"], ["Omohyoid muscle.er"], "szyja", ("przod", "bok"), 2)
    # Zwieracz gorny konczy sie w modelu przy blaszce bocznej, a przyczepia do haczyka skrzydlowego i dolnej czesci blaszki przysrodkowej.
    d("zwieracze_gardla", ["Superior pharyngeal constrictor", "Middle pharyngeal constrictor", "Inferior pharyngeal constrictor"], [], [], "szyja", ("tyl", "bok"), 3, bez=KREGI_SZYI,
      sP=styk(["klinowa"], 16, "(x > -20) & (x < -8) & (y > -34) & (z < 1557)") + styk(["zuchwa", "gnykowa"], 2.5) + styk(["chrz_tarczowata"], 2.5, "(nx < -.1) & (z < 1489)") + styk(["chrz_pierscieniowata"], 2.5, "(nx < 0) & (x < -6)"))
    d("dzwigacze_gardla", ["Stylopharyngeus muscle", "Palatopharyngeus muscle", "fizjo trabkowo-gardlowy"], [], [], "szyja", ("tyl", "bok"), 3, bez=KREGI_SZYI, zbl=["tyl_dol"],
      sP=styk(["skroniowa"], 3) + styk(["podniebienna"], 40, "(x > -14) & (x < -1) & (nz < .3) & (z < 1553) & (y > -41.5 + .5 * (x + 3))"), sK=styk(["chrz_tarczowata"], 2.5, "y > -4.5"))
    d("pierscienno_tarczowy", ["Straight part of cricothyroid muscle", "Oblique part of cricothyroid muscle"], [], [], "krtan", PB, 3, sP=styk(["chrz_pierscieniowata"], 2, "nx * x + ny * (y + 8) > 0"), sK=styk(["chrz_tarczowata"], 2))
    # Poczatki: tylna powierzchnia chrzastki pierscieniowatej, gorny brzeg jej luku i kat chrzastki tarczowatej od wewnatrz.
    d("wewnetrzne_krtani", ["Posterior crico-arytenoid muscle", "Lateral crico-arytenoid muscle", "Transverse arytenoid muscle", "Ary-epiglottic part of oblique arytenoid muscle", "External part of thyro-arytenoid muscle", "Thyro-epiglottic part of thyro-arytenoid muscle"],
      [], [], "krtan", ("tyl", "bok"), 3, bez=["Thyroid cartilage"], zP=["Thyroid cartilage"], ujP="tyl_gora",
      sP=styk(["chrz_pierscieniowata"], 11, "(ny > .3) & (y > -7) & (x > -9) & (x < -1) & (z > 1460) & (z < 1471.5)") + styk(["chrz_pierscieniowata"], 1.5, "(x < -7) & (nz > .1)") + styk(["chrz_tarczowata"], 2, "(x < 0) & (ny > 0)"), sK=styk(["chrz_nalewkowate"], 1.5) + styk(["naglosnia"], 2.5))
    # ================= GLOWA
    G = ("przod", "bok")
    d("zwacz", ["Superficial part of masseter", "Deep part of masseter"], pola("Masseter", "o", "o1"), ["Masseter.er"], "glowa", ("bok", "przod"), 1)
    d("skroniowy", ["Temporalis muscle"], pola("Temporalis muscle", "o1", "o2", "o3", "o4"), ["Temporalis muscle.er"], "glowa", ("bok", "przod"), 2)
    d("skrzydlowy_boczny", ["Superior head of lateral pterygoid muscle", "Inferior head of lateral pterygoid muscle"], [], [], "glowa", ("bok",), 3, sP=styk(["klinowa"], 2.5, "nx < .1"), sK=styk(["zuchwa"], 3), bez=["Zygomatic bone.r"])
    d("skrzydlowy_przysrodkowy", ["Medial pterygoid muscle"], ["Medial pterygoid muscle.or"], ["Medial pterygoid muscle.er"], "glowa", ("wnetrze_bok", "tyl"), 3, sP=styk(["szczeka", "podniebienna"], 2))
    d("naczaszny", ["Frontalis muscle", "Occipitalis muscle", "Temporoparietalis muscle"], ["Occipitalis muscle.or"], [], "glowa", ("bok", "przod", "tyl"), 1, sK=styk(["czepiec_sciegnisty"], 2))
    d("okrezny_oka", ["Orbital part of orbicularis oculi", "Palpebral part of orbicularis oculi"], ["Orbital part of orbicularis oculi.or"], [], "glowa", G, 1)
    d("marszczacy_brwi", ["Corrugator supercilii"], [], [], "glowa", G, 2, sP=styk(["czolowa"], 2.5, "x > -19"))
    d("podluzny_nosa", ["Procerus muscle"], [], [], "glowa", G, 1, sP=styk(["nosowa"], 3, "ny < .1"))
    d("nosowy", ["Nasalis muscle", "Depressor septi nasi"], ["Depressor septi nasi.or"], [], "glowa", G, 1, sP=styk(["szczeka"], 1.5, "(z < 1563) & (ny < .1)"), sK=styk(["chrz_nosa_boczne"], 2, "nx * x + ny * (y + 75) > 0"))
    d("okrezny_ust", ["Orbicularis oris muscle"], ["Orbicularis oris muscle.or"], [], "glowa", G, 1, sP=styk(["szczeka"], 4, "(x < -5) & (x > -13) & (z > 1541) & (z < 1550) & (ny < 0)"))
    d("dzwigacz_wargi_gornej", ["Levator labii superioris"], ["Levator labii superioris.or"], [], "glowa", G, 1)
    d("dzwigacz_wargi_i_nosa", ["Levator nasolabialis"], ["Levator nasolabialis.or"], [], "glowa", G, 1, sK=styk(["chrz_skrzydlowe"], 9, "(nx < -.1) & (y > -96)"))
    d("dzwigacz_kata_ust", ["Levator anguli oris"], ["Levator anguli oris.or"], [], "glowa", G, 2)
    d("jarzmowy_wiekszy", ["Zygomaticus major muscle"], ["Zygomaticus major muscle.or"], [], "glowa", G, 1)
    d("jarzmowy_mniejszy", ["Zygomaticus minor muscle"], ["Zygomaticus minor muscle.or"], [], "glowa", G, 1)
    d("smiechowy", ["Risorius muscle"], [], [], "glowa", G, 1)
    d("policzkowy", ["Bucinator"], pola("Bucinator", "o", "o1"), [], "glowa", ("bok", "przod"), 3)
    d("obnizacz_kata_ust", ["Depressor anguli oris"], ["Depressor anguli oris.or"], [], "glowa", G, 1)
    d("obnizacz_wargi_dolnej", ["Depressor labii inferioris"], ["Depressor labii inferioris.or"], [], "glowa", G, 2)
    d("brodkowy", ["Mentalis muscle"], ["Mentalis muscle.or"], [], "glowa", G, 2)
    # Styk obejmowalby tez sciany oczodolu, przy ktorych te miesnie tylko biegna: licza sie brzegi kanalu wzrokowego i szczeliny oczodolowej.
    d("proste_oka", ["Superior rectus muscle", "Inferior rectus muscle", "Medial rectus muscle", "Lateral rectus muscle", "Common tendinous ring"], [], [], "oko", ("przod", "bok"), 3, bez=["Zygomatic bone.r"], bezP=["Sclera.r", "Cornea.r"], ujP="oczodol", blisko=.06,
      sP=styk(["klinowa"], 2, "(y > -36) & (z > 1593) & ((x > -19) | (z < 1599.5))"), sK=styk(["galka_oczna"], 1.2, "y < -66"))
    d("skosne_oka", ["Superior oblique muscle", "Trochlea of superior oblique muscle", "Inferior oblique muscle"], [], [], "oko", ("przod", "bok"), 3, bez=["Zygomatic bone.r"], bezP=["Sclera.r", "Cornea.r"], ujP="oczodol", blisko=.075,
      sP=styk(["klinowa"], 3, "z > 1600.8") + styk(["szczeka"], 3, "x > -19"), sK=styk(["galka_oczna"], 1.2, "y > -66"))
    d("dzwigacz_powieki", ["Levator palpebrae superioris"], [], [], "oko", ("przod", "bok"), 3, bez=["Zygomatic bone.r"], bezP=["Sclera.r", "Cornea.r"], ujP="oczodol", blisko=.06, sP=styk(["klinowa"], 2.5, "(y > -38) & (z > 1602.8)"))   # tylko skrzydlo mniejsze
    d("zewnetrzne_jezyka", ["Genioglossus muscle", "Hyoglossus muscle", "fizjo rylcowo-jezykowy"], [], [], "glowa", ("wnetrze_bok", "bok"), 3, ujP="wnetrze_tyl", bezP=KREGI_SZYI, okno=(1490, 1560), sP=styk(["zuchwa"], 2.5, "(x > -6) & (z < 1511)") + styk(["gnykowa"], 2.5) + styk(["skroniowa"], 3))   # na zuchwie tylko kolec brodkowy
    d("wewnetrzne_jezyka", ["fizjo jezyk podluzny gorny", "fizjo jezyk podluzny dolny", "fizjo jezyk poprzeczny", "fizjo jezyk pionowy"], [], [], "jezyk", ("wnetrze_bok", "z_gory"), 3)
    d("podniebienia", ["fizjo dzwigacz podniebienia", "fizjo napinacz podniebienia", "fizjo jezyczka", "fizjo podniebienno-jezykowy"], [], [], "glowa", ("wnetrze_bok", "tyl"), 3, bez=KREGI_SZYI + ["Hyoid bone"], sP=styk(["klinowa", "skroniowa"], 2))
    d("uszne", ["fizjo uszne"], [], [], "glowa", ("bok", "tyl"), 1, sP=styk(["skroniowa"], 1.6, "y > 24"))
    d("ucha_srodkowego", ["fizjo strzemiaczkowy", "fizjo napinacz blony bebenkowej"], [], [], "ucho", ("bok", "z_gory", "przod"), 3, najmniej=.02)
    # ================= REKA
    d("dloniowy_krotki", ["fizjo dloniowy krotki"], [], [], "reka", ("przod", "przysrodek"), 1, najmniej=.11)
    return M
