"""Mapa: miesien w aplikacji -> obiekty modelu Z-Anatomy.

P = przyczep poczatkowy (czerwony), K = przyczep koncowy (niebieski).
Sufiksy .o*/.e* w modelu NIE zawsze odpowiadaja poczatkowi/koncowi (np. piersiowy
mniejszy ma je odwrotnie), dlatego kazde pole jest przypisane recznie, po sprawdzeniu,
na ktorej kosci faktycznie lezy. Brak wpisu = model nie ma tego pola albo lezy ono
w miejscu niezgodnym z podrecznikami.
"""
O3 = ["przod", "bok", "tyl"]
SRODEK = {"Diaphragm", "Transverse arytenoid muscle", "fizjo zwieracz odbytu", "fizjo zwieracz cewki"}   # miesnie nieparzyste, w modelu bez oznaczenia strony
CF, CE = "Common flexor tendon.or", "Common extensor tendon.or"

def m(ob, P=(), K=(), kosci="obrecz", ujecia=None, lustro=(), bez=(), bezP=(), zP=(), goleK=False, zbl=(), okno=None, kadr=(), najmniej=None, blisko=None, ujP=None, ujK=None):
    # bez = kosci pominiete zawsze, bezP = tylko w zblizeniu przyczepu poczatkowego, zP = widoczne tylko tam;
    # okno = zakres wysokosci (mm), do ktorego ogranicza sie zblizenia dlugich miesni grzbietu, wspolny albo osobny: dict(P=…, K=…)
    # goleK = zblizenie przyczepu koncowego bez zeber i kregoslupa (inaczej go zaslaniaja); najmniej, blisko = wysokosc najciasniejszego kadru calosci i zblizenia (m);
    # ujP, ujK = strona, z ktorej pokazac przyczep poczatkowy albo koncowy, gdy ta wybrana przez render_zanatomy.py jest nieczytelna
    return dict(ob=[o if o in SRODEK else o + ".r" for o in ob], P=list(P), K=list(K), kosci=kosci, ujecia=ujecia or O3, lustro=list(lustro), bez=list(bez), bezP=list(bezP), zP=list(zP), goleK=goleK, zbl=list(zbl), blisko=blisko, ujP=ujP, ujK=ujK, okno=okno, kadr=list(kadr), najmniej=najmniej)

