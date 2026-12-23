"""Mapa: miesien w aplikacji -> obiekty modelu Z-Anatomy.

P = przyczep poczatkowy (czerwony), K = przyczep koncowy (niebieski).
Sufiksy .o*/.e* w modelu NIE zawsze odpowiadaja poczatkowi/koncowi (np. piersiowy
mniejszy ma je odwrotnie), dlatego kazde pole jest przypisane recznie, po sprawdzeniu,
na ktorej kosci faktycznie lezy. Brak wpisu = model nie ma tego pola albo lezy ono
w miejscu niezgodnym z podrecznikami.
"""
O3 = ["przod", "bok", "tyl"]
CF, CE = "Common flexor tendon.or", "Common extensor tendon.or"

def m(ob, P=(), K=(), kosci="obrecz", ujecia=None, lustro=(), bez=(), bezP=(), goleK=False, zbl=()):
    # bez = kosci pominiete zawsze, bezP = tylko w zblizeniu przyczepu poczatkowego;
    # goleK = zblizenie przyczepu koncowego bez zeber i kregoslupa (inaczej go zaslaniaja)
    return dict(ob=[o + ".r" for o in ob], P=list(P), K=list(K), kosci=kosci, ujecia=ujecia or O3, lustro=list(lustro), bez=list(bez), bezP=list(bezP), goleK=goleK, zbl=list(zbl))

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
    K=["Flexor digitorum superficialis." + s for s in ("er", "e1r", "e2r", "e3r")], kosci="przedramie", ujecia=["przod", "przysrodek"]),
 "zginacz_gleboki_palcow": m(["Flexor digitorum profundus"], K=["Flexor digitorum profundus." + s for s in ("er", "e1r", "e2r", "e3r")], kosci="przedramie", ujecia=["przod", "przysrodek"]),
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
 "miedzykostne_grzbietowe": m(["Dorsal interossei muscles of hand"], P=["Dorsal interossei muscles of hand." + s for s in ("or", "o1r", "o2r", "o3r", "o4r")], kosci="reka", ujecia=["tyl", "przod"]),
 "miedzykostne_dloniowe": m(["Palmar interossei muscles"], kosci="reka", ujecia=["przod", "tyl"]),
}
