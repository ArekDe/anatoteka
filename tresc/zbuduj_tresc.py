#!/usr/bin/env python3
"""Zrodlo tresci merytorycznej -> app/src/main/assets/tresc.json

Tresc napisana wlasnymi slowami. STATUS: szkic, wymaga sprawdzenia przez osobe
z wiedza medyczna. mP / mK to znaczniki miejsc przyczepow, a fun[0] to dzialanie glowne:
na ich podstawie quiz odrzuca odpowiedzi, ktore tez bylyby prawdziwe.
"""
import json, pathlib

GRUPY = [
    ("grzbiet", "Grzbiet"), ("klatka", "Klatka piersiowa"), ("bark", "Bark"), ("ramie", "Ramię"),
    ("przedramie_przod", "Przedramię: grupa przednia"), ("przedramie_bok", "Przedramię: grupa boczna"),
    ("przedramie_tyl", "Przedramię: grupa tylna"), ("klab", "Ręka: kłąb kciuka"),
    ("klebik", "Ręka: kłębik"), ("srodrecze", "Ręka: śródręcze"),
]
NERWY = {
    "dodatkowy": "nerw dodatkowy (XI)", "piersiowo_grzbietowy": "nerw piersiowo-grzbietowy",
    "grzbietowy_lopatki": "nerw grzbietowy łopatki", "piersiowy_boczny": "nerw piersiowy boczny",
    "piersiowy_przysrodkowy": "nerw piersiowy przyśrodkowy", "podobojczykowy": "nerw podobojczykowy",
    "piersiowy_dlugi": "nerw piersiowy długi", "pachowy": "nerw pachowy", "nadlopatkowy": "nerw nadłopatkowy",
    "podlopatkowy": "nerwy podłopatkowe", "miesniowo_skorny": "nerw mięśniowo-skórny",
    "promieniowy": "nerw promieniowy", "posrodkowy": "nerw pośrodkowy", "lokciowy": "nerw łokciowy",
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
    "kciuk_ip": "zginanie kciuka w stawie międzypaliczkowym", "kciuk_mcp": "zginanie kciuka w stawie śródręczno-paliczkowym",
    "kciuk_odwodzi": "odwodzenie kciuka", "kciuk_przywodzi": "przywodzenie kciuka", "kciuk_przeciwstawia": "przeciwstawianie kciuka",
    "kciuk_prost_mcp": "prostowanie kciuka w stawie śródręczno-paliczkowym", "kciuk_prost_ip": "prostowanie kciuka w stawie międzypaliczkowym",
}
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
m("glistowate", "Mięśnie glistowate ręki", "mm. lumbricales manus", "srodrecze",
  ["ścięgna zginacza głębokiego palców"], ["rozcięgna grzbietowe palców II–V od strony promieniowej"], "posrodkowy lokciowy", "I–II: nerw pośrodkowy; III–IV: nerw łokciowy", "C8–Th1",
  "palce_lum palce_mcp palce_prostuje", "Zaczynają się na ścięgnach, a nie na kościach.", "sciegna_fdp", "rozc_grz rozc_grz2 rozc_grz5")
m("miedzykostne_grzbietowe", "Mięśnie międzykostne grzbietowe ręki", "mm. interossei dorsales manus", "srodrecze",
  ["zwrócone do siebie powierzchnie sąsiednich kości śródręcza I–V"], ["podstawy paliczków bliższych i rozcięgna grzbietowe palców II–IV"], "lokciowy", "nerw łokciowy (gałąź głęboka)", "C8–Th1",
  "palce_odwodzi palce_lum palce_mcp palce_prostuje", "Pierwszy z nich widać na grzbiecie ręki między kciukiem a palcem wskazującym.", "srodr_trzony srodr3_trzon", "rozc_grz rozc_grz2")
m("miedzykostne_dloniowe", "Mięśnie międzykostne dłoniowe", "mm. interossei palmares", "srodrecze",
  ["trzony II, IV i V kości śródręcza"], ["podstawy paliczków bliższych i rozcięgna grzbietowe palców II, IV i V"], "lokciowy", "nerw łokciowy (gałąź głęboka)", "C8–Th1",
  "palce_przywodzi palce_lum palce_mcp palce_prostuje", "Osłabienie sprawdza się, wyciągając kartkę trzymaną między palcami.", "srodr_trzony", "rozc_grz rozc_grz2 rozc_grz5",
  rys="Model 3D zawiera tylko jeden z trzech mięśni międzykostnych dłoniowych.")

def main():
    grupy = {g for g, _ in GRUPY}; ids = [x["id"] for x in M]
    assert len(ids) == len(set(ids)), "powtorzone id"
    for x in M:
        assert x["grupa"] in grupy and x["poczatek"] and x["koniec"] and x["mP"] and x["mK"], x["id"]
        assert all(n in NERWY for n in x["nerwy"]) and all(f in FUNKCJE for f in x["funkcje"]), x["id"]
    out = pathlib.Path(__file__).resolve().parent.parent / "app/src/main/assets/tresc.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(dict(grupy=[dict(id=a, nazwa=b) for a, b in GRUPY], nerwy=NERWY, funkcje=FUNKCJE, miesnie=M), ensure_ascii=False, indent=1), encoding="utf-8")
    print("miesni:", len(M), "->", out)
if __name__ == "__main__": main()