MIESNIE = {
 # --- grzbiet
 "czworoboczny": m(["Ascending part of trapezius muscle", "Transverse part of trapezius muscle", "Descending part of trapezius muscle"],
    P=["Ascending part of trapezius muscle.er"],
    K=["Ascending part of trapezius muscle.or", "Transverse part of trapezius muscle.or", "Descending part of trapezius muscle.or"],
    kosci="tulow_czaszka", ujecia=["tyl", "bok"], zbl=["gora"]),
 "najszerszy_grzbietu": m(["Latissimus dorsi muscle"], P=["Latissimus dorsi muscle.or", "Latissimus dorsi muscle.er"], kosci="tulow_miednica", ujecia=["tyl", "bok", "przod"]),
 "dzwigacz_lopatki": m(["Levator scapulae"], P=["Levator scapulae.or", "Levator scapulae.o1r", "Levator scapulae.o2r", "Levator scapulae.o3r"], K=["Levator scapulae.er"], kosci="tulow", ujecia=["tyl", "bok"]),
 "rownolegloboczny_wiekszy": m(["Rhomboid major muscle"], K=["Rhomboid major muscle.er"], kosci="tulow", ujecia=["tyl"]),
 "rownolegloboczny_mniejszy": m(["Rhomboid minor muscle"], K=["Rhomboid minor muscle.er"], kosci="tulow", ujecia=["tyl"]),
 # --- klatka piersiowa
 "piersiowy_wiekszy": m(["Clavicular head of pectoralis major muscle", "Sternocostal head of pectoralis major muscle", "(Abdominal part of pectoralis major muscle)"],
    P=["Pectoralis major muscle.or", "Sternocostal head of pectoralis major muscle.er", "Sternocostal head of pectoralis major muscle.e1r", "Sternocostal head of pectoralis major muscle.e2r", "(Abdominal part of pectoralis major muscle).or"],
    K=["Pectoralis major muscle.er"], kosci="tulow", ujecia=["przod", "bok"]),
 "piersiowy_mniejszy": m(["Pectoralis minor muscle"], P=["Pectoralis minor muscle.er", "Pectoralis minor muscle.e1r", "Pectoralis minor muscle.e2r"], K=["Pectoralis minor muscle.or"], kosci="tulow", ujecia=["przod", "bok"]),
 "podobojczykowy": m(["Subclavius muscle"], K=["Subclavius muscle.or"], kosci="tulow", ujecia=["przod", "dol"]),
 "zebaty_przedni": m(["Serratus anterior muscle"], P=["Serratus anterior muscle.er"] + [f"Serratus anterior muscle.e{i}r" for i in range(2, 8)], K=["Serratus anterior muscle.or"],
    lustro=["Serratus anterior muscle.e2r"], kosci="tulow", ujecia=["bok", "przod"], bez=["Humerus.r"], goleK=True),
 # --- bark
 "naramienny": m(["Clavicular part of deltoid muscle", "Acromial part of deltoid muscle", "Scapular spinal part of deltoid muscle"],
    P=["Clavicular part of deltoid muscle.or", "Acromial part of deltoid muscle.or", "Scapular spinal part of deltoid muscle.or"], K=["Deltoid muscle.er"], kosci="tulow"),
 "nadgrzebieniowy": m(["Supraspinatus muscle"], P=["Supraspinatus muscle.or"], K=["Supraspinatus muscle.er"], ujecia=["tyl", "gora", "przod"]),
 "podgrzebieniowy": m(["Infraspinatus muscle"], P=["Infraspinatus muscle.or"], K=["Infraspinatus muscle.er"], ujecia=["tyl", "bok"]),
 "obly_mniejszy": m(["Teres minor muscle"], P=["Teres minor muscle.or"], K=["Teres minor muscle.er"], ujecia=["tyl", "bok"]),
 "obly_wiekszy": m(["Teres major muscle"], P=["Teres major muscle.or"], ujecia=["tyl", "przod"]),
 "podlopatkowy": m(["Subscapularis muscle"], P=["Subscapularis muscle.or"], K=["Subscapularis muscle.er"], ujecia=["przod", "przysrodek"]),
 # --- ramie
 "dwuglowy_ramienia": m(["Long head of biceps brachii", "Short head of biceps brachii"], P=["Long head of biceps brachii.or", "Coracobrachialis muscle.or"], K=["Biceps brachii muscle.er"], kosci="ramie", bezP=["Humerus.r"]),
 "ramienny": m(["Brachialis muscle"], P=["Brachialis muscle.or"], K=["Brachialis muscle.er"], kosci="ramie"),
 "kruczo_ramienny": m(["Coracobrachialis muscle"], P=["Coracobrachialis muscle.or"], kosci="ramie", ujecia=["przod", "przysrodek"]),
 "trojglowy_ramienia": m(["Long head of triceps brachii", "Lateral head of triceps brachii", "Medial head of triceps brachii"],
    P=["Long head of triceps brachii.or", "Lateral head of triceps brachii.or", "Medial head of triceps brachii.or"], K=["Triceps brachii muscle.er"], kosci="ramie", ujecia=["tyl", "bok", "przysrodek"]),
 "lokciowy": m(["Anconeus muscle"], P=["Anconeus muscle.or"], K=["Anconeus muscle.er"], kosci="ramie", ujecia=["tyl", "bok"]),
 # --- przedramie, grupa przednia
 "nawrotny_obly": m(["Superficial head of pronator teres", "Deep head of pronator teres"], P=["Pronator teres.or"], K=["Pronator teres.er"], kosci="przedramie", ujecia=["przod", "bok"]),
 "zginacz_promieniowy_nadgarstka": m(["Flexor carpi radialis"], P=[CF], kosci="przedramie", ujecia=["przod", "przysrodek"]),
 "dloniowy_dlugi": m(["Palmaris longus muscle"], P=[CF], kosci="przedramie", ujecia=["przod", "przysrodek"]),
 "zginacz_lokciowy_nadgarstka": m(["Humeral head of flexor carpi ulnaris", "Ulnar head of flexor carpi ulnaris"], P=[CF, "Ulnar head of flexor carpi ulnaris.or"], K=["Flexor carpi ulnaris.er"], kosci="przedramie", ujecia=["przod", "przysrodek", "tyl"]),
 "zginacz_powierzchowny_palcow": m(["Humero-ulnar head of flexor digitorum superficialis", "Radial head of flexor digitorum superficialis"], P=[CF, "Flexor digitorum superficialis.or"],
    K=["Flexor digitorum superficialis." + s for s in ("er", "e1r", "e2r", "e3r")], kosci="przedramie", ujecia=["przod", "przysrodek"], zbl=["z_gory"]),
 "zginacz_gleboki_palcow": m(["Flexor digitorum profundus"], K=["Flexor digitorum profundus." + s for s in ("er", "e1r", "e2r", "e3r")], kosci="przedramie", ujecia=["przod", "przysrodek"], zbl=["z_gory"]),
 "zginacz_dlugi_kciuka": m(["Flexor pollicis longus"], P=["Flexor pollicis longus.o1r", "Flexor pollicis longus.or"], K=["Flexor pollicis longus.er"], kosci="przedramie", ujecia=["przod", "bok"]),
 "nawrotny_czworoboczny": m(["Pronator quadratus"], kosci="przedramie", ujecia=["przod", "przysrodek"]),
 # --- przedramie, grupa boczna
 "ramienno_promieniowy": m(["Brachioradialis muscle"], P=["Brachioradialis muscle.or"], K=["Brachioradialis muscle.er"], kosci="przedramie"),
 "prostownik_promieniowy_dlugi_nadgarstka": m(["Extensor carpi radialis longus"], P=["Extensor carpi radialis longus.or"], K=["Extensor carpi radialis longus.er"], kosci="przedramie", ujecia=["bok", "tyl"]),
 "prostownik_promieniowy_krotki_nadgarstka": m(["Extensor carpi radialis brevis"], P=[CE], K=["Extensor carpi radialis brevis.er"], kosci="przedramie", ujecia=["bok", "tyl"]),
 # --- przedramie, grupa tylna
 "prostownik_palcow": m(["Extensor digitorum"], P=[CE], K=["Extensor digitorum." + s for s in ("er", "e1r", "e2r", "e3r", "e4r", "e5r", "e6r", "e7r")], kosci="przedramie", ujecia=["tyl", "bok"]),
 "prostownik_palca_malego": m(["Extensor digiti minimi"], P=[CE], kosci="przedramie", ujecia=["tyl", "bok"]),
 "prostownik_lokciowy_nadgarstka": m(["Humeral head of extensor carpi ulnaris", "Ulnar head of extensor carpi ulnaris"], P=[CE, "Extensor carpi ulnaris.or"], kosci="przedramie", ujecia=["tyl", "przysrodek"]),
 "odwracacz": m(["Supinator"], P=["Supinator.or"], K=["Supinator.er"], kosci="przedramie", ujecia=["bok", "tyl", "przod"]),
 "odwodziciel_dlugi_kciuka": m(["Abductor pollicis longus"], P=["Abductor pollicis longus.or"], K=["Abductor pollicis longus.er"], kosci="przedramie", ujecia=["tyl", "bok"]),
 "prostownik_krotki_kciuka": m(["Extensor pollicis brevis"], P=["Extensor pollicis brevis.or"], K=["Extensor pollicis brevis.er"], kosci="przedramie", ujecia=["tyl", "bok"]),
 "prostownik_dlugi_kciuka": m(["Extensor pollicis longus"], P=["Extensor pollicis longus.or"], K=["Extensor pollicis longus.er"], kosci="przedramie", ujecia=["tyl", "bok"]),
 "prostownik_wskaziciela": m(["Extensor indicis"], P=["Extensor indicis.or"], K=["Extensor indicis.er"], kosci="przedramie", ujecia=["tyl", "bok"]),
 # --- reka
 "odwodziciel_krotki_kciuka": m(["Abductor pollicis brevis"], kosci="reka", ujecia=["przod", "bok"]),
 "zginacz_krotki_kciuka": m(["Superficial head of flexor pollicis brevis", "Deep head of flexor pollicis brevis"], P=["Deep head of flexor pollicis brevis.or"], kosci="reka", ujecia=["przod", "bok"]),
 "przeciwstawiacz_kciuka": m(["Opponens pollicis muscle"], kosci="reka", ujecia=["przod", "bok"]),
 "przywodziciel_kciuka": m(["Oblique head of adductor pollicis", "Transverse head of adductor pollicis"], P=["Adductor pollicis.er"], K=["Adductor pollicis.e1r"], kosci="reka", ujecia=["przod", "bok"]),
 "odwodziciel_palca_malego": m(["Abductor digiti minimi of hand"], P=["Abductor digiti minimi of hand.or"], K=["Abductor digiti minimi of hand.er"], kosci="reka", ujecia=["przod", "przysrodek"]),
 "zginacz_krotki_palca_malego": m(["Flexor digiti minimi of hand"], P=["Flexor digiti minimi of hand.or"], K=["Flexor digiti minimi of hand.er"], kosci="reka", ujecia=["przod", "przysrodek"]),
 "przeciwstawiacz_palca_malego": m(["Opponens digiti minimi muscle of hand"], P=["Opponens digiti minimi muscle of hand.or"], kosci="reka", ujecia=["przod", "przysrodek"]),
 "glistowate": m(["Lumbrical muscles of hand"], kosci="reka", ujecia=["przod", "bok"]),
 "miedzykostne_grzbietowe": m(["Dorsal interossei muscles of hand"], P=["Dorsal interossei muscles of hand." + s for s in ("or", "o1r", "o2r", "o3r", "o4r")], kosci="reka", ujecia=["tyl", "przod"], zbl=["z_gory"]),
 "miedzykostne_dloniowe": m(["Palmar interossei muscles", "fizjo Palmar interossei muscles 2", "fizjo Palmar interossei muscles 4"], kosci="reka", ujecia=["przod", "tyl"], zbl=["z_gory"]),
}

