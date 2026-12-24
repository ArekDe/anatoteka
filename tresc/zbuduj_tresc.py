#!/usr/bin/env python3
"""Zrodlo tresci merytorycznej -> app/src/main/assets/tresc/{pl,en,es,de,ru}.json

Tresc napisana wlasnymi slowami. STATUS: szkic, wymaga sprawdzenia przez osobe
z wiedza medyczna. mP / mK to znaczniki miejsc przyczepow, a fun[0] to dzialanie glowne:
na ich podstawie quiz odrzuca odpowiedzi, ktore tez bylyby prawdziwe.

Oryginal jest po polsku. Tlumaczenia leza w tlumaczenia/<jezyk>.json jako {tekst polski: przeklad},
wiec po zmianie polskiego tekstu skrypt sam wypisze, czego brakuje w pozostalych jezykach.
"""
import fnmatch, json, pathlib, re, sys
sys.dont_write_bytecode = True
import kosci, miesnie_dolna, miesnie_tulow_glowa, naczynia, narzady, nerwy, polaczenia

REGIONY = [("gorna", "Kończyna górna"), ("dolna", "Kończyna dolna"), ("tulow", "Tułów"), ("glowa", "Głowa i szyja")]
GRUPY = [   # id, nazwa, region
    ("grzbiet", "Grzbiet: mięśnie powierzchowne", "gorna"), ("klatka", "Klatka piersiowa: mięśnie obręczy barkowej", "gorna"), ("bark", "Bark", "gorna"), ("ramie", "Ramię", "gorna"),
    ("przedramie_przod", "Przedramię: grupa przednia", "gorna"), ("przedramie_bok", "Przedramię: grupa boczna", "gorna"),
    ("przedramie_tyl", "Przedramię: grupa tylna", "gorna"), ("klab", "Ręka: kłąb kciuka", "gorna"),
    ("klebik", "Ręka: kłębik", "gorna"), ("srodrecze", "Ręka: śródręcze", "gorna"),
    ("biodro", "Biodro i pośladek", "dolna"), ("udo_przod", "Udo: grupa przednia", "dolna"), ("udo_przysr", "Udo: grupa przyśrodkowa", "dolna"), ("udo_tyl", "Udo: grupa tylna", "dolna"),
    ("golen_przod", "Goleń: grupa przednia", "dolna"), ("golen_bok", "Goleń: grupa boczna", "dolna"), ("golen_tyl", "Goleń: grupa tylna", "dolna"),
    ("stopa_grzbiet", "Stopa: grzbiet", "dolna"), ("stopa_podeszwa", "Stopa: podeszwa", "dolna"),
    ("grzbiet_gleboki", "Grzbiet: mięśnie głębokie", "tulow"), ("klatka_oddech", "Klatka piersiowa: mięśnie oddechowe", "tulow"), ("brzuch", "Brzuch", "tulow"), ("dno_miednicy", "Dno miednicy", "tulow"),
    ("podpotyliczne", "Mięśnie podpotyliczne", "glowa"), ("szyja_przod", "Szyja: mięśnie powierzchowne i pochyłe", "glowa"), ("szyja_gleboka", "Szyja: mięśnie przedkręgowe", "glowa"), ("gnykowe", "Mięśnie kości gnykowej", "glowa"),
    ("gardlo_krtan", "Gardło, krtań i język", "glowa"), ("zucie", "Mięśnie żucia", "glowa"), ("mimika", "Mięśnie mimiczne", "glowa"), ("oko", "Mięśnie oka", "glowa"), ("ucho", "Mięśnie ucha", "glowa"),
]
NERWY = {
    "dodatkowy": "nerw dodatkowy (XI)", "piersiowo_grzbietowy": "nerw piersiowo-grzbietowy",
    "grzbietowy_lopatki": "nerw grzbietowy łopatki", "piersiowy_boczny": "nerw piersiowy boczny",
    "piersiowy_przysrodkowy": "nerw piersiowy przyśrodkowy", "podobojczykowy": "nerw podobojczykowy",
    "piersiowy_dlugi": "nerw piersiowy długi", "pachowy": "nerw pachowy", "nadlopatkowy": "nerw nadłopatkowy",
    "podlopatkowy": "nerwy podłopatkowe", "miesniowo_skorny": "nerw mięśniowo-skórny",
    "promieniowy": "nerw promieniowy", "posrodkowy": "nerw pośrodkowy", "lokciowy": "nerw łokciowy",
    # konczyna dolna
    "splot_ledzwiowy": "gałęzie splotu lędźwiowego", "udowy": "nerw udowy", "zaslonowy": "nerw zasłonowy", "posladkowy_gorny": "nerw pośladkowy górny", "posladkowy_dolny": "nerw pośladkowy dolny",
    "krotkie_biodra": "nerwy krótkich mięśni biodra", "piszczelowy": "nerw piszczelowy", "strzalkowy_wspolny": "nerw strzałkowy wspólny", "strzalkowy_gleboki": "nerw strzałkowy głęboki",
    "strzalkowy_powierzchowny": "nerw strzałkowy powierzchowny", "podeszwowy_przysrodkowy": "nerw podeszwowy przyśrodkowy", "podeszwowy_boczny": "nerw podeszwowy boczny", "splot_krzyzowy": "gałęzie splotu krzyżowego",
    # tulow, szyja i glowa
    "galezie_tylne": "gałęzie tylne nerwów rdzeniowych", "podpotyliczny": "nerw podpotyliczny", "miedzyzebrowe": "nerwy międzyżebrowe", "przeponowy": "nerw przeponowy",
    "biodrowo_podbrzuszny": "nerw biodrowo-podbrzuszny", "biodrowo_pachwinowy": "nerw biodrowo-pachwinowy", "plciowo_udowy": "nerw płciowo-udowy", "sromowy": "nerw sromowy", "splot_szyjny": "gałęzie splotu szyjnego i nerwów szyjnych",
    "cz3": "nerw okoruchowy (III)", "cz4": "nerw bloczkowy (IV)", "cz5": "nerw trójdzielny (V)", "cz6": "nerw odwodzący (VI)", "cz7": "nerw twarzowy (VII)",
    "cz9": "nerw językowo-gardłowy (IX)", "cz10": "nerw błędny (X)", "cz12": "nerw podjęzykowy (XII)",
}
FUNKCJE = {
    "lopatka_unosi": "unoszenie łopatki", "lopatka_obniza": "obniżanie łopatki", "lopatka_cofa": "cofanie (przywodzenie) łopatki",
    "lopatka_wysuwa": "wysuwanie łopatki do przodu i dociskanie jej do klatki piersiowej",
    "lopatka_przod_dol": "pociąganie łopatki do przodu i w dół",
    "lopatka_obrot_bok": "obrót łopatki kątem dolnym w bok", "lopatka_obrot_przysr": "obrót łopatki kątem dolnym przyśrodkowo",
    "obojczyk_stabilizuje": "stabilizacja i obniżanie obojczyka",
    "ramie_odwodzi": "odwodzenie ramienia", "ramie_przywodzi": "przywodzenie ramienia", "ramie_zgina": "zginanie ramienia",
    "ramie_prostuje": "prostowanie ramienia", "ramie_rot_wew": "rotacja wewnętrzna ramienia", "ramie_rot_zew": "rotacja zewnętrzna ramienia",
    "bark_stabilizuje": "stabilizacja głowy kości ramiennej w panewce",
    "lokiec_zgina": "zginanie w stawie łokciowym", "lokiec_prostuje": "prostowanie w stawie łokciowym",
    "przedramie_nawraca": "nawracanie przedramienia", "przedramie_odwraca": "odwracanie przedramienia",
    "nadgarstek_zgina": "zginanie nadgarstka", "nadgarstek_prostuje": "prostowanie nadgarstka",
    "nadgarstek_prom": "odwodzenie promieniowe nadgarstka", "nadgarstek_lok": "odwodzenie łokciowe nadgarstka",
    "palce_pip": "zginanie palców II–V w stawach międzypaliczkowych bliższych",
    "palce_dip": "zginanie palców II–V w stawach międzypaliczkowych dalszych",
    "palce_mcp": "zginanie palców w stawach śródręczno-paliczkowych", "palce_prostuje": "prostowanie palców II–V",
    "palce_lum": "zginanie w stawach śródręczno-paliczkowych z prostowaniem w międzypaliczkowych",
    "palce_odwodzi": "odwodzenie palców od osi palca III", "palce_przywodzi": "przywodzenie palców do osi palca III",
    "wskaziciel_prostuje": "samodzielne prostowanie palca wskazującego",
    "maly_prostuje": "samodzielne prostowanie palca małego", "maly_odwodzi": "odwodzenie palca małego",
    "maly_zgina": "zginanie palca małego w stawie śródręczno-paliczkowym", "maly_przeciwstawia": "przeciwstawianie palca małego",
    "klebik_skora": "marszczenie skóry nad kłębikiem",
    "kciuk_ip": "zginanie kciuka w stawie międzypaliczkowym", "kciuk_mcp": "zginanie kciuka w stawie śródręczno-paliczkowym",
    "kciuk_odwodzi": "odwodzenie kciuka", "kciuk_przywodzi": "przywodzenie kciuka", "kciuk_przeciwstawia": "przeciwstawianie kciuka",
    "kciuk_prost_mcp": "prostowanie kciuka w stawie śródręczno-paliczkowym", "kciuk_prost_ip": "prostowanie kciuka w stawie międzypaliczkowym",
    # biodro i kolano
    "biodro_zgina": "zginanie uda w stawie biodrowym", "biodro_prostuje": "prostowanie uda w stawie biodrowym", "biodro_odwodzi": "odwodzenie uda", "biodro_przywodzi": "przywodzenie uda",
    "biodro_rot_zew": "rotacja zewnętrzna uda", "biodro_rot_wew": "rotacja wewnętrzna uda", "miednica_stabilizuje": "utrzymanie miednicy poziomo podczas stania na jednej nodze",
    "miednica_tyl": "tyłopochylenie miednicy", "miednica_unosi": "unoszenie miednicy po swojej stronie",
    "kolano_zgina": "zginanie w stawie kolanowym", "kolano_prostuje": "prostowanie w stawie kolanowym", "kolano_rot_wew": "rotacja wewnętrzna goleni przy zgiętym kolanie",
    "kolano_rot_zew": "rotacja zewnętrzna goleni przy zgiętym kolanie", "kolano_odblok": "odblokowanie wyprostowanego kolana na początku zginania",
    "torebka_kolana": "podciąganie torebki stawu kolanowego podczas prostowania",
    # stopa
    "stopa_grzb": "zginanie grzbietowe stopy", "stopa_podesz": "zginanie podeszwowe stopy", "stopa_odwraca": "odwracanie stopy (inwersja)", "stopa_nawraca": "nawracanie stopy (ewersja)", "luk_stopy": "podtrzymywanie łuków stopy",
    "palce_st_prostuje": "prostowanie palców stopy II–V", "palce_st_dal": "zginanie palców stopy II–V w stawach międzypaliczkowych dalszych", "palce_st_srod": "zginanie palców stopy II–V w stawach międzypaliczkowych bliższych",
    "palce_st_lum": "zginanie palców stopy w stawach śródstopno-paliczkowych z prostowaniem w międzypaliczkowych", "palce_st_odwodzi": "odwodzenie palców stopy od osi palca II", "palce_st_przywodzi": "przywodzenie palców stopy do osi palca II",
    "paluch_prostuje": "prostowanie palucha", "paluch_zgina": "zginanie palucha w stawie międzypaliczkowym", "paluch_mtp": "zginanie palucha w stawie śródstopno-paliczkowym", "paluch_odwodzi": "odwodzenie palucha", "paluch_przywodzi": "przywodzenie palucha",
    "maly_st_odwodzi": "odwodzenie małego palca stopy", "maly_st_zgina": "zginanie małego palca stopy w stawie śródstopno-paliczkowym",
    # kregoslup, glowa i szyja
    "kreg_zgina": "zginanie tułowia do przodu", "kreg_prostuje": "prostowanie kręgosłupa", "kreg_bok": "zginanie tułowia w bok", "kreg_rot_ta": "rotacja tułowia w swoją stronę", "kreg_rot_przeciw": "rotacja kręgosłupa w przeciwną stronę",
    "kreg_stabilizuje": "stabilizacja kręgosłupa", "glowa_prostuje": "prostowanie głowy", "glowa_zgina": "zginanie głowy do przodu", "glowa_rot_ta": "rotacja głowy w swoją stronę", "glowa_rot_przeciw": "rotacja głowy w przeciwną stronę",
    "glowa_bok": "zginanie głowy w bok", "glowa_stabilizuje": "stabilizacja stawów szczytowo-potylicznych", "szyja_prostuje": "prostowanie szyi", "szyja_zgina": "zginanie szyi do przodu", "szyja_bok": "zginanie szyi w bok",
    "szyja_rot_ta": "rotacja szyi w swoją stronę", "szyja_stabilizuje": "stabilizacja szyjnego odcinka kręgosłupa", "szyja_skora": "napinanie skóry szyi",
    # oddychanie, brzuch i dno miednicy
    "wdech": "udział we wdechu", "wydech": "udział w wydechu", "zebra_unosi": "unoszenie żeber", "zebra_obniza": "obniżanie żeber", "tlocznia": "napinanie tłoczni brzusznej", "kresa_napina": "napinanie kresy białej",
    "dno_podpiera": "podpieranie narządów miednicy", "dno_zamyka": "zamykanie odbytu", "cewka_zamyka": "zamykanie cewki moczowej", "jadro_unosi": "unoszenie jądra",
    # zucie, polykanie i glos
    "zuchwa_unosi": "unoszenie żuchwy (zaciskanie zębów)", "zuchwa_opuszcza": "opuszczanie żuchwy (otwieranie ust)", "zuchwa_wysuwa": "wysuwanie żuchwy do przodu", "zuchwa_cofa": "cofanie żuchwy", "zuchwa_bok": "przesuwanie żuchwy w bok",
    "gnyk_unosi": "unoszenie kości gnykowej", "gnyk_obniza": "obniżanie kości gnykowej", "krtan_unosi": "unoszenie krtani", "krtan_obniza": "obniżanie krtani", "polykanie": "przesuwanie kęsa podczas połykania", "podniebienie_unosi": "unoszenie i napinanie podniebienia miękkiego", "gardlo_unosi": "unoszenie gardła",
    "glos_napina": "napinanie fałdów głosowych (podwyższanie głosu)", "glos_porusza": "zwieranie i rozwieranie fałdów głosowych", "jezyk_porusza": "ruchy języka", "jezyk_ksztalt": "zmienianie kształtu języka",
    # twarz, oko i ucho
    "brwi_unosi": "unoszenie brwi i marszczenie czoła", "brwi_marszczy": "ściąganie brwi", "powieki_zamyka": "zamykanie powiek", "nos_marszczy": "marszczenie nasady nosa", "nozdrza": "poruszanie skrzydłami nosa", "usta_zamyka": "zamykanie i wysuwanie ust",
    "warga_unosi": "unoszenie górnej wargi", "warga_dolna": "obniżanie dolnej wargi", "kacik_unosi": "unoszenie kącika ust", "kacik_bok": "pociąganie kącika ust w bok", "kacik_obniza": "obniżanie kącika ust", "policzek": "dociskanie policzka do zębów",
    "broda": "unoszenie skóry bródki i wysuwanie dolnej wargi", "galka_porusza": "zwracanie oka w górę, w dół i na boki", "galka_skosnie": "obracanie oka i zwracanie go skośnie w dół lub w górę", "powieka_unosi": "unoszenie górnej powieki",
    "ucho_porusza": "poruszanie małżowiną uszną", "kosteczki_napina": "tłumienie drgań kosteczek słuchowych",
}
# Nerw -> sploty i pnie, od ktorych odchodzi: w quizie takze bylyby prawdziwa odpowiedzia.
NERWY_SZERSZE = {
    **{n: ["splot_ledzwiowy"] for n in "udowy zaslonowy biodrowo_podbrzuszny biodrowo_pachwinowy plciowo_udowy".split()},
    **{n: ["splot_krzyzowy"] for n in "posladkowy_gorny posladkowy_dolny krotkie_biodra piszczelowy strzalkowy_wspolny sromowy".split()},
    **{n: ["strzalkowy_wspolny", "splot_krzyzowy"] for n in ("strzalkowy_gleboki", "strzalkowy_powierzchowny")},
    **{n: ["piszczelowy", "splot_krzyzowy"] for n in ("podeszwowy_przysrodkowy", "podeszwowy_boczny")},
    "podpotyliczny": ["galezie_tylne", "splot_szyjny"], "przeponowy": ["splot_szyjny"], "dodatkowy": ["splot_szyjny"], "galezie_tylne": ["splot_szyjny", "splot_ledzwiowy"], "grzbietowy_lopatki": ["splot_szyjny"],
}
# Dzialania tak bliskie, ze w quizie nie moga stac obok siebie jako rozne odpowiedzi.
FUNKCJE_POKREWNE = [x.split() for x in (
    "kreg_prostuje szyja_prostuje glowa_prostuje", "kreg_zgina szyja_zgina glowa_zgina", "kreg_bok szyja_bok glowa_bok miednica_unosi", "kreg_rot_przeciw glowa_rot_przeciw", "kreg_rot_ta szyja_rot_ta glowa_rot_ta",
    "kreg_stabilizuje szyja_stabilizuje glowa_stabilizuje", "wdech zebra_unosi", "wydech zebra_obniza tlocznia", "tlocznia kreg_zgina kresa_napina", "dno_podpiera dno_zamyka cewka_zamyka", "galka_porusza galka_skosnie",
    "warga_unosi kacik_unosi kacik_bok", "warga_dolna kacik_obniza szyja_skora", "paluch_mtp paluch_zgina", "palce_st_srod palce_st_dal palce_st_lum", "maly_st_zgina palce_st_lum", "brwi_marszczy nos_marszczy", "nozdrza nos_marszczy",
    "krtan_unosi gardlo_unosi polykanie gnyk_unosi podniebienie_unosi", "gnyk_obniza krtan_obniza", "miednica_tyl kreg_zgina biodro_prostuje", "miednica_stabilizuje biodro_odwodzi", "usta_zamyka warga_dolna broda", "policzek usta_zamyka",
    "stopa_grzb palce_st_prostuje paluch_prostuje", "stopa_podesz palce_st_dal paluch_zgina", "palce_pip palce_dip", "palce_prostuje wskaziciel_prostuje maly_prostuje",
    "torebka_kolana kolano_prostuje", "jezyk_ksztalt jezyk_porusza",
)]
M = []
def m(id, pl, lat, grupa, P, K, nerwy, nerw_opis, korz, fun, uwagi, mP, mK, rys=""):
    M.append(dict(id=id, pl=pl, lat=lat, grupa=grupa, poczatek=P, koniec=K, nerwy=nerwy.split(), nerwOpis=nerw_opis,
                  korzenie=korz, funkcje=fun.split(), uwagi=uwagi, mP=mP.split(), mK=mK.split(), rysUwaga=rys))

