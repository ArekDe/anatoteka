"""Opisy nerwow. STATUS: szkic, wymaga sprawdzenia przez osobe z wiedza medyczna.

Id sa te same co w ilustracje/konfiguracja.py. Miesnie z atlasu aplikacja dopisuje sama;
"ruch" wymienia tylko to, czego w atlasie nie ma albo co warto uscislic.
"""
DZIALY = [("gorna", "Kończyna górna"), ("tulow", "Szyja i tułów"), ("dolna", "Kończyna dolna"), ("czaszkowe", "Nerwy czaszkowe")]
NERWY = []

def n(id, pl, lat, dzial, korzenie, przebieg, ruch=(), czucie="", uszkodzenie="", model="", miesnie=None):
    NERWY.append(dict(id=id, pl=pl, lat=lat, dzial=dzial, korzenie=korzenie, przebieg=przebieg, ruch=list(ruch), czucie=czucie,
                      uszkodzenie=uszkodzenie, modelUwaga=model, miesnie=miesnie))

# ---------------- KONCZYNA GORNA
n("splot_ramienny", "Splot ramienny", "plexus brachialis", "gorna", "C5–Th1",
  "Korzenie C5–Th1 łączą się w trzy pnie: górny (C5–C6), środkowy (C7) i dolny (C8–Th1). Pnie dzielą się na części przednie i tylne, a te tworzą trzy pęczki: boczny, przyśrodkowy i tylny. Nazwy pęczków mówią, jak leżą względem tętnicy pachowej.",
  ["mięśnie kończyny górnej i większość mięśni obręczy barkowej (czworoboczny unerwia nerw dodatkowy)"], "Prawie cała kończyna górna.",
  "Górna część (porażenie Erba): ramię zwisa przywiedzione i zrotowane do wewnątrz, łokieć jest wyprostowany, a przedramię nawrócone. Dolna część (porażenie Klumpkego): słabną mięśnie ręki.",
  "Pęczek boczny i przyśrodkowy są w modelu uproszczone.")
n("grzbietowy_lopatki", "Nerw grzbietowy łopatki", "n. dorsalis scapulae", "gorna", "C4–C5", "Przebija mięsień pochyły środkowy i biegnie pod mięśniem dźwigaczem łopatki oraz równoległobocznymi, wzdłuż brzegu przyśrodkowego łopatki.",
  czucie="Nie unerwia skóry.", uszkodzenie="Słabnie cofanie łopatki. Łopatka odsuwa się od kręgosłupa i lekko odstaje.")
n("piersiowy_dlugi", "Nerw piersiowy długi", "n. thoracicus longus", "gorna", "C5–C7", "Schodzi po bocznej ścianie klatki piersiowej, na powierzchni mięśnia zębatego przedniego.",
  czucie="Nie unerwia skóry.", uszkodzenie="Łopatka skrzydlata: brzeg przyśrodkowy odstaje, najmocniej przy odpychaniu się od ściany. Trudno unieść ramię powyżej poziomu.")
n("nadlopatkowy", "Nerw nadłopatkowy", "n. suprascapularis", "gorna", "C5–C6", "Odchodzi od pnia górnego. Przechodzi przez wcięcie łopatki do dołu nadgrzebieniowego, a potem wokół bocznego brzegu grzebienia łopatki do dołu podgrzebieniowego.",
  czucie="Nie unerwia większego pola skóry. Daje gałązki do stawu ramiennego i barkowo-obojczykowego.", uszkodzenie="Słabnie odwodzenie i rotacja zewnętrzna ramienia, a mięśnie w dołach łopatki zanikają. Typowe miejsce ucisku to wcięcie łopatki.")
n("podobojczykowy", "Nerw podobojczykowy", "n. subclavius", "gorna", "C5–C6", "Krótka gałązka pnia górnego. Biegnie przed splotem do mięśnia podobojczykowego.", czucie="Nie unerwia skóry.")
n("piersiowy_boczny", "Nerw piersiowy boczny", "n. pectoralis lateralis", "gorna", "C5–C7", "Odchodzi od pęczka bocznego i stąd ma nazwę. Dochodzi do mięśnia piersiowego większego od tyłu.",
  czucie="Nie unerwia skóry.", uszkodzenie="Słabnie przywodzenie i rotacja wewnętrzna ramienia.")