# --- kosci widoczne przy miesniu (pole kosci)
ORD = "First Second Third Fourth Fifth Sixth Seventh Eighth Ninth Tenth Eleventh Twelfth".split()
PALCE = "first second third fourth fifth".split()
obrecz = ["Scapula.r", "Clavicle.r", "Humerus.r"]
klatka = [f"{o} rib.r" for o in ORD] + [f"Costal cartilage of {o.lower()} rib.r" for o in ORD] + ["Manubrium of sternum", "Body of sternum", "Xiphoid process"]
klatka_l = [n[:-2] + ".l" for n in klatka if n.endswith(".r")] + ["Clavicle.l", "Scapula.l"]
_NR = [f"C{i}" for i in range(1, 8)] + [f"T{i}" for i in range(1, 13)] + [f"L{i}" for i in range(1, 6)] + ["S1"]
_KREG = {"C1": "Atlas (C1)", "C2": "Axis (C2)", "S1": "Sacrum"}
KRAZKI = {a: f"Intervertebral disc {a}-{b}" for a, b in zip(_NR[1:], _NR[2:])}   # kreg nad krazkiem -> krazek
def kregoslup(od, do):
    """Kregi od-do razem z krazkami miedzy nimi."""
    n = _NR[_NR.index(od):_NR.index(do) + 1]
    return [_KREG.get(i, f"Vertebra {i}") for i in n] + [KRAZKI[i] for i in n[:-1] if i in KRAZKI]
