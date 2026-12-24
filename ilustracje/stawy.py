"""Ktore obiekty modelu Z-Anatomy skladaja sie na strony dzialu "Stawy": stawy, kaletki, pochewki sciegien, troczki i powiezie.

STAWY: strona -> {czesc: (rodzaj, obiekty)}; nazwy obiektow zapisane tak samo jak w naczynia_narzady.py.
"fizjo ..." to struktury z dorobione.py, a rodzaj "tlo" oznacza czesc z TLO w konfiguracja.py, ktorej eksport nie powtarza.
Rodzaje sa w RODZAJE: typ czesci modelu, barwa liniowa i czy czesc przeswituje, zeby bylo widac, co jest w srodku.
"""
from naczynia_narzady import _
RODZAJE = {
    "w": ("staw", (.70, .74, .70), False),    # wiezadlo
    "c": ("staw", (.16, .40, .56), False),    # chrzastka wloknista: lakotki, obrabki, krazki stawowe
    "t": ("staw", (.70, .52, .56), True),     # torebka stawowa
    "b": ("staw", (.58, .66, .70), True),     # blona
    "k": ("staw", (.10, .36, .62), False),    # kaletka
    "p": ("staw", (.20, .50, .62), False),    # pochewka sciegna
    "r": ("staw", (.60, .70, .60), False),    # troczek
    "l": ("staw", (.86, .62, .18), False),    # tkanka tluszczowa
    "j": ("staw", (.72, .44, .10), False),    # jadro miazdzyste
    "f": ("powiez", (.60, .62, .64), True),   # powiez
    "g": ("powiez", (.62, .66, .56), False),  # przegroda, pasmo i luk sciegnisty
}
# Sasiednie wiezadla rozniace sie odcieniem latwiej odroznic.
ODCIENIE = ((1, 1, 1), (1.12, 1.03, .78), (.76, .97, 1.10), (.83, 1.06, .80), (1.12, .91, .87))