n("piersiowy_przysrodkowy", "Nerw piersiowy przyśrodkowy", "n. pectoralis medialis", "gorna", "C8–Th1", "Odchodzi od pęczka przyśrodkowego. Zwykle przebija mięsień piersiowy mniejszy i wchodzi do większego.",
  czucie="Nie unerwia skóry.", uszkodzenie="Słabną mięsień piersiowy mniejszy i dolna część większego.")
n("podlopatkowy", "Nerwy podłopatkowe", "nn. subscapulares", "gorna", "C5–C6", "Górny i dolny odchodzą od pęczka tylnego. Biegną po przedniej powierzchni łopatki.",
  ["górny: mięsień podłopatkowy", "dolny: mięsień podłopatkowy i obły większy"], "Nie unerwiają skóry.", "Słabnie rotacja wewnętrzna ramienia.")
n("piersiowo_grzbietowy", "Nerw piersiowo-grzbietowy", "n. thoracodorsalis", "gorna", "C6–C8", "Odchodzi od pęczka tylnego. Biegnie z tętnicą piersiowo-grzbietową do mięśnia najszerszego grzbietu.",
  czucie="Nie unerwia skóry.", uszkodzenie="Słabnie przywodzenie i prostowanie ramienia, na przykład przy podciąganiu się.")
n("pachowy", "Nerw pachowy", "n. axillaris", "gorna", "C5–C6", "Odchodzi od pęczka tylnego. Przechodzi przez otwór czworoboczny i owija się od tyłu wokół szyjki chirurgicznej kości ramiennej.",
  czucie="Skóra bocznej powierzchni barku i górnej części ramienia.", uszkodzenie="Zdarza się przy zwichnięciu stawu ramiennego i złamaniu szyjki chirurgicznej. Słabnie odwodzenie ramienia, a skóra nad mięśniem naramiennym drętwieje.")
n("miesniowo_skorny", "Nerw mięśniowo-skórny", "n. musculocutaneus", "gorna", "C5–C7", "Odchodzi od pęczka bocznego. Przebija mięsień kruczo-ramienny i biegnie między mięśniem dwugłowym a ramiennym. Kończy się jako nerw skórny boczny przedramienia.",
  czucie="Boczna strona przedramienia.", uszkodzenie="Słabnie zginanie łokcia i odwracanie przedramienia. Odruch z mięśnia dwugłowego jest osłabiony.")
n("promieniowy", "Nerw promieniowy", "n. radialis", "gorna", "C5–Th1", "Największa gałąź pęczka tylnego. Biegnie w bruździe nerwu promieniowego na tylnej stronie kości ramiennej. Przed nadkłykciem bocznym dzieli się na gałąź powierzchowną (skórną) i głęboką (ruchową).",
  ["prostowniki łokcia, nadgarstka i palców", "boczna część mięśnia ramiennego"], "Tylna strona ramienia i przedramienia oraz grzbiet ręki od strony promieniowej.",
  "Ręka opadająca: nie da się wyprostować nadgarstka i palców. Typowe przyczyny to złamanie trzonu kości ramiennej i długi ucisk ramienia.")
n("miedzykostny_tylny", "Nerw międzykostny tylny", "n. interosseus posterior", "gorna", "C7–C8", "Przedłużenie gałęzi głębokiej nerwu promieniowego za mięśniem odwracaczem. Biegnie między warstwami prostowników do nadgarstka.",
  czucie="Nie unerwia skóry. Daje gałązki do stawów nadgarstka.", uszkodzenie="Nie da się wyprostować palców i kciuka. Nadgarstek prostuje się, ale odchyla w stronę promieniową. Czucie jest prawidłowe.",
  miesnie="prostownik_palcow prostownik_palca_malego prostownik_lokciowy_nadgarstka odwodziciel_dlugi_kciuka prostownik_krotki_kciuka prostownik_dlugi_kciuka prostownik_wskaziciela")