kreg = kregoslup("C1", "T12")
zeby = [f"{luk} {z}{s}" for luk in ("Upper", "Lower") for z in ("medial incisor", "lateral incisor", "canine", "first premolar", "second premolar", "first molar tooth", "second molar tooth", "third molar tooth") for s in (".r", ".l")]
nos = ["Nasal septal cartilage"] + [n + s for n in ("Lateral process of nasal septal cartilage", "Major alar cartilage") for s in (".r", ".l")]
czaszka = [n + s for n in ("Parietal bone", "Temporal bone", "Zygomatic bone", "Maxilla", "Nasal bone", "Lacrimal bone", "Palatine bone", "Inferior nasal concha bone") for s in (".r", ".l")] + ["Occipital bone", "Frontal bone", "Sphenoid bone", "Ethmoid bone", "Mandible", "Vomer"] + zeby + nos
dol_miednicy = ["Sacrum", "Coccyx", "Sacrococcygeal symphysis", "Hip bone.r", "Hip bone.l", "Interpubic disc"]
miednica = kregoslup("L1", "S1") + dol_miednicy[1:]
reka = [n + " bone.r" for n in ("Scaphoid", "Lunate", "Triquetrum", "Pisiform", "Trapezium", "Trapezoid", "Capitate", "Hamate")]
reka += [f"{p.capitalize()} metacarpal bone.r" for p in PALCE]
reka += [f"{c} phalanx of {p} finger of hand.r" for p in PALCE for c in ("Proximal", "Middle", "Distal") if not (p == "first" and c == "Middle")]
przed = ["Radius.r", "Ulna.r"]
ZESTAWY = {"obrecz": obrecz, "tulow": obrecz + klatka + klatka_l + kreg, "ramie": obrecz + przed,
           "przedramie": ["Humerus.r"] + przed + reka, "reka": przed + reka}
