"""Opisy kosci. STATUS: szkic, wymaga sprawdzenia przez osobe z wiedza medyczna.

Strona opisuje jedna kosc albo ich grupe; czesci to nazwy pokazywane po dotknieciu modelu 3D
(te same id co w ilustracje/konfiguracja.py).
"""
RZ = "0 I II III IV V VI VII VIII IX X XI XII".split()
DZIALY = [("czaszka", "Czaszka i krtań"), ("kregoslup", "Kręgosłup"), ("klatka", "Klatka piersiowa"), ("gorna", "Obręcz barkowa i kończyna górna"),
          ("reka", "Ręka"), ("dolna", "Miednica i kończyna dolna"), ("stopa", "Stopa")]
KREGI = [f"C{i}" for i in range(1, 8)] + [f"Th{i}" for i in range(1, 13)] + [f"L{i}" for i in range(1, 6)] + ["S1"]
KOSCI = []

def k(id, pl, lat, dzial, elementy, laczy, uwagi="", czesci=None):
    c = [dict(id=i, pl=p, lat=l) for i, p, l in czesci] if czesci else [dict(id=id, pl=pl, lat=lat)]
    KOSCI.append(dict(id=id, pl=pl, lat=lat, dzial=dzial, elementy=elementy, laczy=laczy, uwagi=uwagi, czesci=c))

# ---------------- CZASZKA
k("potyliczna", "Kość potyliczna", "os occipitale", "czaszka",
  ["otwór wielki", "kłykcie potyliczne", "guzowatość potyliczna zewnętrzna", "kresy karkowe"],
  ["kręg szczytowy: stawy szczytowo-potyliczne", "kości ciemieniowe, skroniowe i klinowa"],
  "W stawach szczytowo-potylicznych odbywa się głównie zginanie i prostowanie głowy, czyli przytakiwanie.")
k("czolowa", "Kość czołowa", "os frontale", "czaszka", ["łuska czołowa", "łuki brwiowe", "brzegi nadoczodołowe", "zatoka czołowa"],
  ["kości ciemieniowe: szew wieńcowy", "kości nosowe, jarzmowe, klinowa, sitowa, łzowe i szczęki"])
k("ciemieniowa", "Kość ciemieniowa", "os parietale", "czaszka", ["guz ciemieniowy", "kresy skroniowe: górna i dolna"],
  ["druga kość ciemieniowa: szew strzałkowy", "kość czołowa: szew wieńcowy", "kość potyliczna: szew węgłowy", "kość skroniowa: szew łuskowy"])
k("skroniowa", "Kość skroniowa", "os temporale", "czaszka",
  ["wyrostek sutkowaty", "wyrostek rylcowaty", "wyrostek jarzmowy", "dół żuchwowy", "otwór słuchowy zewnętrzny", "część skalista"],
  ["żuchwa: staw skroniowo-żuchwowy", "kości ciemieniowa, potyliczna, klinowa i jarzmowa"],
  "Wyrostek sutkowaty łatwo wyczuć za uchem. Przyczepia się do niego mięsień mostkowo-obojczykowo-sutkowy.")
k("klinowa", "Kość klinowa", "os sphenoidale", "czaszka", ["trzon z siodłem tureckim", "skrzydła większe", "skrzydła mniejsze", "wyrostki skrzydłowate"],
  ["prawie wszystkie kości mózgoczaszki", "kości sitowa, jarzmowe, podniebienne i lemiesz"], "Leży pośrodku podstawy czaszki. W siodle tureckim znajduje się przysadka.")
k("sitowa", "Kość sitowa", "os ethmoidale", "czaszka", ["blaszka sitowa", "blaszka pionowa", "komórki sitowe", "małżowiny nosowe: górna i środkowa"],
  ["kości czołowa, klinowa, nosowe, łzowe i podniebienne", "szczęki i lemiesz"], "Przez otworki blaszki sitowej przechodzą włókna nerwu węchowego.")
k("nosowa", "Kość nosowa", "os nasale", "czaszka", ["tworzy grzbiet nosa"], ["druga kość nosowa", "kość czołowa, sitowa i szczęka"])
k("lzowa", "Kość łzowa", "os lacrimale", "czaszka", ["bruzda łzowa", "grzebień łzowy tylny"], ["kość czołowa, sitowa, szczęka i małżowina nosowa dolna"], "Leży w przyśrodkowej ścianie oczodołu.")
k("malzowina", "Małżowina nosowa dolna", "concha nasalis inferior", "czaszka", ["oddziela przewód nosowy środkowy od dolnego"], ["szczęka", "kości podniebienna, sitowa i łzowa"],
  "To osobna kość. Małżowiny górna i środkowa należą do kości sitowej.")