n("posrodkowy", "Nerw pośrodkowy", "n. medianus", "gorna", "C6–Th1 (często także C5)", "Powstaje z pęczków bocznego i przyśrodkowego. Biegnie z tętnicą ramienną do dołu łokciowego, przechodzi między głowami mięśnia nawrotnego obłego, a potem między zginaczem powierzchownym a głębokim palców. Do ręki wchodzi przez kanał nadgarstka.",
  czucie="Dłoniowa strona kciuka, palców II i III oraz połowy IV.", uszkodzenie="Zespół cieśni nadgarstka: drętwieją palce I–III, najczęściej w nocy, a z czasem zanika kłąb kciuka. Przy uszkodzeniu wyżej nie zginają się palce II i III (ręka błogosławiąca).")
n("miedzykostny_przedni", "Nerw międzykostny przedni", "n. interosseus anterior", "gorna", "C7–Th1", "Odchodzi od nerwu pośrodkowego poniżej łokcia. Biegnie na błonie międzykostnej do mięśnia nawrotnego czworobocznego.",
  ["zginacz głęboki palców: część do palców II i III"], "Nie unerwia skóry. Daje gałązki do stawów nadgarstka.", "Nie da się złożyć kciuka i palca wskazującego w kółko (znak „OK”). Czucie jest prawidłowe.",
  miesnie="zginacz_dlugi_kciuka zginacz_gleboki_palcow nawrotny_czworoboczny")
n("lokciowy", "Nerw łokciowy", "n. ulnaris", "gorna", "C8–Th1 (często także C7)", "Przedłużenie pęczka przyśrodkowego. Biegnie za nadkłykciem przyśrodkowym, gdzie leży tuż pod skórą. Dalej idzie wzdłuż przyśrodkowej strony przedramienia i wchodzi do ręki przez kanał Guyona.",
  czucie="Palec V i połowa palca IV oraz łokciowa strona ręki.", uszkodzenie="Ręka szponiasta: palce IV i V są zgięte w stawach międzypaliczkowych. Występuje też objaw Fromenta. Typowe miejsce ucisku to rowek za nadkłykciem przyśrodkowym.")
n("skorny_przysr_ramienia", "Nerw skórny przyśrodkowy ramienia", "n. cutaneus brachii medialis", "gorna", "C8–Th1", "Cienka gałąź pęczka przyśrodkowego.", czucie="Przyśrodkowa strona ramienia.")
n("skorny_przysr_przedramienia", "Nerw skórny przyśrodkowy przedramienia", "n. cutaneus antebrachii medialis", "gorna", "C8–Th1", "Gałąź pęczka przyśrodkowego. Biegnie przy żyle odłokciowej i dzieli się na gałąź przednią i tylną.", czucie="Przyśrodkowa strona przedramienia.")

# ---------------- SZYJA I TULOW
n("splot_szyjny", "Splot szyjny", "plexus cervicalis", "tulow", "C1–C4", "Tworzą go gałęzie przednie nerwów C1–C4, pod mięśniem mostkowo-obojczykowo-sutkowym. Gałęzie skórne wychodzą w połowie tylnego brzegu tego mięśnia, w tak zwanym punkcie nerwowym. Gałęzie ruchowe tworzą pętlę szyjną i nerw przeponowy.",
  ["przez pętlę szyjną: mięśnie pod kością gnykową", "przez nerw przeponowy: przepona", "gałązki do czworobocznego i mostkowo-obojczykowo-sutkowego"],
  "Skóra szyi, okolicy ucha, potylicy za uchem i okolicy nadobojczykowej: nerwy potyliczny mniejszy, uszny wielki, poprzeczny szyi i nadobojczykowe.", "Drętwieje skóra szyi i okolicy ucha, na przykład po operacji na szyi.", "Przebieg w modelu jest uproszczony.")