ZESTAWY["tulow_czaszka"] = ZESTAWY["tulow"] + czaszka
ZESTAWY["tulow_miednica"] = ZESTAWY["tulow"] + [KRAZKI["T12"]] + miednica
stopa = [n + " bone.r" for n in ("Navicular", "Cuboid", "Medial cuneiform", "Intermediate cuneiform", "Lateral cuneiform")] + ["Talus.r", "Calcaneus.r", "Sesamoid bones of foot.r"]
stopa += [f"{p.capitalize()} metatarsal bone.r" for p in PALCE]
stopa += [f"{c} phalanx of {p} finger of foot.r" for p in PALCE for c in ("Proximal", "Middle", "Distal") if not (p == "first" and c == "Middle")]
podudzie, krtan = ["Patella.r", "Tibia.r", "Fibula.r"], ["Thyroid cartilage", "Cricoid cartilage", "Epiglottis"] + [n + s for n in ("Arytenoid cartilage", "Corniculate cartilage", "Cuneiform cartilage") for s in (".r", ".l")]
zebra = klatka + [n for n in klatka_l if "rib" in n]
szyja = kregoslup("C1", "T3") + ["Hyoid bone", "Manubrium of sternum"] + krtan
ZESTAWY.update({"biodro": miednica + ["Femur.r"], "udo": ["Hip bone.r", "Sacrum", "Coccyx", "Sacrococcygeal symphysis", "Femur.r"] + podudzie, "golen": ["Femur.r"] + podudzie + stopa, "stopa": podudzie[1:] + stopa,
                "os": zebra + kreg + [KRAZKI["T12"]] + miednica + czaszka, "brzuch": zebra + kregoslup("T1", "S1") + dol_miednicy[1:],
                "miednica": kregoslup("L4", "S1") + dol_miednicy[1:],
                "szyja": czaszka + szyja + ["Clavicle.r", "Clavicle.l", "Scapula.r"] + [f"{o} rib{s}" for o in ORD[:3] for s in (".r", ".l")] + [f"Costal cartilage of first rib{s}" for s in (".r", ".l")],
                "krtan": ["Hyoid bone"] + krtan, "glowa": czaszka + kregoslup("C1", "C4") + ["Hyoid bone"], "oko": czaszka + ["Sclera.r", "Cornea.r"],
                "jezyk": ["Mandible", "Hyoid bone"] + [n for n in zeby if n.startswith("Lower")], "ucho": ["Malleus.r", "Incus.r", "Stapes.r"]})
ZESTAWY["ledzwie"] = ["Vertebra T12", KRAZKI["T12"]] + ZESTAWY["biodro"]
# Warstwa: 1 = pod skora, 2 = srodkowa, 3 = gleboka. W aplikacji warstwy mozna zdejmowac.
_1 = "czworoboczny najszerszy_grzbietu piersiowy_wiekszy naramienny dwuglowy_ramienia trojglowy_ramienia lokciowy nawrotny_obly zginacz_promieniowy_nadgarstka dloniowy_dlugi zginacz_lokciowy_nadgarstka ramienno_promieniowy "
_1 += "prostownik_promieniowy_dlugi_nadgarstka prostownik_promieniowy_krotki_nadgarstka prostownik_palcow prostownik_palca_malego prostownik_lokciowy_nadgarstka odwodziciel_krotki_kciuka zginacz_krotki_kciuka odwodziciel_palca_malego zginacz_krotki_palca_malego"
_2 = "dzwigacz_lopatki rownolegloboczny_wiekszy rownolegloboczny_mniejszy piersiowy_mniejszy zebaty_przedni nadgrzebieniowy podgrzebieniowy obly_mniejszy obly_wiekszy ramienny kruczo_ramienny zginacz_powierzchowny_palcow odwodziciel_dlugi_kciuka prostownik_krotki_kciuka"
for i, k in MIESNIE.items(): k["warstwa"] = 1 if i in _1.split() else 2 if i in _2.split() else 3
import miesnie_ciala
MIESNIE.update(miesnie_ciala.buduj(m, zeby + nos, kregoslup("C1", "T1") + [KRAZKI["T1"]]))