# ---------------- GRZBIET
m("czworoboczny", "Mięsień czworoboczny", "m. trapezius", "grzbiet",
  ["kresa karkowa górna i guzowatość potyliczna zewnętrzna", "więzadło karkowe", "wyrostki kolczyste C7–Th12"],
  ["część zstępująca: koniec barkowy obojczyka", "część poprzeczna: wyrostek barkowy łopatki", "część wstępująca: grzebień łopatki"],
  "dodatkowy", "nerw dodatkowy (XI) oraz gałęzie splotu szyjnego", "XI, C3–C4",
  "lopatka_cofa lopatka_unosi lopatka_obniza lopatka_obrot_bok",
  "Część zstępująca unosi, poprzeczna cofa, a wstępująca obniża łopatkę. Razem z zębatym przednim obraca ją przy unoszeniu ramienia ponad poziom.",
  "potylica kolczyste", "obojczyk_bok wyr_barkowy grzebien_lopatki")
m("najszerszy_grzbietu", "Mięsień najszerszy grzbietu", "m. latissimus dorsi", "grzbiet",
  ["wyrostki kolczyste Th7–L5 i kość krzyżowa (przez powięź piersiowo-lędźwiową)", "grzebień biodrowy", "żebra X–XII", "kąt dolny łopatki (zmiennie)"],
  ["grzebień guzka mniejszego i dno bruzdy międzyguzkowej kości ramiennej"],
  "piersiowo_grzbietowy", "nerw piersiowo-grzbietowy", "C6–C8", "ramie_prostuje ramie_przywodzi ramie_rot_wew",
  "Podciąga tułów przy ustalonych ramionach. Pomaga przy kaszlu i nasilonym wydechu.",
  "kolczyste biodro zebra kat_dolny", "guzek_mn_grzebien")