n("przeponowy", "Nerw przeponowy", "n. phrenicus", "tulow", "C3–C5 (głównie C4)", "Schodzi po przedniej powierzchni mięśnia pochyłego przedniego, wchodzi do klatki piersiowej i biegnie obok osierdzia do przepony.",
  czucie="Opłucna i osierdzie oraz otrzewna pod środkiem przepony. Dlatego jej podrażnienie może dawać ból barku.", uszkodzenie="Połowa przepony jest porażona i ustawia się wysoko, a głęboki wdech jest utrudniony. Obustronne uszkodzenie albo uraz rdzenia powyżej C3 zagraża życiu.",
  model="Przebieg w modelu jest uproszczony.")
n("podpotyliczny", "Nerw podpotyliczny", "n. suboccipitalis", "tulow", "C1", "Gałąź tylna nerwu C1. Przechodzi między kością potyliczną a łukiem tylnym kręgu szczytowego do trójkąta podpotylicznego.", czucie="Zwykle nie unerwia skóry.", model="Przebieg w modelu jest uproszczony.")
n("galezie_tylne", "Gałęzie tylne nerwów rdzeniowych", "rami posteriores nervorum spinalium", "tulow", "wszystkie nerwy rdzeniowe", "Każdy nerw rdzeniowy tuż za otworem międzykręgowym dzieli się na grubszą gałąź przednią i cieńszą tylną. Tylna kieruje się do grzbietu i dzieli na gałązkę przyśrodkową i boczną. Gałąź tylna C2 to nerw potyliczny większy.",
  czucie="Pas skóry po obu stronach kręgosłupa oraz tył głowy (nerw potyliczny większy). Gałązki przyśrodkowe dochodzą też do stawów międzykręgowych.",
  uszkodzenie="Podrażnienie nerwu potylicznego większego daje ból od karku do czubka głowy.", model="Przebieg w modelu jest uproszczony.")
n("rdzen", "Rdzeń kręgowy i korzenie nerwów", "medulla spinalis, radices nervorum spinalium", "tulow", "31 par nerwów rdzeniowych",
  "Rdzeń kończy się u dorosłych zwykle na wysokości L1–L2. Niżej w kanale kręgowym biegną już tylko korzenie, czyli ogon koński. Korzenie przednie są ruchowe, a tylne czuciowe.",
  uszkodzenie="Zespół ogona końskiego: ból i niedowład nóg, brak czucia w kroczu i kłopoty z oddawaniem moczu. To stan nagły.", model="Model pokazuje rdzeń w oponie twardej.")
n("miedzyzebrowe", "Nerwy międzyżebrowe", "nn. intercostales", "tulow", "Th1–Th12", "Gałęzie przednie nerwów piersiowych. Biegną w bruździe na dolnym brzegu żebra, pod żyłą i tętnicą. Dolne przechodzą dalej w ścianę brzucha. Ostatni z nich, spod żebra XII, nazywa się nerwem podżebrowym.",
  czucie="Pasy skóry na klatce i brzuchu. Th4 wypada na wysokości brodawek sutkowych, a Th10 na wysokości pępka.", uszkodzenie="Ból opasujący klatkę piersiową, na przykład w półpaścu albo po złamaniu żebra.")
n("pien_wspolczulny", "Pień współczulny", "truncus sympathicus", "tulow", "włókna z Th1–L2", "Łańcuch zwojów po obu stronach kręgosłupa. Należy do układu autonomicznego.",
  uszkodzenie="Uszkodzenie części szyjnej daje zespół Hornera: opadającą powiekę, wąską źrenicę i brak potu na twarzy.", model="Odcinek lędźwiowy i krzyżowy jest w modelu uproszczony.")
n("biodrowo_podbrzuszny", "Nerw biodrowo-podbrzuszny", "n. iliohypogastricus", "tulow", "L1 (często także Th12)", "Odchodzi od splotu lędźwiowego. Biegnie nad grzebieniem biodrowym w ścianie brzucha.",
  ["dolna część mięśnia skośnego wewnętrznego i poprzecznego brzucha"], "Skóra nad spojeniem łonowym i boczna część pośladka.")