k("lemiesz", "Lemiesz", "vomer", "czaszka", ["skrzydła lemiesza"], ["kości klinowa, sitowa i podniebienne", "szczęki"], "Tworzy tylną i dolną część przegrody nosa.")
k("jarzmowa", "Kość jarzmowa", "os zygomaticum", "czaszka", ["wyrostek skroniowy", "wyrostek czołowy", "powierzchnia policzkowa"], ["kości skroniowa, czołowa i klinowa", "szczęka"],
  "Razem z wyrostkiem jarzmowym kości skroniowej tworzy łuk jarzmowy.")
k("podniebienna", "Kość podniebienna", "os palatinum", "czaszka", ["blaszka pozioma", "blaszka pionowa"], ["druga kość podniebienna", "szczęka", "kości klinowa i sitowa, małżowina nosowa dolna, lemiesz"], "Tworzy tylną część podniebienia twardego.")
k("szczeka", "Szczęka", "maxilla", "czaszka", ["trzon z zatoką szczękową", "wyrostek zębodołowy", "wyrostek podniebienny", "otwór podoczodołowy"],
  ["druga szczęka", "kości czołowa, nosowa, jarzmowa, podniebienna, łzowa i sitowa"])
k("zuchwa", "Żuchwa", "mandibula", "czaszka", ["trzon i guzowatość bródkowa", "gałąź i kąt żuchwy", "wyrostek kłykciowy z głową", "wyrostek dziobiasty", "otwór bródkowy"],
  ["kości skroniowe: stawy skroniowo-żuchwowe"], "Jedyna ruchoma kość czaszki, jeśli nie liczyć kosteczek słuchowych i kości gnykowej.")
k("gnykowa", "Kość gnykowa", "os hyoideum", "czaszka", ["trzon", "rogi większe", "rogi mniejsze"], ["nie tworzy stawu z żadną inną kością"], "Wisi na mięśniach i więzadłach na wysokości kręgu C3. Bierze udział w połykaniu i mowie.")
k("kosteczki", "Kosteczki słuchowe", "ossicula auditus", "czaszka", ["młoteczek (malleus)", "kowadełko (incus)", "strzemiączko (stapes)"], ["młoteczek z błoną bębenkową", "strzemiączko z okienkiem przedsionka"], "Najmniejsze kości ciała. Przenoszą drgania przez ucho środkowe.")
k("zeby", "Zęby", "dentes", "czaszka", ["siekacze, kły, przedtrzonowe i trzonowe", "u dorosłych do 32 zębów"], ["zębodoły szczęki i żuchwy"], "Trzecie zęby trzonowe, czyli zęby mądrości, wyrzynają się najpóźniej, a u części osób wcale.",
  [("zeby_gorne", "Zęby górne", "dentes maxillares"), ("zeby_dolne", "Zęby dolne", "dentes mandibulares")])
k("chrzastki_nosa", "Chrząstki nosa", "cartilagines nasi", "czaszka", ["chrząstka przegrody", "chrząstki boczne po obu stronach grzbietu nosa", "chrząstki skrzydłowe większe wokół nozdrzy"],
  ["kości nosowe i szczęki", "blaszka pionowa kości sitowej i lemiesz"], "Dzięki nim przednia część nosa jest sprężysta. Do chrząstki skrzydłowej większej przyczepia się część mięśnia nosowego, która rozszerza nozdrza.",
  [("chrz_przegrody", "Chrząstka przegrody nosa", "cartilago septi nasi"), ("chrz_nosa_boczne", "Chrząstka boczna nosa", "processus lateralis cartilaginis septi nasi"), ("chrz_skrzydlowe", "Chrząstka skrzydłowa większa", "cartilago alaris major")])