STAWY = {
    # Glowa, kregoslup i klatka piersiowa
    "skroniowo_zuchwowy": {
        "torebka_zuchwy": ("t", _("Articular capsule of temporomandibular joint")), "krazek_zuchwy": ("c", _("Articular disc of temporomandibular joint")),
        "w_skroniowo_zuchwowe": ("w", _("Lateral temporomandibular ligament")), "w_klinowo_zuchwowe": ("w", _("Sphenomandibular ligament")),
        "w_rylcowo_zuchwowe": ("w", _("Stylomandibular ligament")), "w_skrzydlowo_kolcowe": ("w", _("Pterygospinous ligament"))},
    "polaczenia_krtani": {
        "b_tarczowo_gnykowa": ("b", _("Median thyrohyoid ligament; Lateral thyrohyoid ligament")), "w_pierscienno_tarczowe": ("w", _("Median cricothyroid ligament")),
        "w_rylcowo_gnykowe": ("w", _("Stylohyoid ligament")), "b_czworokatna": ("b", _("Quadrangular membrane")), "w_pierscienno_gardlowe": ("w", _("Cricopharyngeal ligament"))},
    "szczytowe": {
        "w_skrzydlowate": ("w", _("fizjo skrzydlowate")), "w_poprzeczne_atlasu": ("w", _("fizjo poprzeczne atlasu")), "pasma_podluzne": ("w", _("fizjo pasma podluzne")), "w_szczytu_zeba": ("w", _("fizjo szczytu zeba")),
        "b_pokrywajaca": ("b", _("fizjo blona pokrywajaca")), "b_szczytowe": ("b", _("fizjo blona przednia; fizjo blona tylna")), "torebki_szczytowe": ("t", _("fizjo torebki szczytowe"))},
    "miedzykregowe": {
        "w_podluzne_przednie": ("w", _("Anterior longitudinal ligament")), "w_podluzne_tylne": ("w", _("Posterior longitudinal ligament")), "w_zolte": ("w", _("Ligamenta flava")),
        "w_miedzykolcowe": ("w", _("Interspinous ligaments")), "w_nadkolcowe": ("w", _("Supraspinous ligament")), "wiezadlo_karkowe": ("tlo", []), "torebki_miedzykregowe": ("t", _("fizjo torebki miedzykregowe")),
        "jadra_miazdzyste": ("j", [f"Nucleus pulposus {a}-{b}" for a, b in zip([f"C{i}" for i in range(2, 8)] + [f"T{i}" for i in range(1, 13)] + [f"L{i}" for i in range(1, 6)], [f"C{i}" for i in range(3, 8)] + [f"T{i}" for i in range(1, 13)] + [f"L{i}" for i in range(1, 6)] + ["S1"])])},
    "zebrowe": {
        "w_promieniste_zebra": ("w", _("Radiate ligament of head of rib")), "w_srodstawowe_zebra": ("w", _("Intra-articular ligament of head of rib; Intra-articular ligament of head of rib.r")), "w_zebrowo_poprzeczne": ("w", _("Costotransverse ligament")),
        "w_mostkowo_zebrowe": ("w", _("fizjo mostkowo zebrowe")), "b_miedzyzebrowa_zewnetrzna": ("b", _("External intercostal membrane")), "b_miedzyzebrowa_wewnetrzna": ("b", _("Internal intercostal membrane"))},
    # Konczyna gorna
    "mostkowo_obojczykowy": {
        "torebka_mostkowo_obojczykowa": ("t", _("Articular capsule of sternoclavicular joint")), "krazek_mostkowo_obojczykowy": ("c", _("Articular disc of sternoclavicular joint")),
        "w_mostkowo_obojczykowe_przednie": ("w", _("Anterior sternoclavicular ligament")), "w_mostkowo_obojczykowe_tylne": ("w", _("Posterior sternoclavicular ligament")),
        "w_zebrowo_obojczykowe": ("w", _("Costoclavicular ligament")), "w_miedzyobojczykowe": ("w", _("Interclavicular ligament"))},
    "barkowo_obojczykowy": {
        "torebka_barkowo_obojczykowa": ("t", _("Articular capsule of acromioclavicular joint")), "krazek_barkowo_obojczykowy": ("c", _("Articular disc of acromioclavicular joint")), "w_barkowo_obojczykowe": ("w", _("Acromioclavicular ligament")),
        "w_stozkowate": ("w", _("Conoid ligament")), "w_czworoboczne": ("w", _("Trapezoid ligament")), "w_kruczo_barkowe": ("w", _("Coraco-acromial ligament")),
        "w_poprzeczne_lopatki_gorne": ("w", _("Superior transverse scapular ligament")), "w_poprzeczne_lopatki_dolne": ("w", _("Inferior transverse scapular ligament"))},
    "ramienny": {
        "torebka_ramienna": ("t", _("Articular capsule of glenohumeral joint")), "obrabek_panewki": ("c", _("Glenoid labrum")),
        "w_obrabkowo_ramienne_gorne": ("w", _("Superior glenohumeral ligament")), "w_obrabkowo_ramienne_srodkowe": ("w", _("Middle glenohumeral ligament")), "w_obrabkowo_ramienne_dolne": ("w", _("Inferior glenohumeral ligament")),
        "w_kruczo_ramienne": ("w", _("Coracohumeral ligament")), "w_poprzeczne_ramienia": ("w", _("Transverse humeral ligament"))},
    "lokciowy": {
        "torebka_lokciowa": ("t", _("Articular capsule of elbow joint")), "w_poboczne_promieniowe": ("w", _("Radial collateral ligament")), "w_poboczne_lokciowe": ("w", _("Ulnar collateral ligament")),
        "w_pierscieniowate": ("w", _("Annular ligament of radius")), "w_czworokatne": ("w", _("Quadrate ligament"))},
    "promieniowo_lokciowe": {
        "blona_przedramienia": ("b", _("Interosseous membrane of forearm")), "struna_skosna": ("w", _("Oblique cord")), "krazek_nadgarstka": ("c", _("Articular disc of distal radio-ulnar joint")),
        "w_promieniowo_lokciowe_dloniowe": ("w", _("Palmar radio-ulnar ligament")), "w_promieniowo_lokciowe_grzbietowe": ("w", _("Dorsal radio-ulnar ligament"))},
    "promieniowo_nadgarstkowy": {
        "torebka_nadgarstka": ("t", _("Articular capsule of radiocarpal joint")), "w_promieniowo_nadgarstkowe_dloniowe": ("w", _("Radiocapitate ligament; Radioscaphocapitate ligament")),
        "w_lokciowo_nadgarstkowe_dloniowe": ("w", _("Ulnocapitate ligament; Ulnolunate ligament; Ulnopisiform ligament; Ulnotriquetral ligament")),
        "w_promieniowo_nadgarstkowe_grzbietowe": ("w", _("Dorsal radiocarpal ligament")), "w_lokciowo_nadgarstkowe_grzbietowe": ("w", _("Dorsal ulnocarpal ligament")),
        "w_poboczne_promieniowe_nadgarstka": ("w", _("Radial collateral ligament of wrist joint")), "w_poboczne_lokciowe_nadgarstka": ("w", _("Ulnar collateral ligament of wrist joint"))},
    "miedzynadgarstkowe": {
        "w_lodeczkowato_ksiezycowate": ("w", _("Scapholunate interosseous ligament")), "w_ksiezycowato_trojgraniaste": ("w", _("Lunotriquetral interosseous ligament")),
        "w_miedzykostne_nadgarstka": ("w", _("Capitohamate interosseous ligament; Trapeziotrapezoidal interosseous ligament; Trapezoideocapitate interosseous ligament")),
        "w_miedzynadgarstkowe_grzbietowe": ("w", _("Dorsal intercarpal ligaments; Dorsal scaphotriquetral ligament")),
        "w_miedzynadgarstkowe_dloniowe": ("w", _("Palmar capitohamate ligament; Palmar lunotriquetral ligament; Palmar scaphotriquetral ligament; Palmar trapezoideocapitate ligament; Scaphocapitate ligament; Scaphotrapeziotrapezoidal ligament; Triquetrocapitate ligament; Triquetrohamate ligament")),
        "w_promieniste_nadgarstka": ("w", _("Radiate carpal ligament")), "w_grochowate": ("w", _("Pisohamate ligament; Pisometacarpal ligament; Pisotriquetral ligament"))},
    "nadgarstkowo_srodreczne": {
        "torebka_kciuka": ("t", _("fizjo torebka kciuka")), "w_nadgarstkowo_srodreczne_grzbietowe": ("w", _("Dorsal carpometacarpal ligaments")), "w_nadgarstkowo_srodreczne_dloniowe": ("w", _("Palmar carpometacarpal ligaments")),
        "w_srodreczne": ("w", _("Dorsal metacarpal ligaments; Palmar metacarpal ligaments; Interosseous metacarpal ligaments")), "w_poprzeczne_srodrecza": ("w", _("Deep transverse metacarpal ligament"))},
    "palcow_reki": {
        "torebki_srodreczno_paliczkowe": ("t", _("Articular capsules of metacarpophalangeal joints")), "w_poboczne_srodreczno_paliczkowe": ("w", _("Collateral metacarpophalangeal ligaments")),
        "torebki_miedzypaliczkowe_reki": ("t", _("Articular capsules of proximal interphalangeal joints; Articular capsules of distal interphalangeal joints")), "w_poboczne_miedzypaliczkowe_reki": ("w", _("Collateral interphalangeal ligaments of hand")),
        "w_dloniowe_palcow": ("c", _("Palmar interphalangeal ligaments"))},
    # Miednica i konczyna dolna
    "spojenie_lonowe_polaczenia": {"w_lonowe_gorne": ("w", _("Superior pubic ligament")), "w_lonowe_dolne": ("w", _("Inferior pubic ligament")), "blona_zaslonowa": ("b", _("Obturator membrane"))},
    "krzyzowo_biodrowy": {
        "w_krzyzowo_biodrowe_przednie": ("w", _("Anterior sacro-iliac ligament")), "w_krzyzowo_biodrowe_tylne": ("w", _("Posterior sacro-iliac ligament")), "w_krzyzowo_biodrowe_miedzykostne": ("w", _("Interosseous sacro-iliac ligament")),
        "w_biodrowo_ledzwiowe": ("w", _("Iliolumbar ligament")), "w_krzyzowo_guzowe": ("w", _("Sacrotuberous ligament")), "w_krzyzowo_kolcowe": ("w", _("Sacrospinous ligament")), "w_krzyzowo_guziczne": ("w", _("Intercornual ligament"))},
    "biodrowy": {
        "torebka_biodrowa": ("t", _("Articular capsule of hip joint")), "obrabek_panewki_biodra": ("c", _("Acetabular labrum")), "w_biodrowo_udowe": ("w", _("Descending part of iliofemoral ligament; Transverse part of iliofemoral ligament")),
        "w_lonowo_udowe": ("w", _("Pubofemoral ligament")), "w_kulszowo_udowe": ("w", _("Ischiofemoral ligament")), "w_glowy_udowej": ("w", _("Ligament of head of femur")),
        "w_poprzeczne_panewki": ("w", _("Transverse acetabular ligament")), "wedzidelka_torebki": ("w", _("Frenula capsulae"))},
    "kolanowy": {
        "torebka_kolana": ("t", _("Articular capsule of knee joint")), "w_rzepki": ("w", _("fizjo wiezadlo rzepki")), "w_poboczne_piszczelowe": ("w", _("Superficial part of tibial collateral ligament; Deep part of tibial collateral ligament")),
        "w_poboczne_strzalkowe": ("w", _("Fibular collateral ligament")), "w_podkolanowe_skosne": ("w", _("Oblique popliteal ligament")), "w_podkolanowe_lukowate": ("w", _("Arcuate popliteal ligament; Popliteofibular ligament")),
        "troczki_rzepki": ("r", _("Medial patellar retinaculum; Lateral patellar retinaculum")), "cialo_tluszczowe": ("l", _("Infrapatellar fat pad"))},
    "kolano_wewnatrz": {
        "w_krzyzowe_przednie": ("w", _("Anterior cruciate ligament")), "w_krzyzowe_tylne": ("w", _("Posterior cruciate ligament")), "lakotka_przysrodkowa": ("c", _("Medial meniscus")), "lakotka_boczna": ("c", _("Lateral meniscus")),
        "w_poprzeczne_kolana": ("w", _("Transverse ligament of knee")),
        "w_lakotkowo_piszczelowe": ("w", _("Anterior meniscotibial ligament (Lateral meniscus); Anterior meniscotibial ligament (Medial meniscus); Posterior meniscotibial ligament (Lateral meniscus); Posterior meniscotibial ligament (Medial meniscus)")),
        "w_lakotkowo_rzepkowe": ("w", _("Meniscopatellar ligament"))},
    "piszczelowo_strzalkowe": {
        "torebka_strzalki": ("t", _("Articular capsule of superior tibiofibular joint")), "w_glowy_strzalki": ("w", _("Anterior ligament of fibular head; Posterior ligament of fibular head")), "blona_goleni": ("b", _("Interosseous membrane of leg")),
        "w_piszczelowo_strzalkowe_przednie": ("w", _("Anterior tibiofibular ligament")), "w_piszczelowo_strzalkowe_tylne": ("w", _("Posterior tibiofibular ligament; Transverse tibiofibular ligament"))},
    "skokowy_gorny": {
        "torebka_skokowa": ("t", _("fizjo torebka skokowa")), "w_skokowo_strzalkowe_przednie": ("w", _("Anterior talofibular ligament")), "w_pietowo_strzalkowe": ("w", _("Calcaneofibular ligament")),
        "w_skokowo_strzalkowe_tylne": ("w", _("Posterior talofibular ligament")), "w_trojgraniaste": ("w", _("Tibionavicular ligament; Tibiocalcaneal ligament; Posterior tibiotalar ligament"))},
    "skokowy_dolny": {
        "w_skokowo_pietowe_miedzykostne": ("w", _("Talocalcaneal interosseous ligament")), "w_skokowo_pietowe": ("w", _("Lateral talocalcaneal ligament; Medial talocalcaneal ligament; Posterior talocalcaneal ligament; Anterior talocalcaneal ligament")),
        "w_skokowo_lodkowe": ("w", _("Talonavicular ligament")), "w_sprezynowe": ("w", _("Plantar calcaneonavicular ligament"))},
    "stepu": {
        "w_rozdwojone": ("w", _("Calcaneonavicular ligament; Calcaneocuboid ligament")), "w_podeszwowe_dlugie": ("w", _("Long plantar ligament")), "w_pietowo_szescienne_podeszwowe": ("w", _("Plantar calcaneocuboid ligament")),
        "w_pietowo_szescienne_grzbietowe": ("w", _("Dorsal calcaneocuboid ligament")), "w_stepu_grzbietowe": ("w", _("Dorsal cuboideonavicular ligament; Dorsal cuneocuboid ligament; Dorsal cuneonavicular ligaments; Dorsal intercuneiform ligaments")),
        "w_stepu_podeszwowe": ("w", _("Plantar cuboideonavicular ligament; Plantar cuneocuboid ligament; Plantar cuneonavicular ligaments; Plantar intercuneiform ligaments")),
        "w_stepu_miedzykostne": ("w", _("Cuneocuboid interosseous ligament; Intercuneiform interosseous ligaments"))},
    "stepowo_srodstopne": {
        "w_stepowo_srodstopne_grzbietowe": ("w", _("Dorsal tarsometatarsal ligaments")), "w_stepowo_srodstopne_podeszwowe": ("w", _("Plantar tarsometatarsal ligaments")), "w_lisfranka": ("w", _("Cuneometatarsal interosseous ligaments")),
        "w_srodstopia": ("w", _("Dorsal metatarsal ligaments; Plantar metatarsal ligaments; Metatarsal interosseous ligaments")), "w_poprzeczne_srodstopia": ("w", _("Deep transverse metatarsal ligament"))},
    "palcow_stopy": {
        "torebki_srodstopno_paliczkowe": ("t", _("Articular capsules of metatarsophalangeal joints")), "w_poboczne_srodstopno_paliczkowe": ("w", _("Collateral metatarsophalangeal ligaments")),
        "w_podeszwowe_palcow": ("c", _("Plantar metatarsophalangeal ligaments; Plantar interphalangeal ligaments")),
        "torebki_miedzypaliczkowe_stopy": ("t", _("Articular capsules of proximal interphalangeal joints of foot; Articular capsules of distal interphalangeal joints of foot; Articular capsule of interphalangeal joint of great toe")),
        "w_poboczne_miedzypaliczkowe_stopy": ("w", _("Collateral interphalangeal ligaments of foot")), "w_miedzytrzeszczkowe": ("w", _("Intersesamoid ligament"))},
    # Kaletki maziowe
    "kaletki_barku": {
        "k_podbarkowa": ("k", _("Subacromial bursa")), "k_podnaramienna": ("k", _("Subdeltoid bursa")), "k_barkowa_podskorna": ("k", _("Subcutaneous acromial bursa")), "k_kruczo_ramienna": ("k", _("Coracobrachial bursa")),
        "k_podgrzebieniowego": ("k", _("Subtendinous bursa of infraspinatus muscle")), "k_oblego_wiekszego": ("k", _("Subtendinous bursa of teres major muscle")), "k_czworobocznego": ("k", _("Subtendinous bursa of trapezius muscle"))},
    "kaletki_lokcia": {"k_wyrostka_lokciowego": ("k", _("fizjo kaletka lokcia")), "k_dwuglowego_ramienia": ("k", _("Bicipitoradial bursa")), "k_trojglowego_ramienia": ("k", _("Subtendinous bursa of triceps brachii muscle"))},
    "kaletki_biodra": {
        "k_kretarzowa_podskorna": ("k", _("Subcutaneous trochanteric bursa")), "k_kretarzowa_wielkiego": ("k", _("Trochanteric bursa of gluteus maximus muscle")), "k_kretarzowa_sredniego": ("k", _("Trochanteric bursa of gluteus medius muscle")),
        "k_kretarzowa_malego": ("k", _("Trochanteric bursa of gluteus minimus muscle")), "k_miedzymiesniowe": ("k", _("Intermuscular gluteal bursae")), "k_kulszowa": ("k", _("Sciatic bursa of gluteus maximus muscle")),
        "k_zaslaniacza": ("k", _("Sciatic bursa of obturator internus; Subtendinous bursa of obturator internus")), "k_gruszkowatego": ("k", _("Bursa of piriformis muscle")), "k_dwuglowego_uda_gorna": ("k", _("Superior bursa of biceps femoris muscle")),
        "k_biodrowo_lonowa": ("k", _("(Iliopectineal bursa)")), "k_biodrowego": ("k", _("Subtendinous bursa of iliacus muscle"))},
    "kaletki_kolana": {
        "k_nadrzepkowa": ("k", _("Suprapatellar bursa")), "k_przedrzepkowe": ("k", _("Subcutaneous prepatellar bursa; Subfacial prepatellar bursa; Subtendinous prepatellar bursa")), "k_podrzepkowa_podskorna": ("k", _("Subcutaneous infrapatellar bursa")),
        "k_podrzepkowa_gleboka": ("k", _("Deep infrapatellar bursa")), "k_guzowatosci": ("k", _("Subcutaneous bursa of tuberosity of tibia")), "k_gesia": ("k", _("Anserine bursa")), "k_krawieckiego": ("k", _("Subtendinous bursa of sartorius muscle")),
        "k_polbloniastego": ("k", _("Semimembranosus bursa")), "k_brzuchatego": ("k", _("Lateral subtendinous bursa of gastrocnemius muscle; Medial subtendinous bursa of gastrocnemius muscle")), "k_dwuglowego_uda_dolna": ("k", _("Inferior subtendinous bursa of biceps femoris muscle"))},
    "kaletki_stopy": {
        "k_kostek": ("k", _("Subcutaneous bursa of lateral malleolus; Subcutaneous bursa of medial malleolus")), "k_pietowa_podskorna": ("k", _("Subcutaneous calcaneal bursa")), "k_sciegna_pietowego": ("k", _("Subtendinous calcaneal bursa")),
        "k_piszczelowego_przedniego": ("k", _("Subtendinous bursa of tibialis anterior"))},
    # Troczki i pochewki sciegien
    "kanal_nadgarstka": {
        "troczek_zginaczy": ("r", _("fizjo troczek zginaczy")), "w_dloniowe_nadgarstka": ("b", _("Flexor retinaculum of wrist")), "pochewka_zginaczy": ("p", _("Common flexor tendon sheath")), "pochewki_palcow": ("p", _("Synovial sheaths of digits of hand")),
        "bloczki_palcow": ("r", _("Cruciform part of fibrous sheath of digit of hand"))},
    "pochewki_prostownikow": {
        "troczek_prostownikow": ("r", _("Extensor retinaculum of wrist")), "pochewka_odwodziciela_kciuka": ("p", _("Tendon sheath - abd. pollicis longus - ext. pollicis brevis")),
        "pochewka_prostownikow_nadgarstka": ("p", _("Tendon sheath of extensors carpi radialis")), "pochewka_prostownika_palcow": ("p", _("Tendon sheath of extensor digitorum and extensor indicis"))},
    "pochewki_stopy": {
        "troczek_prostownikow_gorny": ("r", _("Superior extensor retinaculum of ankle")), "troczek_prostownikow_dolny": ("r", _("Inferior extensor retinaculum of ankle")), "troczki_strzalkowe": ("r", _("Superior fibular retinaculum; Inferior fibular retinaculum")),
        "pochewka_piszczelowego_przedniego": ("p", _("Tendon sheath of tibialis anterior")), "pochewka_prostownika_palcow_stopy": ("p", _("Tendon sheath of extensor digitorum longus")),
        "pochewki_strzalkowe": ("p", _("Common tendon sheath of fibularis muscles; Plantar tendon sheath of fibularis longus muscle"))},
    "kanal_stepu": {
        "troczek_zginaczy_stopy": ("r", _("Flexor retinaculum of ankle")), "pochewka_piszczelowego_tylnego": ("p", _("Tendon sheath of tibialis posterior muscle")), "pochewka_zginacza_palcow_stopy": ("p", _("Tendon sheath of flexor digitorum longus")),
        "pochewka_zginacza_palucha": ("p", _("Tendon sheath of flexor hallucis longus"))},
    # Powiezie
    "powiez_glowy_szyi": {"powiez_skroniowa": ("f", _("Superficial layer of temporal fascia")), "powiez_zwacza": ("f", _("Masseteric fascia")), "powiez_szyjna": ("f", _("Superficial investing cervical fascia")), "czepiec_sciegnisty": ("tlo", [])},
    "powiez_klatki": {"powiez_piersiowa": ("f", _("Pectoral fascia")), "powiez_obojczykowo_piersiowa": ("f", _("Clavipectoral fascia")), "powiez_naramienna": ("f", _("Deltoid fascia"))},
    "powiez_piersiowo_ledzwiowa": {"blaszka_tylna": ("f", _("Posterior layer of thoracolumbar fascia")), "blaszka_srodkowa": ("f", _("Middle layer of thoracolumbar fascia")), "blaszka_przednia": ("f", _("Anterior layer of thoracolumbar fascia"))},
    "powiez_brzucha": {
        "powiez_brzucha_powierzchowna": ("f", _("Investing abdominal fascia")), "powiez_poprzeczna": ("f", _("Transversalis fascia")), "powiez_przepony": ("f", _("Diaphragmatic fascia")),
        "w_pachwinowe": ("g", _("Inguinal ligament")), "kresa_biala": ("tlo", [])},
    "powiez_miednicy": {
        "powiez_biodrowo_ledzwiowa": ("f", _("Iliopsoas fascia")), "luk_biodrowo_lonowy": ("g", _("Iliopectineal arch")), "powiez_gruszkowatego": ("f", _("Piriformis fascia")), "luk_dzwigacza": ("g", _("Tendinous arch of levator ani"))},
    "powiez_konczyny_gornej": {
        "powiez_ramienia": ("f", _("Brachial fascia")), "przegrody_ramienia": ("g", _("Lateral intermuscular septum of arm; Medial intermuscular septum of arm")), "powiez_przedramienia": ("f", _("Antebrachial fascia")),
        "powiez_grzbietu_reki": ("f", _("Dorsal fascia of hand")), "rozciegno_dloniowe": ("g", _("Palmar aponeurosis; Superficial transverse metacarpal ligament"))},
    "powiez_uda": {
        "powiez_szeroka": ("f", _("Fascia lata")), "pasmo_biodrowo_piszczelowe": ("tlo", []), "przegroda_uda_boczna": ("g", _("Lateral femoral intermuscular septum")), "przegroda_uda_przysrodkowa": ("g", _("Medial femoral intermuscular septum"))},
    "powiez_goleni_stopy": {
        "powiez_podkolanowa": ("f", _("Popliteal fascia")), "powiez_goleni": ("f", _("Crural fascia")),
        "przegrody_goleni": ("g", _("Anterior intermuscular septum of leg; Posterior intermuscular septum of leg; Transverse intermuscular septum of leg")),
        "rozciegno_podeszwowe": ("tlo", []), "w_poprzeczne_powierzchowne_stopy": ("g", _("Superficial transverse metatarsal ligament"))},
}
# Czego z kolekcji stawow i powiezi celowo nie ma: powtorzenia innych czesci i chrzastka wzrostowa dziecka.
POMINIETE = _("Pubic symphysis; Triradiate cartilage; External anal sphincter; Iliocostalis colli muscle; Superior tarsus; Inferior tarsus")