n("biodrowo_pachwinowy", "Nerw biodrowo-pachwinowy", "n. ilioinguinalis", "tulow", "L1", "Biegnie poniżej nerwu biodrowo-podbrzusznego i przechodzi przez kanał pachwinowy.",
  ["dolna część mięśnia skośnego wewnętrznego i poprzecznego brzucha"], "Pachwina, górna część przyśrodkowej strony uda i przednia część narządów płciowych.", "Ból w pachwinie, czasem po operacji przepukliny.")
n("plciowo_udowy", "Nerw płciowo-udowy", "n. genitofemoralis", "tulow", "L1–L2", "Przebija mięsień lędźwiowy większy i dzieli się na gałąź płciową i udową.", czucie="Mały obszar skóry pod więzadłem pachwinowym i część narządów płciowych.")
n("sromowy", "Nerw sromowy", "n. pudendus", "tulow", "S2–S4", "Wychodzi z miednicy przez otwór kulszowy większy, okrąża kolec kulszowy i wraca przez otwór kulszowy mniejszy do kanału sromowego.",
  czucie="Krocze i narządy płciowe.", uszkodzenie="Ból krocza nasilany siedzeniem, na przykład u kolarzy, oraz kłopoty z trzymaniem moczu i stolca.")

# ---------------- KONCZYNA DOLNA
n("splot_ledzwiowy", "Splot lędźwiowy", "plexus lumbalis", "dolna", "L1–L4 (często także Th12)", "Leży w mięśniu lędźwiowym większym, przed wyrostkami poprzecznymi kręgów. Jego największe gałęzie to nerw udowy i nerw zasłonowy.",
  ["przez gałęzie: przednia i przyśrodkowa grupa mięśni uda, dolna część mięśni brzucha"], "Pachwina, przednia, boczna i przyśrodkowa strona uda oraz przyśrodkowa strona goleni.", "Słabnie zginanie biodra i prostowanie kolana, a przednia strona uda drętwieje.")
n("splot_krzyzowy", "Splot krzyżowy", "plexus sacralis", "dolna", "L4–S4", "Leży w miednicy na przedniej powierzchni mięśnia gruszkowatego. Prawie wszystkie jego gałęzie wychodzą przez otwór kulszowy większy. Największa z nich to nerw kulszowy.",
  ["przez gałęzie: mięśnie pośladka, tylna grupa uda oraz wszystkie mięśnie goleni i stopy"], "Tylna strona uda, krocze oraz goleń i stopa poza stroną przyśrodkową.", "Zależy od zajętej gałęzi. Najczęściej słabnie stopa, a ból biegnie od pośladka w dół nogi.")
n("skorny_boczny_uda", "Nerw skórny boczny uda", "n. cutaneus femoris lateralis", "dolna", "L2–L3", "Przechodzi pod więzadłem pachwinowym blisko kolca biodrowego przedniego górnego.", czucie="Boczna strona uda.",
  uszkodzenie="Meralgia z parestezjami: piecze i drętwieje boczna strona uda. Sprzyja temu ciasny pas albo spodnie.")
n("udowy", "Nerw udowy", "n. femoralis", "dolna", "L2–L4", "Największa gałąź splotu lędźwiowego. Biegnie między mięśniem lędźwiowym większym a biodrowym i wchodzi na udo pod więzadłem pachwinowym, bocznie od tętnicy udowej.",
  czucie="Przednia strona uda, a przez nerw udowo-goleniowy także przyśrodkowa strona goleni.", uszkodzenie="Słabnie prostowanie kolana i zginanie biodra. Odruch kolanowy jest osłabiony.")
n("udowo_goleniowy", "Nerw udowo-goleniowy", "n. saphenus", "dolna", "L3–L4", "Najdłuższa gałąź skórna nerwu udowego. Przechodzi przez kanał przywodzicieli, a na goleni towarzyszy żyle odpiszczelowej.", czucie="Przyśrodkowa strona kolana i goleni oraz brzeg przyśrodkowy stopy.",
  uszkodzenie="Drętwieje przyśrodkowa strona goleni, na przykład po operacji kolana.")