k("krtan", "Chrząstki krtani", "cartilagines laryngis", "czaszka", ["chrząstka tarczowata z wyniosłością krtaniową", "chrząstka pierścieniowata", "parzyste chrząstki nalewkowate, różkowate i klinowate", "nagłośnia"],
  ["chrząstka tarczowata z pierścieniowatą: stawy pierścienno-tarczowe", "chrząstki nalewkowate z pierścieniowatą: stawy pierścienno-nalewkowe", "kość gnykowa i tchawica: przez błony i więzadła"],
  "Wyniosłość krtaniową, czyli jabłko Adama, łatwo wyczuć pod skórą. Między chrząstkami nalewkowatymi a tarczowatą rozpięte są fałdy głosowe. Nagłośnia zamyka wejście do krtani przy połykaniu. U mężczyzn krtań jest większa, a blaszki chrząstki tarczowatej łączą się pod ostrzejszym kątem, dlatego jabłko Adama bardziej wystaje.",
  [("chrz_tarczowata", "Chrząstka tarczowata", "cartilago thyroidea"), ("chrz_pierscieniowata", "Chrząstka pierścieniowata", "cartilago cricoidea"), ("chrz_nalewkowate", "Chrząstka nalewkowata", "cartilago arytenoidea"),
   ("chrz_rozkowate", "Chrząstka różkowata", "cartilago corniculata"), ("chrz_klinowate", "Chrząstka klinowata", "cartilago cuneiformis"), ("naglosnia", "Nagłośnia", "epiglottis")])

# ---------------- KREGOSLUP
k("krag_c1", "Kręg szczytowy (C1)", "atlas", "kregoslup", ["łuk przedni z dołkiem zęba", "łuk tylny", "części boczne", "wyrostki poprzeczne z otworami"],
  ["kość potyliczna: stawy szczytowo-potyliczne", "kręg obrotowy: stawy szczytowo-obrotowe"], "Nie ma trzonu ani wyrostka kolczystego.")
k("krag_c2", "Kręg obrotowy (C2)", "axis", "kregoslup", ["ząb kręgu obrotowego", "powierzchnie stawowe górne", "rozdwojony wyrostek kolczysty"],
  ["kręg szczytowy: stawy szczytowo-obrotowe", "kręg C3"], "Wokół zęba obraca się kręg szczytowy razem z głową. To około połowa rotacji całej szyi.")
k("kregi_szyjne", "Kręgi szyjne C3–C7", "vertebrae cervicales", "kregoslup",
  ["małe trzony z wyrostkami haczykowatymi", "otwory wyrostków poprzecznych", "krótkie, często rozdwojone wyrostki kolczyste", "duży trójkątny otwór kręgowy"],
  ["sąsiednie kręgi: krążki międzykręgowe i stawy międzykręgowe"], "Długi wyrostek kolczysty C7 zwykle najłatwiej wyczuć i od niego liczyć kręgi. Tętnica kręgowa biegnie przez otwory wyrostków poprzecznych C6–C1.",
  [(f"krag_c{i}", f"Kręg szyjny C{i}", f"vertebra cervicalis {RZ[i]}") for i in range(3, 8)])
k("kregi_piersiowe", "Kręgi piersiowe Th1–Th12", "vertebrae thoracicae", "kregoslup",
  ["dołki żebrowe na trzonach i wyrostkach poprzecznych", "długie wyrostki kolczyste skierowane w dół", "okrągły otwór kręgowy"],
  ["żebra: stawy żebrowo-kręgowe", "sąsiednie kręgi"], "Najmniej ruchomy odcinek przy zginaniu i prostowaniu, bo ograniczają go żebra. Najwięcej jest tu rotacji.",
  [(f"krag_th{i}", f"Kręg piersiowy Th{i}", f"vertebra thoracica {RZ[i]}") for i in range(1, 13)])
k("kregi_ledzwiowe", "Kręgi lędźwiowe L1–L5", "vertebrae lumbales", "kregoslup",
  ["masywne trzony", "czworokątne wyrostki kolczyste", "wyrostki żebrowe", "powierzchnie stawowe ustawione strzałkowo"],
  ["sąsiednie kręgi", "L5 z kością krzyżową"], "Ustawienie stawów sprzyja zginaniu i prostowaniu, a ogranicza rotację. Linia łącząca grzebienie biodrowe wypada zwykle na wysokości L4.",
  [(f"krag_l{i}", f"Kręg lędźwiowy L{i}", f"vertebra lumbalis {RZ[i]}") for i in range(1, 6)])
k("krazki", "Krążki międzykręgowe", "disci intervertebrales", "kregoslup", ["pierścień włóknisty", "jądro miażdżyste"], ["trzony sąsiednich kręgów od C2 do S1", "kość krzyżowa i guziczna"],
  "Między C1 a C2 krążka nie ma. Przepukliny powstają najczęściej na poziomach L4–L5 i L5–S1.",
  [(f"krazek_{a.lower()}", f"Krążek międzykręgowy {a}–{b}", f"discus intervertebralis {a}–{b}") for a, b in zip(KREGI[1:], KREGI[2:])] + [("krazek_guziczny", "Krążek krzyżowo-guziczny", "articulatio sacrococcygea")])