# --- caly szkielet: id czesci -> obiekty modelu. Obiekty ".r" maja w aplikacji takze lewe odbicie.
KOSCI = {
    "potyliczna": ["Occipital bone"], "czolowa": ["Frontal bone"], "ciemieniowa": ["Parietal bone.r"], "skroniowa": ["Temporal bone.r"],
    "klinowa": ["Sphenoid bone"], "sitowa": ["Ethmoid bone"], "nosowa": ["Nasal bone.r"], "lzowa": ["Lacrimal bone.r"],
    "malzowina": ["Inferior nasal concha bone.r"], "lemiesz": ["Vomer"], "jarzmowa": ["Zygomatic bone.r"], "podniebienna": ["Palatine bone.r"],
    "szczeka": ["Maxilla.r"], "zuchwa": ["Mandible"], "gnykowa": ["Hyoid bone"], "chrz_tarczowata": ["Thyroid cartilage"], "chrz_pierscieniowata": ["Cricoid cartilage"], "chrz_nalewkowate": ["Arytenoid cartilage.r"],
    "chrz_rozkowate": ["Corniculate cartilage.r"], "chrz_klinowate": ["Cuneiform cartilage.r"], "naglosnia": ["Epiglottis"],
    "chrz_przegrody": ["Nasal septal cartilage"], "chrz_nosa_boczne": ["Lateral process of nasal septal cartilage.r"], "chrz_skrzydlowe": ["Major alar cartilage.r"],
    "kosteczki": ["Malleus.r", "Incus.r", "Stapes.r"],
    **{f"zeby_{i}": [n for n in zeby if n.startswith(luk) and n.endswith(".r")] for i, luk in (("gorne", "Upper"), ("dolne", "Lower"))},
    "krag_c1": ["Atlas (C1)"], "krag_c2": ["Axis (C2)"],
    **{f"krag_c{i}": [f"Vertebra C{i}"] for i in range(3, 8)},
    **{f"krag_th{i}": [f"Vertebra T{i}"] for i in range(1, 13)},
    **{f"krag_l{i}": [f"Vertebra L{i}"] for i in range(1, 6)},
    "krzyzowa": ["Sacrum"], "guziczna": ["Coccyx"],
    **{f"krazek_{a.lower().replace('t', 'th')}": [n] for a, n in KRAZKI.items()}, "krazek_guziczny": ["Sacrococcygeal symphysis"], "krazek_lonowy": ["Interpubic disc"],
    **{f"zebro_{i + 1}": [f"{o} rib.r"] for i, o in enumerate(ORD)},
    "chrzastki_zebrowe": [f"Costal cartilage of {o.lower()} rib.r" for o in ORD],
    "mostek_rekojesc": ["Manubrium of sternum"], "mostek_trzon": ["Body of sternum"], "mostek_wyrostek": ["Xiphoid process"],
    "obojczyk": ["Clavicle.r"], "lopatka": ["Scapula.r"], "ramienna": ["Humerus.r"], "promieniowa": ["Radius.r"], "lokciowa": ["Ulna.r"],
    "lodeczkowata": ["Scaphoid bone.r"], "ksiezycowata": ["Lunate bone.r"], "trojgraniasta": ["Triquetrum bone.r"], "grochowata": ["Pisiform bone.r"],
    "czworoboczna_wieksza": ["Trapezium bone.r"], "czworoboczna_mniejsza": ["Trapezoid bone.r"], "glowkowata": ["Capitate bone.r"], "haczykowata": ["Hamate bone.r"],
    **{f"srodrecze_{i + 1}": [f"{p.capitalize()} metacarpal bone.r"] for i, p in enumerate(PALCE)},
    **{f"paliczek_reki_{i + 1}_{k}": [f"{c} phalanx of {p} finger of hand.r"] for i, p in enumerate(PALCE)
       for k, c in (("blizszy", "Proximal"), ("srodkowy", "Middle"), ("dalszy", "Distal")) if not (i == 0 and c == "Middle")},
    "miedniczna": ["Hip bone.r"], "udowa": ["Femur.r"], "rzepka": ["Patella.r"], "piszczelowa": ["Tibia.r"], "strzalkowa": ["Fibula.r"],
    "skokowa": ["Talus.r"], "pietowa": ["Calcaneus.r"], "lodkowata": ["Navicular bone.r"], "szescienna": ["Cuboid bone.r"],
    "klinowata_1": ["Medial cuneiform bone.r"], "klinowata_2": ["Intermediate cuneiform bone.r"], "klinowata_3": ["Lateral cuneiform bone.r"],
    **{f"srodstopie_{i + 1}": [f"{p.capitalize()} metatarsal bone.r"] for i, p in enumerate(PALCE)},
    **{f"paliczek_stopy_{i + 1}_{k}": [f"{c} phalanx of {p} finger of foot.r"] for i, p in enumerate(PALCE)
       for k, c in (("blizszy", "Proximal"), ("srodkowy", "Middle"), ("dalszy", "Distal")) if not (i == 0 and c == "Middle")},
    "trzeszczki_stopy": ["Sesamoid bones of foot.r"],
}

_CZYJA = {n: i for i, ns in KOSCI.items() for n in ns}
def czyja(n):
    """Id kosci, do ktorej nalezy obiekt modelu; lewa strona tak samo jak prawa."""
    return _CZYJA.get(n) or _CZYJA.get(n[:-2] + ".r", "")
def tkanka(n):
    """Kosc, chrzastka czy zab: na rysunkach i w aplikacji maja rozne kolory."""
    i = czyja(n)
    return "chrzastka" if i.startswith(("chrz", "krazek")) or i == "naglosnia" else "zab" if i.startswith("zeby") else "kosc"
KOLORY_KOSCI = {"kosc": (.80, .72, .56), "chrzastka": (.58, .69, .75), "zab": (.88, .86, .80)}   # liniowe RGB, te same w Layers.kt