n("zaslonowy", "Nerw zasłonowy", "n. obturatorius", "dolna", "L2–L4", "Biegnie po bocznej ścianie miednicy i przez kanał zasłonowy wychodzi na przyśrodkową stronę uda. Dzieli się na gałąź przednią i tylną.",
  ["z przywodziciela wielkiego tylko część przywodzicielowa"], "Przyśrodkowa strona uda.", "Słabnie przywodzenie uda. Podczas chodu noga odchyla się na zewnątrz.")
n("posladkowy_gorny", "Nerw pośladkowy górny", "n. gluteus superior", "dolna", "L4–S1", "Wychodzi z miednicy przez otwór kulszowy większy, nad mięśniem gruszkowatym.", czucie="Nie unerwia skóry.",
  uszkodzenie="Objaw Trendelenburga: przy staniu na chorej nodze miednica opada po zdrowej stronie.")
n("posladkowy_dolny", "Nerw pośladkowy dolny", "n. gluteus inferior", "dolna", "L5–S2", "Wychodzi z miednicy przez otwór kulszowy większy, pod mięśniem gruszkowatym.", czucie="Nie unerwia skóry.", uszkodzenie="Słabnie prostowanie biodra. Trudno wstać z krzesła i wchodzić po schodach.", model="Przebieg w modelu jest uproszczony.")
n("krotkie_biodra", "Nerwy krótkich mięśni biodra", "n. musculi piriformis, n. musculi obturatorii interni, n. musculi quadrati femoris", "dolna", "L4–S2", "Krótkie gałązki splotu krzyżowego do mięśni, które obracają udo na zewnątrz.", ["nerw zasłaniacza wewnętrznego: także bliźniaczy górny", "nerw czworobocznego uda: także bliźniaczy dolny"], "Nie unerwiają skóry. Dają gałązki do stawu biodrowego.",
  model="Nerw mięśnia zasłaniacza wewnętrznego jest w modelu uproszczony.")
n("skorny_tylny_uda", "Nerw skórny tylny uda", "n. cutaneus femoris posterior", "dolna", "S1–S3", "Wychodzi z miednicy pod mięśniem gruszkowatym i biegnie po tylnej stronie uda, obok nerwu kulszowego.", czucie="Dolna część pośladka i tylna strona uda.")
n("kulszowy", "Nerw kulszowy", "n. ischiadicus", "dolna", "L4–S3", "Najgrubszy nerw ciała. Wychodzi z miednicy zwykle pod mięśniem gruszkowatym i biegnie pod mięśniami tylnej strony uda. Nad dołem podkolanowym dzieli się na nerw piszczelowy i strzałkowy wspólny.",
  ["z przywodziciela wielkiego tylko część kulszowa", "przez gałęzie końcowe: wszystkie mięśnie goleni i stopy"], "Przez gałęzie: goleń i stopa poza stroną przyśrodkową.",
  "Rwa kulszowa: ból od pośladka do stopy, zwykle z ucisku korzenia L5 albo S1. Ból nasila się w teście Lasègue’a.",
  miesnie="dwuglowy_uda polsciegnisty polbloniasty przywodziciel_wielki")
n("piszczelowy", "Nerw piszczelowy", "n. tibialis", "dolna", "L4–S3", "Biegnie środkiem dołu podkolanowego i w głębi łydki. Za kostką przyśrodkową przechodzi przez kanał stępu i dzieli się na nerwy podeszwowe.",
  ["z dwugłowego uda tylko głowa długa", "przez nerwy podeszwowe: mięśnie podeszwy"], "Podeszwa i pięta.", "Nie da się stanąć na palcach. Zespół kanału stępu daje pieczenie podeszwy. Odruch ze ścięgna Achillesa jest osłabiony.")