k("krzyzowa", "Kość krzyżowa", "os sacrum", "kregoslup", ["podstawa i wzgórek", "powierzchnie uchowate", "otwory krzyżowe", "grzebień krzyżowy pośrodkowy", "rozwór krzyżowy"],
  ["kości miedniczne: stawy krzyżowo-biodrowe", "kręg L5", "kość guziczna"], "Powstaje ze zrośnięcia pięciu kręgów krzyżowych. U kobiet jest krótsza i w stosunku do długości szersza niż u mężczyzn.")
k("guziczna", "Kość guziczna", "os coccygis", "kregoslup", ["rogi guziczne"], ["kość krzyżowa"], "Powstaje zwykle z 3–5 szczątkowych kręgów.")

# ---------------- KLATKA
k("zebra", "Żebra", "costae", "klatka", ["głowa, szyjka i trzon", "guzek żebra", "kąt żebra", "bruzda żebra na dolnym brzegu"],
  ["kręgi piersiowe: stawy żebrowo-kręgowe", "chrząstki żebrowe"],
  "I–VII to żebra prawdziwe, VIII–X rzekome, a XI–XII wolne. W bruździe żebra biegną żyła, tętnica i nerw międzyżebrowy.",
  [(f"zebro_{i}", f"Żebro {RZ[i]}", f"costa {RZ[i]}") for i in range(1, 13)])
k("chrzastki_zebrowe", "Chrząstki żebrowe", "cartilagines costales", "klatka", ["łuk żebrowy"], ["żebra", "mostek: chrząstki I–VII"], "Dzięki ich sprężystości klatka piersiowa rozszerza się przy wdechu. Chrząstki żeber VIII–X łączą się z chrząstką leżącą wyżej, a chrząstki żeber XI i XII kończą się wolno.")
k("mostek", "Mostek", "sternum", "klatka", ["wcięcie szyjne", "kąt mostka", "wcięcia żebrowe"], ["obojczyki: stawy mostkowo-obojczykowe", "chrząstki żeber I–VII"],
  "Przy kącie mostka przyczepia się żebro II. To wygodny punkt do liczenia żeber.",
  [("mostek_rekojesc", "Rękojeść mostka", "manubrium sterni"), ("mostek_trzon", "Trzon mostka", "corpus sterni"), ("mostek_wyrostek", "Wyrostek mieczykowaty", "processus xiphoideus")])

# ---------------- KONCZYNA GORNA
k("obojczyk", "Obojczyk", "clavicula", "gorna", ["koniec mostkowy", "koniec barkowy", "guzek stożkowaty"], ["mostek: staw mostkowo-obojczykowy", "łopatka: staw barkowo-obojczykowy"],
  "Jedyne połączenie kostne kończyny górnej z tułowiem. Łamie się najczęściej w środkowej części.")
k("lopatka", "Łopatka", "scapula", "gorna",
  ["grzebień łopatki i wyrostek barkowy", "wyrostek kruczy", "wydrążenie stawowe", "doły: nadgrzebieniowy, podgrzebieniowy i podłopatkowy", "kąty: górny, dolny i boczny", "guzki nadpanewkowy i podpanewkowy"],
  ["kość ramienna: staw ramienny", "obojczyk: staw barkowo-obojczykowy"],
  "Kąt dolny leży zwykle na wysokości Th7. Przy pełnym uniesieniu ramienia łopatka obraca się o około 60°.")
k("ramienna", "Kość ramienna", "humerus", "gorna",
  ["głowa i szyjka chirurgiczna", "guzki większy i mniejszy", "guzowatość naramienna", "bruzda nerwu promieniowego", "nadkłykcie: boczny i przyśrodkowy", "główka i bloczek", "dół wyrostka łokciowego"],
  ["łopatka: staw ramienny", "kość promieniowa: staw ramienno-promieniowy", "kość łokciowa: staw ramienno-łokciowy"],
  "Trzy miejsca są ważne przy złamaniach: szyjka chirurgiczna (nerw pachowy), trzon (nerw promieniowy) i nadkłykieć przyśrodkowy (nerw łokciowy).")
k("promieniowa", "Kość promieniowa", "radius", "gorna", ["głowa i szyjka", "guzowatość kości promieniowej", "wyrostek rylcowaty", "guzek grzbietowy"],
  ["kość ramienna", "kość łokciowa: stawy promieniowo-łokciowe bliższy i dalszy", "kość łódeczkowata i księżycowata: staw promieniowo-nadgarstkowy"],
  "Leży po stronie kciuka. Przy nawracaniu obraca się wokół kości łokciowej.")