m("dzwigacz_lopatki", "Mięsień dźwigacz łopatki", "m. levator scapulae", "grzbiet",
  ["guzki tylne wyrostków poprzecznych C1–C4"], ["kąt górny i górna część brzegu przyśrodkowego łopatki"],
  "grzbietowy_lopatki", "nerw grzbietowy łopatki oraz gałęzie nerwów szyjnych", "C3–C5",
  "lopatka_unosi lopatka_obrot_przysr", "Przy ustalonej łopatce zgina szyję w bok.", "poprzeczne_c", "brzeg_przysr")
m("rownolegloboczny_wiekszy", "Mięsień równoległoboczny większy", "m. rhomboideus major", "grzbiet",
  ["wyrostki kolczyste Th1–Th4 (wg części źródeł Th2–Th5)"], ["brzeg przyśrodkowy łopatki poniżej grzebienia"],
  "grzbietowy_lopatki", "nerw grzbietowy łopatki", "C4–C5", "lopatka_cofa lopatka_unosi lopatka_obrot_przysr",
  "Przyciąga łopatkę do kręgosłupa i dociska ją do klatki piersiowej.", "kolczyste", "brzeg_przysr")
m("rownolegloboczny_mniejszy", "Mięsień równoległoboczny mniejszy", "m. rhomboideus minor", "grzbiet",
  ["wyrostki kolczyste C6–C7 (wg części źródeł C7–Th1)"], ["brzeg przyśrodkowy łopatki na wysokości grzebienia"],
  "grzbietowy_lopatki", "nerw grzbietowy łopatki", "C4–C5", "lopatka_cofa lopatka_unosi lopatka_obrot_przysr",
  "Działa razem z równoległobocznym większym.", "kolczyste", "brzeg_przysr")