n("strzalkowy_wspolny", "Nerw strzałkowy wspólny", "n. fibularis communis", "dolna", "L4–S2", "Biegnie po bocznej stronie dołu podkolanowego i owija się wokół szyjki strzałki. Tam dzieli się na nerw strzałkowy głęboki i powierzchowny.",
  ["z dwugłowego uda tylko głowa krótka", "przez gałęzie końcowe: prostowniki stopy i mięśnie strzałkowe"], "Górna część bocznej strony goleni.", "Stopa opadająca. Typowe przyczyny to złamanie szyjki strzałki, ciasny gips i długie zakładanie nogi na nogę.")
n("strzalkowy_gleboki", "Nerw strzałkowy głęboki", "n. fibularis profundus", "dolna", "L4–S1", "Biegnie z tętnicą piszczelową przednią między prostownikami na przedniej stronie goleni.",
  czucie="Skóra między paluchem a palcem II.", uszkodzenie="Słabnie zginanie grzbietowe stopy i stopa opada przy chodzeniu.")
n("strzalkowy_powierzchowny", "Nerw strzałkowy powierzchowny", "n. fibularis superficialis", "dolna", "L5–S1", "Biegnie między mięśniami strzałkowymi, a w dolnej części goleni wychodzi pod skórę.",
  czucie="Dolna część bocznej strony goleni i grzbiet stopy.", uszkodzenie="Słabnie nawracanie stopy, więc łatwiej ją skręcić.")
n("podeszwowy_przysrodkowy", "Nerw podeszwowy przyśrodkowy", "n. plantaris medialis", "dolna", "S1–S3", "Gałąź nerwu piszczelowego. Odpowiada nerwowi pośrodkowemu w ręce.", ["z mięśni glistowatych tylko pierwszy"], "Podeszwa od strony palucha oraz palce I–III i połowa IV.")
n("podeszwowy_boczny", "Nerw podeszwowy boczny", "n. plantaris lateralis", "dolna", "S1–S3", "Gałąź nerwu piszczelowego. Odpowiada nerwowi łokciowemu w ręce.", ["z mięśni glistowatych od drugiego do czwartego"], "Podeszwa od strony palca małego oraz palec V i połowa IV.")
n("lydkowy", "Nerw łydkowy", "n. suralis", "dolna", "S1–S2", "Powstaje z połączenia gałęzi nerwu piszczelowego i strzałkowego wspólnego. Biegnie za kostką boczną.", czucie="Tylno-boczna strona dolnej części goleni i brzeg boczny stopy.",
  uszkodzenie="Zaburzenia są tylko czuciowe. Dlatego lekarze pobierają go do przeszczepów i biopsji.")