k("lokciowa", "Kość łokciowa", "ulna", "gorna", ["wyrostek łokciowy", "wyrostek dziobiasty", "wcięcie bloczkowe", "guzowatość kości łokciowej", "głowa i wyrostek rylcowaty"],
  ["kość ramienna: staw ramienno-łokciowy", "kość promieniowa: stawy promieniowo-łokciowe"], "Leży po stronie palca małego. Jej głowa jest na dole, przy nadgarstku.")
k("nadgarstek", "Kości nadgarstka", "ossa carpi", "reka",
  ["szereg bliższy: łódeczkowata, księżycowata, trójgraniasta, grochowata", "szereg dalszy: czworoboczna większa, czworoboczna mniejsza, główkowata, haczykowata"],
  ["kość promieniowa: staw promieniowo-nadgarstkowy", "kości śródręcza: stawy nadgarstkowo-śródręczne"],
  "Kość łódeczkowata łamie się najczęściej, a boli wtedy tabakierka anatomiczna. Kości nadgarstka i troczek zginaczy tworzą kanał nadgarstka.",
  [("lodeczkowata", "Kość łódeczkowata", "os scaphoideum"), ("ksiezycowata", "Kość księżycowata", "os lunatum"), ("trojgraniasta", "Kość trójgraniasta", "os triquetrum"), ("grochowata", "Kość grochowata", "os pisiforme"),
   ("czworoboczna_wieksza", "Kość czworoboczna większa", "os trapezium"), ("czworoboczna_mniejsza", "Kość czworoboczna mniejsza", "os trapezoideum"), ("glowkowata", "Kość główkowata", "os capitatum"), ("haczykowata", "Kość haczykowata", "os hamatum")])
k("srodrecze", "Kości śródręcza", "ossa metacarpi", "reka", ["podstawa", "trzon", "głowa"], ["kości nadgarstka", "paliczki bliższe: stawy śródręczno-paliczkowe"],
  "Staw siodełkowaty u podstawy I kości śródręcza pozwala przeciwstawiać kciuk.", [(f"srodrecze_{i}", f"{RZ[i]} kość śródręcza", f"os metacarpi {RZ[i]}") for i in range(1, 6)])
def paliczki(co, dop1, lat1, lat2):
    w = []
    for i in range(1, 6):
        for s, p, l in (("blizszy", "bliższy", "proximalis"), ("srodkowy", "środkowy", "media"), ("dalszy", "dalszy", "distalis")):
            if i == 1 and s == "srodkowy": continue
            w.append((f"paliczek_{co}_{i}_{s}", f"Paliczek {p} " + (dop1 if i == 1 else f"palca {RZ[i]} " + dict(reki="ręki", stopy="stopy")[co]), f"phalanx {l} " + (lat1 if i == 1 else f"digiti {RZ[i]} {lat2}")))
    return w
k("paliczki_reki", "Paliczki ręki", "phalanges manus", "reka", ["paliczek bliższy", "paliczek środkowy (kciuk go nie ma)", "paliczek dalszy"], ["kości śródręcza", "sąsiednie paliczki: stawy międzypaliczkowe"],
  "W jednej ręce jest 14 paliczków: dwa w kciuku i po trzy w pozostałych palcach.", paliczki("reki", "kciuka", "pollicis", "manus"))

# ---------------- MIEDNICA, KONCZYNA DOLNA
k("miedniczna", "Kość miedniczna", "os coxae", "dolna",
  ["kość biodrowa: grzebień i kolce biodrowe", "kość kulszowa: guz i kolec kulszowy", "kość łonowa: guzek i spojenie łonowe", "panewka", "otwór zasłoniony"],
  ["kość krzyżowa: staw krzyżowo-biodrowy", "kość udowa: staw biodrowy", "druga kość miedniczna: spojenie łonowe"],
  "Powstaje ze zrośnięcia trzech kości: biodrowej, kulszowej i łonowej. Spotykają się one w panewce. Miednica kobiety jest niższa i ma szerszy otwór, a kąt pod spojeniem łonowym jest większy niż u mężczyzny.")
k("spojenie_lonowe", "Spojenie łonowe", "symphysis pubica", "dolna", ["krążek międzyłonowy z chrząstki włóknistej", "więzadło łonowe górne", "więzadło łonowe dolne"], ["prawa i lewa kość łonowa"],
  "W ciąży rozluźnia się i poszerza zwykle o 2–3 mm. Ułatwia to poród, ale bywa przyczyną bólu.", [("krazek_lonowy", "Krążek międzyłonowy", "discus interpubicus")])