# ---------------- KLATKA PIERSIOWA
m("piersiowy_wiekszy", "Mięsień piersiowy większy", "m. pectoralis major", "klatka",
  ["część obojczykowa: przyśrodkowa połowa obojczyka", "część mostkowo-żebrowa: mostek i chrząstki żeber II–VI", "część brzuszna: pochewka mięśnia prostego brzucha"],
  ["grzebień guzka większego kości ramiennej"], "piersiowy_boczny piersiowy_przysrodkowy", "nerwy piersiowe: boczny i przyśrodkowy", "C5–Th1",
  "ramie_przywodzi ramie_rot_wew ramie_zgina", "Zgina ramię głównie część obojczykowa. Przy ustalonych ramionach pomaga we wdechu.",
  "obojczyk_przysr mostek zebra", "guzek_wi_grzebien")
m("piersiowy_mniejszy", "Mięsień piersiowy mniejszy", "m. pectoralis minor", "klatka",
  ["żebra III–V"], ["wyrostek kruczy łopatki"], "piersiowy_przysrodkowy piersiowy_boczny", "nerw piersiowy przyśrodkowy (także gałązki bocznego)", "C6–Th1",
  "lopatka_przod_dol lopatka_obniza lopatka_obrot_przysr", "Przy ustalonej łopatce unosi żebra. Pod nim biegnie pęczek naczyniowo-nerwowy kończyny górnej.",
  "zebra", "wyr_kruczy")
m("podobojczykowy", "Mięsień podobojczykowy", "m. subclavius", "klatka",
  ["żebro I (na granicy z chrząstką)"], ["dolna powierzchnia obojczyka"], "podobojczykowy", "nerw podobojczykowy", "C5–C6",
  "obojczyk_stabilizuje", "Dociska obojczyk do mostka.", "zebra zebro1", "obojczyk_dol")
m("zebaty_przedni", "Mięsień zębaty przedni", "m. serratus anterior", "klatka",
  ["żebra I–IX"], ["brzeg przyśrodkowy łopatki (od strony żeber), kąt górny i kąt dolny"], "piersiowy_dlugi", "nerw piersiowy długi", "C5–C7",
  "lopatka_wysuwa lopatka_obrot_bok", "Uszkodzenie nerwu daje łopatkę skrzydłowatą i utrudnia unoszenie ramienia ponad poziom.",
  "zebra zebro1", "brzeg_przysr kat_dolny")
# ---------------- BARK
m("naramienny", "Mięsień naramienny", "m. deltoideus", "bark",
  ["część obojczykowa: boczna część obojczyka", "część barkowa: wyrostek barkowy", "część grzebieniowa: grzebień łopatki"],
  ["guzowatość naramienna kości ramiennej"], "pachowy", "nerw pachowy", "C5–C6",
  "ramie_odwodzi ramie_zgina ramie_prostuje ramie_rot_wew ramie_rot_zew",
  "Część przednia zgina i rotuje do wewnątrz, środkowa odwodzi, tylna prostuje i rotuje na zewnątrz.",
  "obojczyk_bok wyr_barkowy grzebien_lopatki", "guz_naramienna")
m("nadgrzebieniowy", "Mięsień nadgrzebieniowy", "m. supraspinatus", "bark",
  ["dół nadgrzebieniowy łopatki"], ["guzek większy kości ramiennej (powierzchnia górna)"], "nadlopatkowy", "nerw nadłopatkowy", "C5–C6",
  "ramie_odwodzi bark_stabilizuje", "Należy do stożka rotatorów. Jego ścięgno biegnie pod wyrostkiem barkowym i często ulega uszkodzeniu.",
  "dol_nad", "guzek_wi")
m("podgrzebieniowy", "Mięsień podgrzebieniowy", "m. infraspinatus", "bark",
  ["dół podgrzebieniowy łopatki"], ["guzek większy kości ramiennej (powierzchnia środkowa)"], "nadlopatkowy", "nerw nadłopatkowy", "C5–C6",
  "ramie_rot_zew bark_stabilizuje", "Należy do stożka rotatorów.", "dol_pod", "guzek_wi")
m("obly_mniejszy", "Mięsień obły mniejszy", "m. teres minor", "bark",
  ["brzeg boczny łopatki (część górna)"], ["guzek większy kości ramiennej (powierzchnia dolna)"], "pachowy", "nerw pachowy", "C5–C6",
  "ramie_rot_zew bark_stabilizuje ramie_przywodzi", "Należy do stożka rotatorów.", "brzeg_boczny", "guzek_wi")
m("obly_wiekszy", "Mięsień obły większy", "m. teres major", "bark",
  ["kąt dolny łopatki (powierzchnia grzbietowa)"], ["grzebień guzka mniejszego kości ramiennej"], "podlopatkowy", "nerw podłopatkowy dolny", "C5–C6",
  "ramie_przywodzi ramie_rot_wew ramie_prostuje", "Nie należy do stożka rotatorów. Współdziała z najszerszym grzbietu.", "kat_dolny brzeg_boczny", "guzek_mn_grzebien")
m("podlopatkowy", "Mięsień podłopatkowy", "m. subscapularis", "bark",
  ["dół podłopatkowy łopatki"], ["guzek mniejszy kości ramiennej"], "podlopatkowy", "nerwy podłopatkowe: górny i dolny", "C5–C6",
  "ramie_rot_wew bark_stabilizuje ramie_przywodzi", "Należy do stożka rotatorów i wzmacnia staw ramienny od przodu.", "dol_podlop", "guzek_mn")
# ---------------- RAMIE
m("dwuglowy_ramienia", "Mięsień dwugłowy ramienia", "m. biceps brachii", "ramie",
  ["głowa długa: guzek nadpanewkowy łopatki", "głowa krótka: wyrostek kruczy łopatki"],
  ["guzowatość kości promieniowej", "powięź przedramienia (przez rozcięgno)"], "miesniowo_skorny", "nerw mięśniowo-skórny", "C5–C6",
  "lokiec_zgina przedramie_odwraca ramie_zgina", "Najsilniej odwraca przedramię przy zgiętym łokciu.", "guzek_nadpan wyr_kruczy", "guz_promien")
m("ramienny", "Mięsień ramienny", "m. brachialis", "ramie",
  ["dolna połowa przedniej powierzchni kości ramiennej"], ["guzowatość kości łokciowej i wyrostek dziobiasty"], "miesniowo_skorny",
  "nerw mięśniowo-skórny (część boczna także z nerwu promieniowego)", "C5–C6", "lokiec_zgina",
  "Zgina łokieć niezależnie od ustawienia przedramienia.", "ramienna_przod", "guz_lokc")
m("kruczo_ramienny", "Mięsień kruczo-ramienny", "m. coracobrachialis", "ramie",
  ["wyrostek kruczy łopatki"], ["powierzchnia przyśrodkowa trzonu kości ramiennej"], "miesniowo_skorny", "nerw mięśniowo-skórny", "C5–C7",
  "ramie_zgina ramie_przywodzi", "Zwykle przebija go nerw mięśniowo-skórny.", "wyr_kruczy", "ramienna_przysr")
m("trojglowy_ramienia", "Mięsień trójgłowy ramienia", "m. triceps brachii", "ramie",
  ["głowa długa: guzek podpanewkowy łopatki", "głowa boczna: tylna powierzchnia kości ramiennej powyżej bruzdy nerwu promieniowego", "głowa przyśrodkowa: tylna powierzchnia kości ramiennej poniżej tej bruzdy"],
  ["wyrostek łokciowy kości łokciowej"], "promieniowy", "nerw promieniowy", "C6–C8", "lokiec_prostuje ramie_prostuje ramie_przywodzi",
  "Na staw ramienny działa tylko głowa długa.", "guzek_podpan ramienna_tyl", "wyr_lokciowy")