# --- nerwy (prawa strona): id -> obiekty modelu. Kazdy obiekt nalezy do jednego, najbardziej szczegolowego nerwu.
_dl = ["Common palmar digital branches of {} nerve", "Proper palmar digital branches of {} nerve"]
_bez_strony = {"Cauda equina", "Spinal dura", "Cochlear nerve", "Common plantar digital branches of medial plantar nerve"}  # tak nazwane w modelu
NERWY = {k: [n if n in _bez_strony else n + ".r" for n in v] for k, v in {
    "splot_ramienny": ["Roots of brachial plexus"] + [f"{p} trunk of brachial plexus" for p in ("Superior", "Middle", "Inferior")]
        + [f"{s} division of {p} trunk of brachial plexus" for s in ("Anterior", "Posterior") for p in ("superior", "middle", "inferior")] + ["Posterior cord of brachial plexus", "fizjo peczki"],
    "grzbietowy_lopatki": ["Dorsal scapular nerve"], "piersiowy_dlugi": ["Long thoracic nerve"], "nadlopatkowy": ["Suprascapular nerve"],
    "podobojczykowy": ["Subclavian nerve"], "piersiowy_boczny": ["Lateral pectoral nerve"], "piersiowy_przysrodkowy": ["Medial pectoral nerve"],
    "podlopatkowy": ["Superior subscapular nerve", "Inferior subscapular nerve"], "piersiowo_grzbietowy": ["Thoracodorsal nerve"],
    "pachowy": ["Axillary nerve", "Muscular branches of axillary nerve", "Superior lateral brachial cutaneous nerve"],
    "miesniowo_skorny": ["Musculocutaneous nerve", "Lateral antebrachial cutaneous nerve"],
    "promieniowy": ["Radial nerve", "Muscular branches of radial nerve", "Deep branch of radial nerve", "Superficial branch of radial nerve",
                    "Dorsal digital branches of radial nerve", "Posterior antebrachial cutaneous nerve", "Inferior lateral brachial cutaneous nerve"],
    "miedzykostny_tylny": ["Posterior interosseous nerve of forearm"],
    "posrodkowy": ["Median nerve", "Muscular branches of median nerve", "Palmar branch of median nerve", "(Communicating branch of median nerve with ulnar nerve)"] + [n.format("median") for n in _dl],
    "miedzykostny_przedni": ["Anterior interosseous nerve of forearm"],
    "lokciowy": ["Ulnar nerve", "Muscular branches of ulnar nerve", "Palmar branch of ulnar nerve", "Dorsal branch of ulnar nerve", "Dorsal digital branches of ulnar nerve",
                 "Superficial branch of ulnar nerve", "Deep branch of ulnar nerve"] + [n.format("ulnar") for n in _dl],
    "skorny_przysr_ramienia": ["Medial brachial cutaneous nerve"],
    "skorny_przysr_przedramienia": ["Medial antebrachial cutaneous nerve", "Anterior branch of medial antebrachial cutaneous nerve", "Posterior branch of medial antebrachial cutaneous nerve"],
    # tulow
    "rdzen": ["Spinal dura", "Cauda equina", "Spinal ganglion", "Anterior root of spinal nerve", "Posterior root of spinal nerve"],
    "miedzyzebrowe": ["Intercostal nerves", "fizjo podzebrowy"], "galezie_tylne": ["fizjo galezie tylne", "fizjo potyliczny wiekszy"], "przeponowy": ["fizjo przeponowy"],
    "splot_szyjny": ["fizjo splot szyjny", "fizjo petla szyjna"], "podpotyliczny": ["fizjo podpotyliczny"], "pien_wspolczulny": ["Sympathetic trunk", "fizjo pien ledzwiowy", "Ganglia of sympathetic trunk", "Sympathetic nerves"],
    "biodrowo_podbrzuszny": ["Iliohypogastric nerve"], "biodrowo_pachwinowy": ["Ilio-inguinal nerve"],
    "plciowo_udowy": ["Genitofemoral nerve", "Femoral branch of genitofemoral nerve", "Genital branch of genitofemoral nerve"], "sromowy": ["Pudendal nerve"],
    # konczyna dolna
    "skorny_boczny_uda": ["Lateral femoral cutaneous nerve"], "udowy": ["Femoral nerve", "Anterior cutaneous branches of femoral nerve"],
    "udowo_goleniowy": ["Saphenous nerve", "Infrapatellar branch of saphenous nerve", "Medial crural cutaneous branches of saphenous nerve"],
    "zaslonowy": ["Obturator nerve", "Anterior branch of obturator nerve", "Posterior branch of obturator nerve"],
    "posladkowy_gorny": ["Superior gluteal nerve", "fizjo posladkowy gorny"], "posladkowy_dolny": ["fizjo posladkowy dolny"],
    "krotkie_biodra": ["Nerve to piriformis muscle", "Nerve to quadratus femoris muscle", "fizjo zaslaniacz wewnetrzny"],
    "skorny_tylny_uda": ["Posterior femoral cutaneous nerve", "Anterior root of posterior femoral cutaneous nerve", "Posterior root of posterior femoral cutaneous nerve"],
    "kulszowy": ["Sciatic nerve"], "piszczelowy": ["Tibial nerve"],
    "strzalkowy_wspolny": ["Common fibular nerve"],
    "strzalkowy_gleboki": ["Deep fibular nerve", "Muscular branches of deep fibular nerve", "Dorsal digital branches of deep fibular nerve"],
    "strzalkowy_powierzchowny": ["Superficial fibular nerve", "Medial dorsal cutaneous nerve of foot", "Intermediate dorsal cutaneous nerve of foot", "Dorsal digital branches of superficial fibular nerve"],
    "podeszwowy_przysrodkowy": ["Medial plantar nerve", "Common plantar digital branches of medial plantar nerve", "Proper plantar digital branches of medial plantar nerve"],
    "podeszwowy_boczny": ["Lateral plantar nerve", "Common plantar digital branches of lateral plantar nerve", "Proper plantar digital branches of lateral plantar nerve"],
    "lydkowy": ["Sural nerve", "Medial sural cutaneous nerve", "Sural communicating branch of common fibular nerve"],
    # nerwy czaszkowe
    "cz1": ["Olfactory nerve (I)"], "cz2": ["Optic nerve (II)", "Optic chiasm", "Optic tract"], "cz3": ["Oculomotor nerve (III)"], "cz4": ["Trochlear nerve (IV)"],
    "cz5": ["Trigeminal nerve (V)", "Motor root of trigeminal nerve", "Sensory root of trigeminal nerve", "Ophthalmic nerve", "Maxillary nerve", "Meningeal branch of maxillary nerve",
            "Anterior division of mandibular nerve", "Posterior division of mandibular nerve", "Buccal nerve", "Lingual nerve", "Inferior alveolar nerve", "Mental nerve", "Nerve to mylohyoid muscle"],
    "cz6": ["Abducens nerve (VI)"], "cz7": ["Facial nerve (VII)", "Chorda tympani"],
    "cz8": ["Vestibulocochlear nerve (VIII)", "Vestibular nerve", "Cochlear nerve"], "cz9": ["Glossopharyngeal nerve (IX)"], "cz10": ["Vagus nerve (X)"],
    "dodatkowy": ["Accessory nerve (XI)"], "cz12": ["Hypoglossal nerve (XII)"],
}.items()}
# Galezie, ktore na stronie nerwu sa podswietlone razem z nim.
NERWY_GALEZIE = {"promieniowy": ["miedzykostny_tylny"], "posrodkowy": ["miedzykostny_przedni"], "udowy": ["udowo_goleniowy"],
                 "piszczelowy": ["podeszwowy_przysrodkowy", "podeszwowy_boczny"], "strzalkowy_wspolny": ["strzalkowy_gleboki", "strzalkowy_powierzchowny"],
                 # sploty nie maja w modelu wlasnych pni, dlatego strona splotu pokazuje jego galezie
                 "splot_ledzwiowy": ["biodrowo_podbrzuszny", "biodrowo_pachwinowy", "plciowo_udowy", "skorny_boczny_uda", "udowy", "zaslonowy"],
                 "splot_krzyzowy": ["posladkowy_gorny", "posladkowy_dolny", "krotkie_biodra", "skorny_tylny_uda", "kulszowy", "sromowy"]}