k("udowa", "Kość udowa", "femur", "dolna", ["głowa i szyjka", "krętarze większy i mniejszy", "kresa chropawa", "kłykcie: przyśrodkowy i boczny", "nadkłykcie", "powierzchnia rzepkowa"],
  ["kość miedniczna: staw biodrowy", "kość piszczelowa i rzepka: staw kolanowy"], "Najdłuższa kość ciała. Kąt szyjkowo-trzonowy wynosi u dorosłych około 125–130°.")
k("rzepka", "Rzepka", "patella", "dolna", ["podstawa (u góry)", "wierzchołek (na dole)", "powierzchnia stawowa"], ["kość udowa: staw rzepkowo-udowy"], "Największa trzeszczka. Wydłuża ramię siły mięśnia czworogłowego uda.")
k("piszczelowa", "Kość piszczelowa", "tibia", "dolna", ["kłykcie: przyśrodkowy i boczny", "guzowatość kości piszczelowej", "wyniosłość międzykłykciowa", "brzeg przedni", "kostka przyśrodkowa"],
  ["kość udowa: staw kolanowy", "strzałka", "kość skokowa: staw skokowy górny"], "Przenosi prawie cały ciężar ciała z uda na stopę. Do guzowatości przyczepia się więzadło rzepki.")
k("strzalkowa", "Strzałka", "fibula", "dolna", ["głowa", "szyjka", "trzon", "kostka boczna"], ["kość piszczelowa", "kość skokowa: staw skokowy górny"], "Nerw strzałkowy wspólny owija się wokół jej szyjki i tam łatwo go uszkodzić.")
k("skokowa", "Kość skokowa", "talus", "stopa", ["głowa", "szyjka", "trzon z bloczkiem"], ["kości podudzia: staw skokowy górny", "kość piętowa: staw skokowy dolny", "kość łódkowata"], "Nie przyczepia się do niej żaden mięsień.")
k("pietowa", "Kość piętowa", "calcaneus", "stopa", ["guz piętowy", "podpórka kości skokowej"], ["kość skokowa: staw skokowy dolny", "kość sześcienna"], "Największa kość stępu. Do guza piętowego przyczepia się ścięgno Achillesa.")
k("lodkowata", "Kość łódkowata", "os naviculare", "stopa", ["guzowatość kości łódkowatej"], ["kość skokowa", "kości klinowate"], "Wspiera łuk podłużny przyśrodkowy stopy. Przyczepia się tu mięsień piszczelowy tylny.")
k("szescienna", "Kość sześcienna", "os cuboideum", "stopa", ["bruzda ścięgna mięśnia strzałkowego długiego", "guzowatość kości sześciennej"], ["kość piętowa", "kości śródstopia IV i V", "kość klinowata boczna"])
k("klinowate", "Kości klinowate", "ossa cuneiformia", "stopa", ["przyśrodkowa (największa)", "pośrednia (najmniejsza)", "boczna"], ["kość łódkowata", "kości śródstopia I–III"], "Ich klinowaty kształt podtrzymuje łuk poprzeczny stopy.",
  [("klinowata_1", "Kość klinowata przyśrodkowa", "os cuneiforme mediale"), ("klinowata_2", "Kość klinowata pośrednia", "os cuneiforme intermedium"), ("klinowata_3", "Kość klinowata boczna", "os cuneiforme laterale")])
k("srodstopie", "Kości śródstopia", "ossa metatarsi", "stopa", ["podstawa", "trzon", "głowa", "guzowatość V kości śródstopia"], ["kości klinowate i sześcienna", "paliczki bliższe: stawy śródstopno-paliczkowe"],
  "Do guzowatości V kości śródstopia przyczepia się mięsień strzałkowy krótki. Przy skręceniu stawu skokowego bywa ona odłamana.", [(f"srodstopie_{i}", f"{RZ[i]} kość śródstopia", f"os metatarsi {RZ[i]}") for i in range(1, 6)])
k("paliczki_stopy", "Paliczki stopy", "phalanges pedis", "stopa", ["paliczek bliższy", "paliczek środkowy (paluch go nie ma)", "paliczek dalszy"], ["kości śródstopia", "sąsiednie paliczki: stawy międzypaliczkowe"],
  "W palcu małym paliczek środkowy i dalszy bywają zrośnięte.", paliczki("stopy", "palucha", "hallucis", "pedis"))