m("lokciowy", "Mięsień łokciowy", "m. anconeus", "ramie",
  ["nadkłykieć boczny kości ramiennej (od tyłu)"], ["wyrostek łokciowy i górna część tylnej powierzchni kości łokciowej"], "promieniowy", "nerw promieniowy", "C7–C8",
  "lokiec_prostuje", "Wspomaga trójgłowy i napina torebkę stawu łokciowego.", "nadkl_boczny", "wyr_lokciowy")
# ---------------- PRZEDRAMIE: PRZOD
m("nawrotny_obly", "Mięsień nawrotny obły", "m. pronator teres", "przedramie_przod",
  ["głowa ramienna: nadkłykieć przyśrodkowy kości ramiennej", "głowa łokciowa: wyrostek dziobiasty kości łokciowej"],
  ["powierzchnia boczna kości promieniowej (w połowie trzonu)"], "posrodkowy", "nerw pośrodkowy", "C6–C7", "przedramie_nawraca lokiec_zgina",
  "Nerw pośrodkowy zwykle przechodzi między jego głowami.", "nadkl_przysr dziobiasty", "promien_bok")
m("zginacz_promieniowy_nadgarstka", "Mięsień zginacz promieniowy nadgarstka", "m. flexor carpi radialis", "przedramie_przod",
  ["nadkłykieć przyśrodkowy kości ramiennej"], ["podstawa II (i III) kości śródręcza od strony dłoniowej"], "posrodkowy", "nerw pośrodkowy", "C6–C7",
  "nadgarstek_zgina nadgarstek_prom przedramie_nawraca", "Bocznie od jego ścięgna wyczuwa się tętno na tętnicy promieniowej.", "nadkl_przysr", "srodr2")
m("dloniowy_dlugi", "Mięsień dłoniowy długi", "m. palmaris longus", "przedramie_przod",
  ["nadkłykieć przyśrodkowy kości ramiennej"], ["rozcięgno dłoniowe"], "posrodkowy", "nerw pośrodkowy", "C7–C8", "nadgarstek_zgina",
  "Napina rozcięgno dłoniowe. U części osób go brakuje.", "nadkl_przysr", "rozc_dlon")
m("zginacz_lokciowy_nadgarstka", "Mięsień zginacz łokciowy nadgarstka", "m. flexor carpi ulnaris", "przedramie_przod",
  ["głowa ramienna: nadkłykieć przyśrodkowy kości ramiennej", "głowa łokciowa: wyrostek łokciowy i brzeg tylny kości łokciowej"],
  ["kość grochowata, a dalej przez więzadła: haczyk kości haczykowatej i podstawa V kości śródręcza"], "lokciowy", "nerw łokciowy", "C7–Th1",
  "nadgarstek_zgina nadgarstek_lok", "Między jego głowami przechodzi nerw łokciowy.", "nadkl_przysr lokciowa_brzeg", "grochowata srodr5")
m("zginacz_powierzchowny_palcow", "Mięsień zginacz powierzchowny palców", "m. flexor digitorum superficialis", "przedramie_przod",
  ["głowa ramienno-łokciowa: nadkłykieć przyśrodkowy i wyrostek dziobiasty", "głowa promieniowa: przednia powierzchnia kości promieniowej"],
  ["trzony paliczków środkowych palców II–V"], "posrodkowy", "nerw pośrodkowy", "C7–Th1", "palce_pip palce_mcp nadgarstek_zgina",
  "Ścięgna rozdwajają się i przepuszczają ścięgna zginacza głębokiego.", "nadkl_przysr dziobiasty promien_przod", "pal_srod")
m("zginacz_gleboki_palcow", "Mięsień zginacz głęboki palców", "m. flexor digitorum profundus", "przedramie_przod",
  ["przednia i przyśrodkowa powierzchnia kości łokciowej", "błona międzykostna"], ["podstawy paliczków dalszych palców II–V"], "posrodkowy lokciowy",
  "palce II–III: nerw międzykostny przedni (od pośrodkowego); palce IV–V: nerw łokciowy", "C8–Th1", "palce_dip palce_pip palce_mcp nadgarstek_zgina",
  "Jako jedyny zgina palce II–V w stawach międzypaliczkowych dalszych.", "lokciowa_przod lokciowa_brzeg dziobiasty blona", "pal_dal")
m("zginacz_dlugi_kciuka", "Mięsień zginacz długi kciuka", "m. flexor pollicis longus", "przedramie_przod",
  ["przednia powierzchnia kości promieniowej", "błona międzykostna"], ["podstawa paliczka dalszego kciuka"], "posrodkowy", "nerw międzykostny przedni (od pośrodkowego)", "C7–C8",
  "kciuk_ip kciuk_mcp", "Uszkodzenie nerwu międzykostnego przedniego uniemożliwia ułożenie palców w znak „OK”.", "promien_przod blona", "kciuk_dal")
m("nawrotny_czworoboczny", "Mięsień nawrotny czworoboczny", "m. pronator quadratus", "przedramie_przod",
  ["dalsza część przedniej powierzchni kości łokciowej"], ["dalsza część przedniej powierzchni kości promieniowej"], "posrodkowy", "nerw międzykostny przedni (od pośrodkowego)", "C7–C8",
  "przedramie_nawraca", "Główny mięsień nawracający. Stabilizuje staw promieniowo-łokciowy dalszy.", "lokciowa_przod", "promien_przod_dal")
# ---------------- PRZEDRAMIE: BOK
m("ramienno_promieniowy", "Mięsień ramienno-promieniowy", "m. brachioradialis", "przedramie_bok",
  ["grzebień nadkłykciowy boczny kości ramiennej"], ["kość promieniowa tuż powyżej wyrostka rylcowatego"], "promieniowy", "nerw promieniowy", "C5–C6",
  "lokiec_zgina przedramie_nawraca przedramie_odwraca", "Zgina łokieć najsilniej w ustawieniu pośrednim przedramienia i do niego je sprowadza.", "grz_nadkl_boczny", "promien_rylc")
m("prostownik_promieniowy_dlugi_nadgarstka", "Mięsień prostownik promieniowy długi nadgarstka", "m. extensor carpi radialis longus", "przedramie_bok",
  ["grzebień nadkłykciowy boczny kości ramiennej"], ["podstawa II kości śródręcza od strony grzbietowej"], "promieniowy", "nerw promieniowy", "C6–C7",
  "nadgarstek_prostuje nadgarstek_prom", "Ustala nadgarstek przy zaciskaniu pięści.", "grz_nadkl_boczny", "srodr2")
m("prostownik_promieniowy_krotki_nadgarstka", "Mięsień prostownik promieniowy krótki nadgarstka", "m. extensor carpi radialis brevis", "przedramie_bok",
  ["nadkłykieć boczny kości ramiennej"], ["podstawa III kości śródręcza od strony grzbietowej"], "promieniowy", "nerw promieniowy (gałąź głęboka)", "C7–C8",
  "nadgarstek_prostuje nadgarstek_prom", "Jego przyczep jest najczęściej zajęty w łokciu tenisisty.", "nadkl_boczny", "srodr3")
# ---------------- PRZEDRAMIE: TYL
m("prostownik_palcow", "Mięsień prostownik palców", "m. extensor digitorum", "przedramie_tyl",
  ["nadkłykieć boczny kości ramiennej"], ["rozcięgna grzbietowe palców II–V, a przez nie paliczki środkowe i dalsze"], "promieniowy", "nerw międzykostny tylny (od promieniowego)", "C7–C8",
  "palce_prostuje nadgarstek_prostuje", "Ścięgna łączą połączenia międzyścięgniste, dlatego palce trudno prostować osobno.", "nadkl_boczny", "rozc_grz rozc_grz2 rozc_grz5")