# ---------------- CZASZKOWE
n("cz1", "Nerw węchowy (I)", "n. olfactorius", "czaszkowe", "nerw czaszkowy I", "Włókna z błony śluzowej nosa przechodzą przez blaszkę sitową do opuszki węchowej.", czucie="Węch.", uszkodzenie="Utrata węchu, na przykład po urazie głowy.", model="Model pokazuje też opuszkę i pasmo węchowe.")
n("cz2", "Nerw wzrokowy (II)", "n. opticus", "czaszkowe", "nerw czaszkowy II", "Biegnie od gałki ocznej przez kanał wzrokowy do skrzyżowania wzrokowego.", czucie="Wzrok.", uszkodzenie="Ślepota jednego oka. Uszkodzenie za skrzyżowaniem daje ubytek pola widzenia w obu oczach.")
n("cz3", "Nerw okoruchowy (III)", "n. oculomotorius", "czaszkowe", "nerw czaszkowy III", "Wchodzi do oczodołu przez szczelinę oczodołową górną.", ["mięśnie proste oka: górny, dolny i przyśrodkowy", "mięsień skośny dolny oka", "przywspółczulnie: zwieracz źrenicy i mięsień rzęskowy"], uszkodzenie="Opada powieka, oko odchyla się w dół i na zewnątrz, a źrenica jest szeroka.")
n("cz4", "Nerw bloczkowy (IV)", "n. trochlearis", "czaszkowe", "nerw czaszkowy IV", "Jako jedyny wychodzi z tylnej strony pnia mózgu.", ["tylko mięsień skośny górny oka"], uszkodzenie="Podwójne widzenie przy patrzeniu w dół, na przykład na schodach.")
n("cz5", "Nerw trójdzielny (V)", "n. trigeminus", "czaszkowe", "nerw czaszkowy V", "Dzieli się na trzy gałęzie: oczną (V1), szczękową (V2) i żuchwową (V3).", ["z dwubrzuścowego tylko brzusiec przedni", "z mięśni podniebienia miękkiego i ucha środkowego tylko napinacze"], "Skóra twarzy, zęby, jama ustna i nosowa. Czucie dotyku na przednich 2/3 języka.", "Neuralgia trójdzielna: krótkie, bardzo silne napady bólu twarzy.")
n("cz6", "Nerw odwodzący (VI)", "n. abducens", "czaszkowe", "nerw czaszkowy VI", "Wchodzi do oczodołu przez szczelinę oczodołową górną.", ["tylko mięsień prosty boczny oka"], uszkodzenie="Oko nie odwraca się na zewnątrz i pojawia się podwójne widzenie.")
n("cz7", "Nerw twarzowy (VII)", "n. facialis", "czaszkowe", "nerw czaszkowy VII", "Przechodzi przez kość skroniową, wychodzi przez otwór rylcowo-sutkowy i rozgałęzia się w śliniance przyusznej.", ["z dwubrzuścowego tylko brzusiec tylny", "z mięśni ucha środkowego tylko strzemiączkowy", "przywspółczulnie: gruczoł łzowy i ślinianki poza przyuszną"], "Smak z przednich 2/3 języka.",
  "Porażenie obwodowe (Bella): opada połowa twarzy razem z czołem, a oko się nie domyka. Przy udarze czoło zwykle działa.")
n("cz8", "Nerw przedsionkowo-ślimakowy (VIII)", "n. vestibulocochlearis", "czaszkowe", "nerw czaszkowy VIII", "Biegnie od ucha wewnętrznego przez przewód słuchowy wewnętrzny do pnia mózgu.", czucie="Słuch i równowaga.", uszkodzenie="Zawroty głowy, oczopląs i niedosłuch.")
n("cz9", "Nerw językowo-gardłowy (IX)", "n. glossopharyngeus", "czaszkowe", "nerw czaszkowy IX", "Wychodzi z czaszki przez otwór szyjny i biegnie do gardła i nasady języka.", ["z dźwigaczy gardła tylko rylcowo-gardłowy", "przywspółczulnie: ślinianka przyuszna"], "Gardło oraz tylna 1/3 języka (dotyk i smak).", "Trudności z połykaniem i brak odruchu gardłowego.")
n("cz10", "Nerw błędny (X)", "n. vagus", "czaszkowe", "nerw czaszkowy X", "Wychodzi przez otwór szyjny i biegnie z tętnicą szyjną przez szyję i klatkę piersiową aż do jamy brzusznej.", ["większość mięśni podniebienia miękkiego", "przywspółczulnie: serce, płuca i większość przewodu pokarmowego"], "Krtań i część ucha zewnętrznego.", "Chrypka i zaburzenia połykania. Języczek odchyla się w zdrową stronę.", "Model kończy się w okolicy żołądka.")
n("dodatkowy", "Nerw dodatkowy (XI)", "n. accessorius", "czaszkowe", "nerw czaszkowy XI (włókna z C1–C5)", "Wychodzi z czaszki przez otwór szyjny, przechodzi przez mięsień mostkowo-obojczykowo-sutkowy i biegnie powierzchownie przez boczny trójkąt szyi do mięśnia czworobocznego.",
  czucie="Nie unerwia skóry.", uszkodzenie="Bark opada, trudno nim wzruszyć i unieść ramię powyżej poziomu. Bywa uszkodzony przy zabiegach na szyi.")
n("cz12", "Nerw podjęzykowy (XII)", "n. hypoglossus", "czaszkowe", "nerw czaszkowy XII", "Wychodzi przez kanał nerwu podjęzykowego i biegnie łukiem do języka.", uszkodzenie="Wysunięty język zbacza w chorą stronę.")