k("trzeszczki_stopy", "Trzeszczki palucha", "ossa sesamoidea", "stopa", ["trzeszczka przyśrodkowa", "trzeszczka boczna"], ["głowa I kości śródstopia"], "Leżą w ścięgnach mięśnia zginacza krótkiego palucha i odciążają głowę I kości śródstopia.")

# Znaczniki przyczepow z zbuduj_tresc.py -> strona kosci. None: przyczep nie lezy na kosci.
MIEJSCA = {
    "potylica": "potyliczna", "poprzeczne_c": "krag_c1 krag_c2 kregi_szyjne", "zebra": "zebra", "zebro1": "zebra", "mostek": "mostek", "biodro": "miedniczna",
    "obojczyk_bok": "obojczyk", "obojczyk_dol": "obojczyk", "obojczyk_przysr": "obojczyk",
    **dict.fromkeys("brzeg_boczny brzeg_przysr dol_nad dol_pod dol_podlop grzebien_lopatki guzek_nadpan guzek_podpan kat_dolny wyr_barkowy wyr_kruczy".split(), "lopatka"),
    **dict.fromkeys("grz_nadkl_boczny guz_naramienna guzek_mn guzek_mn_grzebien guzek_wi guzek_wi_grzebien nadkl_boczny nadkl_przysr ramienna_przod ramienna_przysr ramienna_tyl".split(), "ramienna"),
    **dict.fromkeys("guz_promien promien_bok promien_gora promien_przod promien_przod_dal promien_rylc promien_tyl".split(), "promieniowa"),
    **dict.fromkeys("dziobiasty guz_lokc lokciowa_brzeg lokciowa_przod lokciowa_tyl wyr_lokciowy".split(), "lokciowa"),
    **dict.fromkeys("czworob_wi glowkowata grochowata haczykowata lodeczkowata".split(), "nadgarstek"),
    **dict.fromkeys("srodr1 srodr2 srodr3 srodr3_trzon srodr5 srodr_trzony".split(), "srodrecze"),
    **dict.fromkeys("kciuk_bl kciuk_dal maly_bl pal_dal pal_srod rozc_grz rozc_grz2 rozc_grz5".split(), "paliczki_reki"),
    # tulow, szyja i glowa
    **dict.fromkeys("trzony_l poprz_l kolcz_l".split(), "kregi_ledzwiowe"), **dict.fromkeys("poprz_p kolcz_p trzony_p".split(), "kregi_piersiowe"), "trzony_c": "kregi_szyjne",
    "kolcz_szp": "kregi_szyjne kregi_piersiowe", "kolcz_pl": "kregi_piersiowe kregi_ledzwiowe", "kolcz_all": "krag_c2 kregi_szyjne kregi_piersiowe kregi_ledzwiowe", "kolcz_c2": "krag_c2", "poprz_c1": "krag_c1",
    **dict.fromkeys("zebra_gorne zebra_dolne zebro2 zebro12".split(), "zebra"), "chrz_zebr": "chrzastki_zebrowe", "mostek_dol": "mostek", "lopatka_gora": "lopatka",
    **dict.fromkeys("karkowa_dol potyl_podst".split(), "potyliczna"), **dict.fromkeys("sutk rylc skal".split(), "skroniowa"), **dict.fromkeys("zuch_brzeg zuch_przod zuch_wewn zuch_kat zuch_dziob zuch_klyk".split(), "zuchwa"),
    "gnyk": "gnykowa", **dict.fromkeys("tarcz pierc nalewk".split(), "krtan"), "kosteczki_sl": "kosteczki", **dict.fromkeys("skrzyd oczodol".split(), "klinowa"), "podnieb": "podniebienna", "luk_jarzm": "jarzmowa skroniowa",
    "dol_skron": "skroniowa ciemieniowa czolowa klinowa", "szcz": "szczeka", "szcz_oczodol": "szczeka", "czolo": "czolowa", "nos": "nosowa", "jarzm": "jarzmowa",
    # miednica i konczyna dolna
    **dict.fromkeys("dol_biodrowy biodro_posladk kolec_ppg kolec_ppd blona_zasl kolec_kulsz guz_kulsz lonowa_gora lonowa_dol".split(), "miedniczna"), "spojenie": "miedniczna spojenie_lonowe", "skora_nosa": "chrzastki_nosa", "krzyz": "krzyzowa", "guzicz": "guziczna",
    **dict.fromkeys("kret_mn kret_wi guz_posladk grzeb_miedzykret dol_kret kresa udowa_przod kresa_grzeb guzek_przyw udo_klyk_przysr udo_klyk_bok".split(), "udowa"), "rzepka": "rzepka",
    **dict.fromkeys("guz_piszcz gesia klykiec_piszcz piszcz_bok piszcz_tyl".split(), "piszczelowa"), **dict.fromkeys("glowa_strz strz_przod strz_bok strz_tyl".split(), "strzalkowa"),
    **dict.fromkeys("guz_piet guz_piet_pod piet_grzbiet piet_podeszwa".split(), "pietowa"), "lodk": "lodkowata", "szesc": "szescienna", "klin1": "klinowate", **dict.fromkeys("srodst1 srodst5 srodst_trzony".split(), "srodstopie"),
    **dict.fromkeys("pal1_bl_st pal1_dal_st pal5_bl_st pal_bl_st pal_dal_st pal_srod_st".split(), "paliczki_stopy"), "trzeszczki": "trzeszczki_stopy",
    # wiezadla, powiezie, sciegna, skora
    **dict.fromkeys("""blona troczek sciegna_fdp rozc_dlon pasmo blona_gol sciegna_zgd srodek_sc kresa_biala powiez_pl krocze krocze_skora powiez_szyi skora szew_gardla sciana_gardla jezyk
                       skora_czola powieki wargi kacik powiez_policzka skora_brody twardowka
                       skora_dloni torebka_kol jadro cewka czepiec malzowina_u""".split(), ""),
}
# Dokladniejszy zakres niz wynika ze znacznikow (miesien, strona) -> strony kosci.
ZAMIAST = {
    ("piersiowy_wiekszy", "P"): "obojczyk mostek chrzastki_zebrowe",
    ("czworoboczny", "P"): "potyliczna kregi_szyjne kregi_piersiowe", ("najszerszy_grzbietu", "P"): "kregi_piersiowe kregi_ledzwiowe krzyzowa miedniczna zebra lopatka",
    ("rownolegloboczny_wiekszy", "P"): "kregi_piersiowe", ("rownolegloboczny_mniejszy", "P"): "kregi_szyjne kregi_piersiowe",
    ("biodrowo_zebrowy", "K"): "zebra kregi_szyjne", ("polkolcowy", "P"): "kregi_piersiowe kregi_szyjne", ("polkolcowy", "K"): "krag_c2 kregi_szyjne kregi_piersiowe potyliczna",
    ("wielodzielny", "P"): "krzyzowa kregi_ledzwiowe kregi_piersiowe kregi_szyjne", ("skrecajace", "P"): "kregi_ledzwiowe kregi_piersiowe kregi_szyjne", ("miedzykolcowe", "P"): "kregi_szyjne kregi_piersiowe kregi_ledzwiowe",
    ("dzwigacze_zeber", "P"): "kregi_szyjne kregi_piersiowe", ("najdluzszy", "P"): "krzyzowa miedniczna kregi_ledzwiowe kregi_piersiowe kregi_szyjne", ("najdluzszy", "K"): "krag_c2 kregi_szyjne kregi_piersiowe kregi_ledzwiowe zebra skroniowa",
    ("pochyly_przedni", "P"): "kregi_szyjne", ("pochyly_srodkowy", "P"): "krag_c2 kregi_szyjne", ("pochyly_tylny", "P"): "kregi_szyjne", ("dlugi_glowy", "P"): "kregi_szyjne",
    ("dlugi_szyi", "P"): "kregi_szyjne kregi_piersiowe", ("dlugi_szyi", "K"): "krag_c1 krag_c2 kregi_szyjne", ("dzwigacz_jadra", "P"): "",
    ("glistowate", "K"): "", ("podniebienia", "K"): "",   # koncza sie poza koscia: na rozciegnach palcow i w podniebieniu miekkim
}
# Przyczepy, ktorych znaczniki quizu nie rozrozniaja.
DODATKOWE = {("biodrowo_ledzwiowy", "P"): "kregi_piersiowe krazki", ("ledzwiowy_mniejszy", "P"): "krazki", ("podobojczykowy", "P"): "chrzastki_zebrowe",
             ("skosny_wewnetrzny_brzucha", "K"): "chrzastki_zebrowe", ("dzwigacz_wargi_gornej", "P"): "jarzmowa", ("odwracacz", "P"): "lokciowa", ("naprezacz_powiezi", "K"): "piszczelowa", ("zwieracze_gardla", "P"): "zuchwa"}