m("prostownik_palca_malego", "Mięsień prostownik palca małego", "m. extensor digiti minimi", "przedramie_tyl",
  ["nadkłykieć boczny kości ramiennej"], ["rozcięgno grzbietowe palca V"], "promieniowy", "nerw międzykostny tylny (od promieniowego)", "C7–C8",
  "maly_prostuje palce_prostuje nadgarstek_prostuje", "Pozwala prostować palec mały niezależnie od pozostałych.", "nadkl_boczny", "rozc_grz5")
m("prostownik_lokciowy_nadgarstka", "Mięsień prostownik łokciowy nadgarstka", "m. extensor carpi ulnaris", "przedramie_tyl",
  ["głowa ramienna: nadkłykieć boczny kości ramiennej", "głowa łokciowa: brzeg tylny kości łokciowej"], ["podstawa V kości śródręcza"], "promieniowy", "nerw międzykostny tylny (od promieniowego)", "C7–C8",
  "nadgarstek_prostuje nadgarstek_lok", "Razem ze zginaczem łokciowym nadgarstka odwodzi go łokciowo.", "nadkl_boczny lokciowa_brzeg", "srodr5")
m("odwracacz", "Mięsień odwracacz", "m. supinator", "przedramie_tyl",
  ["nadkłykieć boczny kości ramiennej", "więzadła: poboczne promieniowe i pierścieniowate", "kość łokciowa poniżej wcięcia promieniowego"],
  ["górna część trzonu kości promieniowej (od boku i z przodu)"], "promieniowy", "nerw promieniowy (gałąź głęboka)", "C6–C7", "przedramie_odwraca",
  "Przebija go gałąź głęboka nerwu promieniowego, która może tu ulec uciskowi.", "nadkl_boczny", "promien_gora")
m("odwodziciel_dlugi_kciuka", "Mięsień odwodziciel długi kciuka", "m. abductor pollicis longus", "przedramie_tyl",
  ["tylna powierzchnia kości łokciowej i promieniowej", "błona międzykostna"], ["podstawa I kości śródręcza"], "promieniowy", "nerw międzykostny tylny (od promieniowego)", "C7–C8",
  "kciuk_odwodzi nadgarstek_prom", "Jego ścięgno zajmuje choroba de Quervaina.", "lokciowa_tyl promien_tyl blona", "srodr1")
m("prostownik_krotki_kciuka", "Mięsień prostownik krótki kciuka", "m. extensor pollicis brevis", "przedramie_tyl",
  ["tylna powierzchnia kości promieniowej", "błona międzykostna"], ["podstawa paliczka bliższego kciuka od strony grzbietowej"], "promieniowy", "nerw międzykostny tylny (od promieniowego)", "C7–C8",
  "kciuk_prost_mcp kciuk_odwodzi", "Biegnie razem z odwodzicielem długim kciuka i ogranicza tabakierkę anatomiczną od przodu.", "promien_tyl blona", "kciuk_bl")
m("prostownik_dlugi_kciuka", "Mięsień prostownik długi kciuka", "m. extensor pollicis longus", "przedramie_tyl",
  ["tylna powierzchnia kości łokciowej", "błona międzykostna"], ["podstawa paliczka dalszego kciuka od strony grzbietowej"], "promieniowy", "nerw międzykostny tylny (od promieniowego)", "C7–C8",
  "kciuk_prost_ip kciuk_prost_mcp", "Ogranicza tabakierkę anatomiczną od tyłu.", "lokciowa_tyl blona", "kciuk_dal")
m("prostownik_wskaziciela", "Mięsień prostownik wskaziciela", "m. extensor indicis", "przedramie_tyl",
  ["dalsza część tylnej powierzchni kości łokciowej", "błona międzykostna"], ["rozcięgno grzbietowe palca II"], "promieniowy", "nerw międzykostny tylny (od promieniowego)", "C7–C8",
  "wskaziciel_prostuje palce_prostuje nadgarstek_prostuje", "Pozwala wskazywać palcem przy zaciśniętej pięści.", "lokciowa_tyl blona", "rozc_grz2")
# ---------------- REKA
m("odwodziciel_krotki_kciuka", "Mięsień odwodziciel krótki kciuka", "m. abductor pollicis brevis", "klab",
  ["troczek zginaczy", "guzek kości łódeczkowatej"], ["podstawa paliczka bliższego kciuka od strony promieniowej"], "posrodkowy", "nerw pośrodkowy", "C8–Th1",
  "kciuk_odwodzi", "Jego osłabienie i zanik kłębu to typowe objawy zaawansowanego zespołu cieśni nadgarstka.", "troczek lodeczkowata", "kciuk_bl")
m("zginacz_krotki_kciuka", "Mięsień zginacz krótki kciuka", "m. flexor pollicis brevis", "klab",
  ["głowa powierzchowna: troczek zginaczy i kość czworoboczna większa", "głowa głęboka: kości czworoboczna mniejsza i główkowata"], ["podstawa paliczka bliższego kciuka"], "posrodkowy lokciowy",
  "głowa powierzchowna: nerw pośrodkowy; głowa głęboka: zwykle nerw łokciowy", "C8–Th1", "kciuk_mcp kciuk_przeciwstawia", "Ma podwójne unerwienie, które bywa zmienne.", "troczek czworob_wi glowkowata", "kciuk_bl")
m("przeciwstawiacz_kciuka", "Mięsień przeciwstawiacz kciuka", "m. opponens pollicis", "klab",
  ["troczek zginaczy", "guzek kości czworobocznej większej"], ["brzeg promieniowy I kości śródręcza"], "posrodkowy", "nerw pośrodkowy", "C8–Th1",
  "kciuk_przeciwstawia", "Umożliwia chwyt, w którym kciuk styka się z opuszkami palców.", "troczek czworob_wi", "srodr1")
m("przywodziciel_kciuka", "Mięsień przywodziciel kciuka", "m. adductor pollicis", "klab",
  ["głowa skośna: kość główkowata oraz podstawy II i III kości śródręcza", "głowa poprzeczna: trzon III kości śródręcza"], ["podstawa paliczka bliższego kciuka od strony łokciowej"], "lokciowy", "nerw łokciowy (gałąź głęboka)", "C8–Th1",
  "kciuk_przywodzi", "Jego osłabienie daje objaw Fromenta: przy chwytaniu kartki zgina się paliczek dalszy kciuka.", "glowkowata srodr3_trzon", "kciuk_bl")
m("odwodziciel_palca_malego", "Mięsień odwodziciel palca małego", "m. abductor digiti minimi", "klebik",
  ["kość grochowata"], ["podstawa paliczka bliższego palca V od strony łokciowej"], "lokciowy", "nerw łokciowy (gałąź głęboka)", "C8–Th1",
  "maly_odwodzi", "Leży najbardziej powierzchownie w kłębiku.", "grochowata", "maly_bl")
m("zginacz_krotki_palca_malego", "Mięsień zginacz krótki palca małego", "m. flexor digiti minimi brevis", "klebik",
  ["haczyk kości haczykowatej", "troczek zginaczy"], ["podstawa paliczka bliższego palca V"], "lokciowy", "nerw łokciowy (gałąź głęboka)", "C8–Th1",
  "maly_zgina palce_mcp", "Bywa zrośnięty z sąsiednimi mięśniami albo go brakuje.", "haczykowata troczek", "maly_bl")