# Struktury, na ktorych koncza sie miesnie, a ktore nie sa koscmi: id -> obiekty, warstwa ciala, miesnie, przy ktorych je widac.
TLO = {
    "galka_oczna": (["Sclera.r", "Cornea.r"], 3, "proste_oka skosne_oka dzwigacz_powieki"),
    "czepiec_sciegnisty": (["Epicranial aponeurosis.r"], 1, "naczaszny"),
    "wiezadlo_karkowe": (["Nuchal ligament"], 2, "czworoboczny rownolegloboczny_mniejszy platowaty_glowy"),
    "kresa_biala": (["Linea alba"], 3, "prosty_brzucha piramidowy skosny_zewnetrzny_brzucha skosny_wewnetrzny_brzucha poprzeczny_brzucha"),
    "pasmo_biodrowo_piszczelowe": (["Iliotibial tract.r"], 1, "naprezacz_powiezi posladkowy_wielki"),
    "rozciegno_podeszwowe": (["Plantar aponeurosis.r"], 1, ""),
    "malzowina_uszna": (["fizjo malzowina.r"], 1, "uszne"),
    "blona_bebenkowa": (["Tympanic membrane.r"], 0, "ucha_srodkowego"),   # warstwa 0: tylko na stronie miesnia, bez widoku calego ciala
    "jadro": (["Testis.r", "Epididymis.r"], 2, "dzwigacz_jadra"),
}
def tlo_miesnia(mid): return [t for t, (_, _, kto) in TLO.items() if mid in kto.split()]