m("przeciwstawiacz_palca_malego", "Mięsień przeciwstawiacz palca małego", "m. opponens digiti minimi", "klebik",
  ["haczyk kości haczykowatej", "troczek zginaczy"], ["brzeg łokciowy V kości śródręcza"], "lokciowy", "nerw łokciowy (gałąź głęboka)", "C8–Th1",
  "maly_przeciwstawia", "Pogłębia dłoń przy chwycie.", "haczykowata troczek", "srodr5")
m("dloniowy_krotki", "Mięsień dłoniowy krótki", "m. palmaris brevis", "klebik",
  ["rozcięgno dłoniowe i troczek zginaczy"], ["skóra łokciowego brzegu dłoni"], "lokciowy", "nerw łokciowy (gałąź powierzchowna)", "C8–Th1",
  "klebik_skora", "Leży tuż pod skórą i osłania nerw oraz tętnicę łokciową. Jako jedyny mięsień jest unerwiony przez gałąź powierzchowną nerwu łokciowego.", "troczek rozc_dlon", "skora_dloni",
  rys="Kształt tego mięśnia jest w modelu uproszczony.")
m("glistowate", "Mięśnie glistowate ręki", "mm. lumbricales manus", "srodrecze",
  ["ścięgna zginacza głębokiego palców"], ["rozcięgna grzbietowe palców II–V od strony promieniowej"], "posrodkowy lokciowy", "I–II: nerw pośrodkowy; III–IV: nerw łokciowy", "C8–Th1",
  "palce_lum palce_mcp palce_prostuje", "Zaczynają się na ścięgnach, a nie na kościach.", "sciegna_fdp", "rozc_grz rozc_grz2 rozc_grz5")
m("miedzykostne_grzbietowe", "Mięśnie międzykostne grzbietowe ręki", "mm. interossei dorsales manus", "srodrecze",
  ["zwrócone do siebie powierzchnie sąsiednich kości śródręcza I–V"], ["podstawy paliczków bliższych i rozcięgna grzbietowe palców II–IV"], "lokciowy", "nerw łokciowy (gałąź głęboka)", "C8–Th1",
  "palce_odwodzi palce_lum palce_mcp palce_prostuje", "Pierwszy z nich widać na grzbiecie ręki między kciukiem a palcem wskazującym.", "srodr_trzony srodr3_trzon", "rozc_grz rozc_grz2")
m("miedzykostne_dloniowe", "Mięśnie międzykostne dłoniowe", "mm. interossei palmares", "srodrecze",
  ["trzony II, IV i V kości śródręcza"], ["podstawy paliczków bliższych i rozcięgna grzbietowe palców II, IV i V"], "lokciowy", "nerw łokciowy (gałąź głęboka)", "C8–Th1",
  "palce_przywodzi palce_lum palce_mcp palce_prostuje", "Osłabienie sprawdza się, wyciągając kartkę trzymaną między palcami.", "srodr_trzony", "rozc_grz rozc_grz2 rozc_grz5")
miesnie_dolna.dodaj(m)
miesnie_tulow_glowa.dodaj(m)

# Struktury z modelu 3D, na ktorych koncza sie miesnie poza koscmi (TLO w ilustracje/konfiguracja.py).
PASMA = [("galka_oczna", "Gałka oczna", "bulbus oculi"), ("czepiec_sciegnisty", "Czepiec ścięgnisty", "galea aponeurotica"),
         ("wiezadlo_karkowe", "Więzadło karkowe", "ligamentum nuchae"), ("kresa_biala", "Kresa biała", "linea alba"),
         ("pasmo_biodrowo_piszczelowe", "Pasmo biodrowo-piszczelowe", "tractus iliotibialis"), ("rozciegno_podeszwowe", "Rozcięgno podeszwowe", "aponeurosis plantaris"),
         ("malzowina_uszna", "Małżowina uszna", "auricula"), ("blona_bebenkowa", "Błona bębenkowa", "membrana tympanica"), ("jadro", "Jądro", "testis")]

def miesnie_na_kosciach():
    """Dla kazdej strony kosci: ktore miesnie sie tu zaczynaja (P) i koncza (K)."""
    w = {k["id"]: dict(P=[], K=[]) for k in kosci.KOSCI}
    for x in M:
        for strona, pole in (("P", "mP"), ("K", "mK")):
            if (x["id"], strona) in kosci.ZAMIAST: cele = kosci.ZAMIAST[x["id"], strona].split()
            else: cele = [c for z in x[pole] for c in kosci.MIEJSCA[z].split()] + kosci.DODATKOWE.get((x["id"], strona), "").split()
            for c in dict.fromkeys(cele): w[c][strona].append(x["id"])
    return w

JEZYKI = "pl en es de ru".split()
TU = pathlib.Path(__file__).resolve().parent
CALE_CIALO = dict(miesnie="Mięśnie całego ciała", kosci="Szkielet", nerwy="Wszystkie nerwy")
CALE_NOWE = dict(naczynia=("Naczynia całego ciała", "Vessels of the whole body", "Vasos de todo el cuerpo", "Gefäße des ganzen Körpers", "Сосуды всего тела"),
                 narzady=("Narządy wewnętrzne", "Internal organs", "Órganos internos", "Innere Organe", "Внутренние органы"),
                 stawy=("Stawy i więzadła całego ciała", "Joints and ligaments of the whole body", "Articulaciones y ligamentos de todo el cuerpo", "Gelenke und Bänder des ganzen Körpers", "Суставы и связки всего тела"))
# „głowa długa: guzek…”: nazwa czesci miesnia jest osobno, bo w quizie zdradzalaby, o ktory miesien chodzi.
CZESC = re.compile("(głowa|część|brzusiec|mięsień|prosty|obszerny|bliźniaczy|biodrowy|przedni|tylny|górny|środkowy|dolny|podłużne|poprzeczne|poprzeczny|pionowy|dźwigacz|napinacz|[a-ząćęłńóśźż]+o-[a-ząćęłńóśźż]+)[^:;]*: ")
SEGMENTY = re.compile("([CLS]|Th|[IVX])[-–, ThCLSIVX0-9]*")
SLOWO_MIESIEN = dict(pl=("Mięsień ", "Mięśnie "), es=("Músculo ", "Músculos "))

class Tlumacz:
    """Polski tekst -> tekst w wybranym jezyku. Braki zbiera, zeby wypisac je razem."""
    def __init__(self, jezyk):
        self.jezyk, self.uzyte, self.braki = jezyk, set(), []
        self.slownik = {} if jezyk == "pl" else json.loads((TU / "tlumaczenia" / f"{jezyk}.json").read_text("utf-8"))
    def __call__(self, t):
        if self.jezyk == "pl" or not t: return t
        self.uzyte.add(t)
        if not self.slownik.get(t): self.braki.append(t)
        return self.slownik.get(t, t)
    def korzenie(self, t):
        """Same symbole segmentow nie wymagaja tlumaczenia, tylko odcinek piersiowy to Th albo T."""
        if t not in self.slownik and SEGMENTY.fullmatch(t): return t.replace("Th", "T") if self.jezyk in ("en", "es") else t
        return self(t)
    def przyczep(self, t):
        m, x = CZESC.match(t), self(t)
        if not m: return dict(opis=x)
        czesc, _, opis = x.partition(": ")
        assert opis, (self.jezyk, t, x)
        return dict(czesc=czesc, opis=opis)
    def krotka(self, t):
        """„Mięsień naramienny” -> „Naramienny”: na liscie powtarzane slowo tylko przeszkadza."""
        x = self(t)
        for slowo in SLOWO_MIESIEN.get(self.jezyk, ()): x = x.removeprefix(slowo)
        return x[0].upper() + x[1:]

def tresc(t, k, n):
    """Cala tresc w jednym jezyku; [k] i [n] to strony kosci i nerwow."""
    nr = JEZYKI.index(t.jezyk)
    def pary(p): return [dict(id=a, nazwa=t(b)) for a, b in p]
    def wszystkie(l): return [t(x) for x in l]
    return dict(
        calosc={a: t(b) for a, b in CALE_CIALO.items()} | {a: b[nr] for a, b in CALE_NOWE.items()},
        regiony=pary(REGIONY), grupy=[dict(id=a, nazwa=t(b), region=c) for a, b, c in GRUPY],
        nerwy={a: t(b) for a, b in NERWY.items()}, funkcje={a: t(b) for a, b in FUNKCJE.items()}, nerwySzersze=NERWY_SZERSZE, funkcjePokrewne=FUNKCJE_POKREWNE,
        miesnie=[dict(id=x["id"], nazwa=t(x["pl"]), krotka=t.krotka(x["pl"]), lat=x["lat"], grupa=x["grupa"], poczatek=[t.przyczep(y) for y in x["poczatek"]], koniec=[t.przyczep(y) for y in x["koniec"]],
                      nerwy=x["nerwy"], nerwOpis=t(x["nerwOpis"]), korzenie=t.korzenie(x["korzenie"]), funkcje=x["funkcje"], uwagi=t(x["uwagi"]), mP=x["mP"], mK=x["mK"], rysUwaga=t(x["rysUwaga"]), **({"plec": "m"} if x["id"] == "dzwigacz_jadra" else {}), **({"mnogie": True} if x["pl"].startswith("Mięśnie ") else {})) for x in M],
        dzialyKosci=pary(kosci.DZIALY),
        kosci=[dict(id=x["id"], nazwa=t(x["pl"]), lat=x["lat"], dzial=x["dzial"], elementy=wszystkie(x["elementy"]), laczy=wszystkie(x["laczy"]), uwagi=t(x["uwagi"]),
                    czesci=[dict(id=c["id"], nazwa=t(c["pl"]), lat=c["lat"]) for c in x["czesci"]], poczatki=x["poczatki"], konce=x["konce"]) for x in k],
        dzialyNerwow=pary(nerwy.DZIALY),
        opisyNerwow=[dict(id=x["id"], nazwa=t(x["pl"]), lat=x["lat"], dzial=x["dzial"], korzenie=t.korzenie(x["korzenie"]), przebieg=t(x["przebieg"]), ruch=wszystkie(x["ruch"]), czucie=t(x["czucie"]),
                          uszkodzenie=t(x["uszkodzenie"]), modelUwaga=t(x["modelUwaga"]), miesnie=x["miesnie"]) for x in n],
        pasma=[dict(id=a, nazwa=t(b), lat=c) for a, b, c in PASMA],
        dzialyNaczyn=[dict(id=a, nazwa=b[nr]) for a, b in naczynia.DZIALY], naczynia=naczynia.w_jezyku(t.jezyk),
        dzialyNarzadow=[dict(id=a, nazwa=b[nr]) for a, b in narzady.DZIALY], narzady=narzady.w_jezyku(t.jezyk),
        dzialyStawow=[dict(id=a, nazwa=b[nr]) for a, b in polaczenia.DZIALY], stawy=polaczenia.w_jezyku(t.jezyk, [c["id"] for x in k for c in x["czesci"]], [(x["id"], x["grupa"]) for x in M]),
    )

def main():
    grupy = {g for g, _, _ in GRUPY}; ids = [x["id"] for x in M]
    assert len(ids) == len(set(ids)), "powtorzone id"
    for x in M:
        assert x["grupa"] in grupy and x["poczatek"] and x["koniec"] and x["mP"] and x["mK"], x["id"]
        assert all(n in NERWY for n in x["nerwy"]) and all(f in FUNKCJE for f in x["funkcje"]), x["id"]
    assert {x["grupa"] for x in M} == grupy and {r for _, _, r in GRUPY} == {r for r, _ in REGIONY}
    assert set(FUNKCJE) == {f for x in M for f in x["funkcje"]}
    assert {y for x, w in NERWY_SZERSZE.items() for y in [x, *w]} <= set(NERWY) and {y for x in FUNKCJE_POKREWNE for y in x} <= set(FUNKCJE)
    na_kosciach = miesnie_na_kosciach()
    k = [dict(x, poczatki=na_kosciach[x["id"]]["P"], konce=na_kosciach[x["id"]]["K"]) for x in kosci.KOSCI]
    n = [dict(x, miesnie=x["miesnie"].split() if x["miesnie"] else [y["id"] for y in M if x["id"] in y["nerwy"]]) for x in nerwy.NERWY]
    for lista, dzialy in ((k, kosci.DZIALY), (n, nerwy.DZIALY), (naczynia.STRONY, naczynia.DZIALY), (narzady.STRONY, narzady.DZIALY), (polaczenia.STRONY, polaczenia.DZIALY)):
        assert len({x["id"] for x in lista}) == len(lista) and {x["dzial"] for x in lista} == {d for d, _ in dzialy}
    kostne = [c["id"] for x in k for c in x["czesci"]]
    for x in polaczenia.STRONY:
        for wzor in x["dalej"][0].split(): assert fnmatch.filter(kostne, wzor), (x["id"], wzor)
    for x in polaczenia.STRONY: assert set(" ".join(x["dalej"][4:]).split()) <= {*ids, *grupy}, x["id"]
    for x in polaczenia.w_jezyku("pl", kostne, [(y["id"], y["grupa"]) for y in M]): assert {r["funkcja"] for r in x["ruchy"]} <= set(FUNKCJE), x["id"]
    assert set(NERWY) <= {x["id"] for x in n} and all(y in ids for x in n for y in x["miesnie"])

    out = TU.parent / "app/src/main/assets/tresc"
    out.mkdir(parents=True, exist_ok=True)
    zle = 0
    for j in JEZYKI:
        t = Tlumacz(j); w = tresc(t, k, n)
        for opis, lista in (("brak tlumaczenia", list(dict.fromkeys(t.braki))), ("niepotrzebne tlumaczenie", [x for x in t.slownik if x not in t.uzyte])):
            for x in lista: print(f"{j}: {opis}: {x}")
            zle += len(lista)
        # W quizie dwie jednakowe nazwy bylyby dwiema poprawnymi odpowiedziami.
        for opis, nazwy in (("funkcje", list(w["funkcje"].values())), ("nerwy", list(w["nerwy"].values())), ("miesnie", [x["nazwa"] for x in w["miesnie"]]), ("kosci", [x["nazwa"] for x in w["kosci"]]), ("strony nerwow", [x["nazwa"] for x in w["opisyNerwow"]]), ("naczynia", [x["nazwa"] for x in w["naczynia"]]), ("narzady", [x["nazwa"] for x in w["narzady"]]), ("stawy", [x["nazwa"] for x in w["stawy"]])):
            dwa = {x for x in nazwy if nazwy.count(x) > 1}
            if dwa: print(f"{j}: powtorzone nazwy ({opis}): {dwa}"); zle += 1
        (out / f"{j}.json").write_text(json.dumps(w, ensure_ascii=False, indent=1), encoding="utf-8")
    if zle: sys.exit(f"Do poprawy: {zle}")
    print("miesni:", len(M), "stron kosci:", len(k), "nerwow:", len(n), "naczyn:", len(naczynia.STRONY), "narzadow:", len(narzady.STRONY), "stawow:", len(polaczenia.STRONY), "jezyki:", *JEZYKI, "->", out)
if __name__ == "__main__": main()
