"""Miesnie konczyny dolnej. STATUS: szkic, wymaga sprawdzenia przez osobe z wiedza medyczna."""
def dodaj(m):
    # ---------------- BIODRO
    m("biodrowo_ledzwiowy", "Mięsień biodrowo-lędźwiowy", "m. iliopsoas", "biodro",
      ["mięsień lędźwiowy większy: trzony i krążki Th12–L5 oraz wyrostki poprzeczne (żebrowe) L1–L5", "mięsień biodrowy: dół biodrowy"], ["krętarz mniejszy kości udowej"],
      "udowy splot_ledzwiowy", "biodrowy: nerw udowy; lędźwiowy większy: gałęzie splotu lędźwiowego", "L1–L4", "biodro_zgina kreg_zgina",
      "Najsilniejszy zginacz biodra. Gdy jest skrócony, pogłębia lordozę lędźwiową; sprawdza się to testem Thomasa.", "trzony_l poprz_l dol_biodrowy", "kret_mn")
    m("ledzwiowy_mniejszy", "Mięsień lędźwiowy mniejszy", "m. psoas minor", "biodro", ["boczna powierzchnia trzonów Th12 i L1 oraz krążek między nimi"], ["wyniosłość biodrowo-łonowa i grzebień kości łonowej"],
      "splot_ledzwiowy", "gałęzie splotu lędźwiowego", "L1", "kreg_zgina miednica_tyl",
      "Słaby mięsień pomocniczy o krótkim brzuścu i długim ścięgnie. Leży na lędźwiowym większym. Wiele osób go nie ma: badania podają od 30 do 60%.", "trzony_p trzony_l", "lonowa_gora",
      rys="Kształt tego mięśnia jest w modelu uproszczony.")
    m("posladkowy_wielki", "Mięsień pośladkowy wielki", "m. gluteus maximus", "biodro",
      ["tylna część powierzchni pośladkowej kości biodrowej", "kość krzyżowa i guziczna", "więzadło krzyżowo-guzowe"], ["guzowatość pośladkowa kości udowej", "pasmo biodrowo-piszczelowe"],
      "posladkowy_dolny", "nerw pośladkowy dolny", "L5–S2", "biodro_prostuje biodro_rot_zew biodro_odwodzi biodro_przywodzi",
      "Pracuje głównie przy wstawaniu, wchodzeniu po schodach i bieganiu. Górna część odwodzi, a dolna przywodzi udo.", "biodro_posladk krzyz guzicz", "guz_posladk pasmo")
    m("posladkowy_sredni", "Mięsień pośladkowy średni", "m. gluteus medius", "biodro",
      ["powierzchnia pośladkowa kości biodrowej między kresami pośladkowymi przednią i tylną"], ["powierzchnia boczna krętarza większego"],
      "posladkowy_gorny", "nerw pośladkowy górny", "L4–S1", "biodro_odwodzi miednica_stabilizuje biodro_rot_wew",
      "Utrzymuje miednicę poziomo podczas stania na jednej nodze. Gdy jest osłabiony, miednica opada na drugą stronę (objaw Trendelenburga).", "biodro_posladk", "kret_wi")
    m("posladkowy_maly", "Mięsień pośladkowy mały", "m. gluteus minimus", "biodro",
      ["powierzchnia pośladkowa kości biodrowej między kresami pośladkowymi przednią i dolną"], ["przednia powierzchnia krętarza większego"],
      "posladkowy_gorny", "nerw pośladkowy górny", "L4–S1", "biodro_odwodzi miednica_stabilizuje biodro_rot_wew", "Leży pod pośladkowym średnim i działa razem z nim.", "biodro_posladk", "kret_wi")
    m("naprezacz_powiezi", "Mięsień naprężacz powięzi szerokiej", "m. tensor fasciae latae", "biodro",
      ["kolec biodrowy przedni górny i przednia część grzebienia biodrowego"], ["pasmo biodrowo-piszczelowe, a przez nie kłykieć boczny kości piszczelowej"],
      "posladkowy_gorny", "nerw pośladkowy górny", "L4–S1", "biodro_zgina biodro_odwodzi biodro_rot_wew", "Napina pasmo biodrowo-piszczelowe i dzięki temu stabilizuje wyprostowane kolano.", "kolec_ppg biodro", "pasmo")
    m("gruszkowaty", "Mięsień gruszkowaty", "m. piriformis", "biodro", ["powierzchnia miedniczna kości krzyżowej"], ["wierzchołek krętarza większego"],
      "krotkie_biodra", "nerw mięśnia gruszkowatego", "S1–S2", "biodro_rot_zew biodro_odwodzi",
      "Dzieli otwór kulszowy większy na dwie części. Nerw kulszowy zwykle wychodzi pod nim, dlatego napięty mięsień może go uciskać.", "krzyz", "kret_wi")
    m("zaslaniacz_wewnetrzny", "Mięsień zasłaniacz wewnętrzny", "m. obturatorius internus", "biodro", ["wewnętrzna powierzchnia błony zasłonowej i brzegi otworu zasłonionego"], ["przyśrodkowa powierzchnia krętarza większego"],
      "krotkie_biodra", "nerw mięśnia zasłaniacza wewnętrznego", "L5–S2", "biodro_rot_zew biodro_odwodzi", "Wychodzi z miednicy przez otwór kulszowy mniejszy i zagina się na kości kulszowej jak na bloczku.", "blona_zasl", "kret_wi")
    m("blizniacze", "Mięśnie bliźniacze", "mm. gemelli", "biodro", ["bliźniaczy górny: kolec kulszowy", "bliźniaczy dolny: guz kulszowy"], ["przyśrodkowa powierzchnia krętarza większego, razem z zasłaniaczem wewnętrznym"],
      "krotkie_biodra", "górny: nerw mięśnia zasłaniacza wewnętrznego; dolny: nerw mięśnia czworobocznego uda", "L4–S2", "biodro_rot_zew biodro_odwodzi", "Leżą nad i pod ścięgnem zasłaniacza wewnętrznego i razem z nim działają.", "kolec_kulsz guz_kulsz", "kret_wi")
    m("czworoboczny_uda", "Mięsień czworoboczny uda", "m. quadratus femoris", "biodro", ["boczny brzeg guza kulszowego"], ["grzebień międzykrętarzowy kości udowej"],
      "krotkie_biodra", "nerw mięśnia czworobocznego uda", "L4–S1", "biodro_rot_zew biodro_przywodzi", "Krótki i silny rotator zewnętrzny. Leży tuż pod nerwem kulszowym.", "guz_kulsz", "grzeb_miedzykret")
    m("zaslaniacz_zewnetrzny", "Mięsień zasłaniacz zewnętrzny", "m. obturatorius externus", "biodro", ["zewnętrzna powierzchnia błony zasłonowej i brzegi otworu zasłonionego"], ["dół krętarzowy kości udowej"],
      "zaslonowy", "nerw zasłonowy", "L3–L4", "biodro_rot_zew biodro_przywodzi", "Otacza szyjkę kości udowej od dołu i od tyłu.", "blona_zasl", "dol_kret")
    # ---------------- UDO: grupa przednia
    m("krawiecki", "Mięsień krawiecki", "m. sartorius", "udo_przod", ["kolec biodrowy przedni górny"], ["górna część przyśrodkowej powierzchni kości piszczelowej (gęsia stopka)"],
      "udowy", "nerw udowy", "L2–L3", "biodro_zgina biodro_odwodzi biodro_rot_zew kolano_zgina kolano_rot_wew", "Najdłuższy mięsień ciała. Wszystkie jego działania razem dają siad ze skrzyżowanymi nogami.", "kolec_ppg", "gesia")
    m("czworoglowy_uda", "Mięsień czworogłowy uda", "m. quadriceps femoris", "udo_przod",
      ["prosty uda: kolec biodrowy przedni dolny i górny brzeg panewki", "obszerny boczny: krętarz większy i warga boczna kresy chropawej", "obszerny przyśrodkowy: warga przyśrodkowa kresy chropawej", "obszerny pośredni: przednia powierzchnia trzonu kości udowej"],
      ["podstawa rzepki, a przez więzadło rzepki guzowatość kości piszczelowej"], "udowy", "nerw udowy", "L2–L4", "kolano_prostuje biodro_zgina",
      "Biodro zgina tylko mięsień prosty uda. Odruch kolanowy sprawdza segmenty L2–L4. Najgłębsze włókna tworzą mięsień stawowy kolana, który podciąga torebkę stawową.", "kolec_ppd kret_wi kresa udowa_przod", "rzepka guz_piszcz")
    m("stawowy_kolana", "Mięsień stawowy kolana", "m. articularis genus", "udo_przod", ["przednia powierzchnia dolnej części trzonu kości udowej"], ["kaletka nadrzepkowa i torebka stawu kolanowego"],
      "udowy", "nerw udowy", "L2–L4", "torebka_kolana",
      "Leży pod mięśniem obszernym pośrednim i bywa z nim zrośnięty. Dzięki niemu torebka stawowa nie dostaje się między rzepkę a kość udową.", "udowa_przod", "torebka_kol",
      rys="Kształt tego mięśnia jest w modelu uproszczony.")
    # ---------------- UDO: grupa przysrodkowa
    m("grzebieniowy", "Mięsień grzebieniowy", "m. pectineus", "udo_przysr", ["grzebień kości łonowej"], ["kresa grzebieniowa kości udowej"],
      "udowy", "nerw udowy (czasem także zasłonowy)", "L2–L3", "biodro_przywodzi biodro_zgina", "Tworzy część dna trójkąta udowego.", "lonowa_gora", "kresa_grzeb")
    m("przywodziciel_dlugi", "Mięsień przywodziciel długi", "m. adductor longus", "udo_przysr", ["kość łonowa poniżej guzka łonowego"], ["środkowa część wargi przyśrodkowej kresy chropawej"],
      "zaslonowy", "nerw zasłonowy", "L2–L4", "biodro_przywodzi biodro_zgina", "Jego napięte ścięgno łatwo wyczuć w pachwinie. Często ulega przeciążeniu u piłkarzy.", "lonowa_dol", "kresa")
    m("przywodziciel_krotki", "Mięsień przywodziciel krótki", "m. adductor brevis", "udo_przysr", ["gałąź dolna kości łonowej"], ["górna część wargi przyśrodkowej kresy chropawej"],
      "zaslonowy", "nerw zasłonowy", "L2–L4", "biodro_przywodzi biodro_zgina", "Leży między gałęzią przednią i tylną nerwu zasłonowego.", "lonowa_dol", "kresa")
    m("przywodziciel_wielki", "Mięsień przywodziciel wielki", "m. adductor magnus", "udo_przysr", ["część przywodzicielowa: gałąź dolna kości łonowej i gałąź kości kulszowej", "część kulszowa: guz kulszowy"], ["kresa chropawa kości udowej", "guzek przywodzicieli nad kłykciem przyśrodkowym"],
      "zaslonowy piszczelowy", "nerw zasłonowy; część od guza kulszowego: część piszczelowa nerwu kulszowego", "L2–L4 (część kulszowa L4–S1)", "biodro_przywodzi biodro_prostuje",
      "Największy z przywodzicieli. Między jego przyczepami biegnie rozwór przywodzicieli, przez który tętnica udowa przechodzi do dołu podkolanowego.", "lonowa_dol guz_kulsz", "kresa guzek_przyw")
    m("smukly", "Mięsień smukły", "m. gracilis", "udo_przysr", ["gałąź dolna kości łonowej przy spojeniu"], ["górna część przyśrodkowej powierzchni kości piszczelowej (gęsia stopka)"],
      "zaslonowy", "nerw zasłonowy", "L2–L3", "biodro_przywodzi kolano_zgina kolano_rot_wew", "Jedyny przywodziciel, który przechodzi także przez staw kolanowy.", "lonowa_dol", "gesia")
    # ---------------- UDO: grupa tylna
    m("dwuglowy_uda", "Mięsień dwugłowy uda", "m. biceps femoris", "udo_tyl", ["głowa długa: guz kulszowy", "głowa krótka: warga boczna kresy chropawej"], ["głowa strzałki"],
      "piszczelowy strzalkowy_wspolny", "głowa długa: część piszczelowa nerwu kulszowego; głowa krótka: część strzałkowa", "L5–S2", "kolano_zgina kolano_rot_zew biodro_prostuje",
      "Jego ścięgno ogranicza dół podkolanowy od strony bocznej. Biodro prostuje tylko głowa długa.", "guz_kulsz kresa", "glowa_strz")
    m("polsciegnisty", "Mięsień półścięgnisty", "m. semitendinosus", "udo_tyl", ["guz kulszowy, wspólnie z głową długą dwugłowego"], ["górna część przyśrodkowej powierzchni kości piszczelowej (gęsia stopka)"],
      "piszczelowy", "część piszczelowa nerwu kulszowego", "L5–S2", "kolano_zgina kolano_rot_wew biodro_prostuje", "Dolna połowa to długie ścięgno. Używa się go do rekonstrukcji więzadła krzyżowego przedniego.", "guz_kulsz", "gesia")
    m("polbloniasty", "Mięsień półbłoniasty", "m. semimembranosus", "udo_tyl", ["guz kulszowy"], ["tylna powierzchnia kłykcia przyśrodkowego kości piszczelowej"],
      "piszczelowy", "część piszczelowa nerwu kulszowego", "L5–S2", "kolano_zgina kolano_rot_wew biodro_prostuje", "Leży pod półścięgnistym. Część włókien wzmacnia tylną ścianę torebki stawu kolanowego.", "guz_kulsz", "klykiec_piszcz")
    # ---------------- GOLEN: grupa przednia
    m("piszczelowy_przedni", "Mięsień piszczelowy przedni", "m. tibialis anterior", "golen_przod", ["górna połowa bocznej powierzchni kości piszczelowej", "błona międzykostna goleni"], ["kość klinowata przyśrodkowa i podstawa I kości śródstopia"],
      "strzalkowy_gleboki", "nerw strzałkowy głęboki", "L4–L5", "stopa_grzb stopa_odwraca luk_stopy", "Hamuje opadanie stopy po postawieniu pięty. Gdy jest porażony, stopa opada i chory wysoko unosi kolano.", "piszcz_bok blona_gol", "klin1 srodst1")
    m("prostownik_dlugi_palcow", "Mięsień prostownik długi palców", "m. extensor digitorum longus", "golen_przod", ["kłykieć boczny kości piszczelowej", "głowa i przednia powierzchnia strzałki", "błona międzykostna goleni"], ["paliczki środkowe i dalsze palców II–V (rozcięgno grzbietowe)"],
      "strzalkowy_gleboki", "nerw strzałkowy głęboki", "L5–S1", "palce_st_prostuje stopa_grzb stopa_nawraca", "Jego cztery ścięgna widać na grzbiecie stopy, gdy unosi się palce.", "piszcz_bok strz_przod blona_gol", "pal_dal_st pal_srod_st")
    m("prostownik_dlugi_palucha", "Mięsień prostownik długi palucha", "m. extensor hallucis longus", "golen_przod", ["środkowa część przedniej powierzchni strzałki", "błona międzykostna goleni"], ["podstawa paliczka dalszego palucha"],
      "strzalkowy_gleboki", "nerw strzałkowy głęboki", "L5", "paluch_prostuje stopa_grzb", "Siłę prostowania palucha bada się, żeby ocenić korzeń L5.", "strz_przod blona_gol", "pal1_dal_st")
    m("strzalkowy_trzeci", "Mięsień strzałkowy trzeci", "m. fibularis tertius", "golen_przod", ["dolna część przedniej powierzchni strzałki"], ["podstawa V kości śródstopia"],
      "strzalkowy_gleboki", "nerw strzałkowy głęboki", "L5–S1", "stopa_grzb stopa_nawraca", "Jest częścią prostownika długiego palców. U niektórych osób go nie ma.", "strz_przod", "srodst5")
    # ---------------- GOLEN: grupa boczna
    m("strzalkowy_dlugi", "Mięsień strzałkowy długi", "m. fibularis longus", "golen_bok", ["głowa i górna część bocznej powierzchni strzałki"], ["podeszwowa strona podstawy I kości śródstopia i kości klinowatej przyśrodkowej"],
      "strzalkowy_powierzchowny", "nerw strzałkowy powierzchowny", "L5–S1", "stopa_nawraca stopa_podesz luk_stopy", "Ścięgno przechodzi za kostką boczną i w poprzek podeszwy. Podtrzymuje łuk poprzeczny stopy.", "strz_bok glowa_strz", "klin1 srodst1")
    m("strzalkowy_krotki", "Mięsień strzałkowy krótki", "m. fibularis brevis", "golen_bok", ["dolna część bocznej powierzchni strzałki"], ["guzowatość V kości śródstopia"],
      "strzalkowy_powierzchowny", "nerw strzałkowy powierzchowny", "L5–S1", "stopa_nawraca stopa_podesz", "Przy skręceniu stawu skokowego może oderwać guzowatość V kości śródstopia.", "strz_bok", "srodst5")
    # ---------------- GOLEN: grupa tylna
    m("brzuchaty_lydki", "Mięsień brzuchaty łydki", "m. gastrocnemius", "golen_tyl", ["głowa przyśrodkowa: nad kłykciem przyśrodkowym kości udowej", "głowa boczna: nad kłykciem bocznym kości udowej"], ["guz piętowy (przez ścięgno Achillesa)"],
      "piszczelowy", "nerw piszczelowy", "S1–S2", "stopa_podesz kolano_zgina", "Razem z płaszczkowatym tworzy mięsień trójgłowy łydki. Działa najsilniej przy wyprostowanym kolanie. Odruch skokowy sprawdza segment S1.", "udo_klyk_przysr udo_klyk_bok", "guz_piet")
    m("plaszczkowaty", "Mięsień płaszczkowaty", "m. soleus", "golen_tyl", ["głowa i tylna powierzchnia strzałki", "kresa mięśnia płaszczkowatego na kości piszczelowej"], ["guz piętowy (przez ścięgno Achillesa)"],
      "piszczelowy", "nerw piszczelowy", "S1–S2", "stopa_podesz", "Nie przechodzi przez kolano, więc bada się go i rozciąga przy zgiętym kolanie. Stale pracuje podczas stania.", "strz_tyl glowa_strz piszcz_tyl", "guz_piet")
    m("podeszwowy", "Mięsień podeszwowy", "m. plantaris", "golen_tyl", ["nad kłykciem bocznym kości udowej"], ["guz piętowy, po przyśrodkowej stronie ścięgna Achillesa"],
      "piszczelowy", "nerw piszczelowy", "S1–S2", "stopa_podesz kolano_zgina", "Ma krótki brzusiec i bardzo długie, cienkie ścięgno. U części osób go nie ma.", "udo_klyk_bok", "guz_piet")
    m("podkolanowy", "Mięsień podkolanowy", "m. popliteus", "golen_tyl", ["boczna powierzchnia kłykcia bocznego kości udowej"], ["tylna powierzchnia kości piszczelowej nad kresą mięśnia płaszczkowatego"],
      "piszczelowy", "nerw piszczelowy", "L4–S1", "kolano_odblok kolano_rot_wew kolano_zgina", "Zaczyna zginanie kolana: „odblokowuje” je, obracając udo na zewnątrz względem piszczeli.", "udo_klyk_bok", "piszcz_tyl")
    m("piszczelowy_tylny", "Mięsień piszczelowy tylny", "m. tibialis posterior", "golen_tyl", ["błona międzykostna goleni", "tylne powierzchnie kości piszczelowej i strzałki"], ["guzowatość kości łódkowatej, kości klinowate i podstawy II–IV kości śródstopia"],
      "piszczelowy", "nerw piszczelowy", "L4–L5", "stopa_odwraca stopa_podesz luk_stopy", "Najważniejszy mięsień podtrzymujący łuk podłużny. Jego niewydolność prowadzi do płaskostopia u dorosłych.", "blona_gol piszcz_tyl strz_tyl", "lodk klin1 srodst_trzony")
    m("zginacz_dlugi_palcow", "Mięsień zginacz długi palców", "m. flexor digitorum longus", "golen_tyl", ["tylna powierzchnia kości piszczelowej"], ["podstawy paliczków dalszych palców II–V"],
      "piszczelowy", "nerw piszczelowy", "S2–S3", "palce_st_dal stopa_podesz stopa_odwraca", "Przechodzi za kostką przyśrodkową, między ścięgnem piszczelowego tylnego a naczyniami.", "piszcz_tyl", "pal_dal_st")
    m("zginacz_dlugi_palucha", "Mięsień zginacz długi palucha", "m. flexor hallucis longus", "golen_tyl", ["dolna część tylnej powierzchni strzałki", "błona międzykostna goleni"], ["podstawa paliczka dalszego palucha"],
      "piszczelowy", "nerw piszczelowy", "S2–S3", "paluch_zgina stopa_podesz luk_stopy", "Zapewnia odbicie z palucha w chodzie. Często przeciążają go tancerze.", "strz_tyl blona_gol", "pal1_dal_st")
    # ---------------- STOPA
    m("prostownik_krotki_palcow", "Mięsień prostownik krótki palców", "m. extensor digitorum brevis", "stopa_grzbiet", ["górna powierzchnia kości piętowej"], ["ścięgna prostownika długiego palców II–IV"],
      "strzalkowy_gleboki", "nerw strzałkowy głęboki", "L5–S1", "palce_st_prostuje", "Tworzy miękkie wybrzuszenie przed kostką boczną, które łatwo pomylić z obrzękiem.", "piet_grzbiet", "pal_srod_st")
    m("prostownik_krotki_palucha", "Mięsień prostownik krótki palucha", "m. extensor hallucis brevis", "stopa_grzbiet", ["górna powierzchnia kości piętowej"], ["podstawa paliczka bliższego palucha"],
      "strzalkowy_gleboki", "nerw strzałkowy głęboki", "L5–S1", "paluch_prostuje", "Prostuje paluch tylko w stawie śródstopno-paliczkowym.", "piet_grzbiet", "pal1_bl_st")
    m("odwodziciel_palucha", "Mięsień odwodziciel palucha", "m. abductor hallucis", "stopa_podeszwa", ["guz piętowy: wyrostek przyśrodkowy", "rozcięgno podeszwowe"], ["przyśrodkowa strona podstawy paliczka bliższego palucha"],
      "podeszwowy_przysrodkowy", "nerw podeszwowy przyśrodkowy", "S1–S2", "paluch_odwodzi paluch_mtp luk_stopy", "Leży wzdłuż przyśrodkowego brzegu stopy. Przykrywa nerwy i naczynia wchodzące na podeszwę.", "guz_piet_pod", "pal1_bl_st")
    m("zginacz_krotki_palucha", "Mięsień zginacz krótki palucha", "m. flexor hallucis brevis", "stopa_podeszwa", ["kość sześcienna i kość klinowata boczna", "ścięgno piszczelowego tylnego"], ["obie strony podstawy paliczka bliższego palucha (przez trzeszczki)"],
      "podeszwowy_przysrodkowy", "nerw podeszwowy przyśrodkowy", "S1–S2", "paluch_mtp luk_stopy", "Obie głowy mają w ścięgnach trzeszczki. Między nimi biegnie ścięgno zginacza długiego palucha.", "szesc klin1", "pal1_bl_st trzeszczki")
    m("przywodziciel_palucha", "Mięsień przywodziciel palucha", "m. adductor hallucis", "stopa_podeszwa", ["głowa skośna: podstawy II–IV kości śródstopia i kość sześcienna", "głowa poprzeczna: stawy śródstopno-paliczkowe III–V"], ["boczna strona podstawy paliczka bliższego palucha i trzeszczka boczna"],
      "podeszwowy_boczny", "nerw podeszwowy boczny (gałąź głęboka)", "S2–S3", "paluch_przywodzi paluch_mtp luk_stopy", "Głowa poprzeczna podtrzymuje łuk poprzeczny przodostopia. Przy paluchu koślawym jest zwykle przykurczony.", "srodst_trzony szesc", "pal1_bl_st trzeszczki")
    m("zginacz_krotki_palcow", "Mięsień zginacz krótki palców", "m. flexor digitorum brevis", "stopa_podeszwa", ["guz piętowy", "rozcięgno podeszwowe"], ["paliczki środkowe palców II–V"],
      "podeszwowy_przysrodkowy", "nerw podeszwowy przyśrodkowy", "S1–S2", "palce_st_srod luk_stopy", "Leży tuż nad rozcięgnem podeszwowym. Jego ścięgna rozdwajają się i przepuszczają ścięgna zginacza długiego.", "guz_piet_pod", "pal_srod_st")
    m("czworoboczny_podeszwy", "Mięsień czworoboczny podeszwy", "m. quadratus plantae", "stopa_podeszwa", ["podeszwowa powierzchnia kości piętowej"], ["boczny brzeg ścięgna zginacza długiego palców"],
      "podeszwowy_boczny", "nerw podeszwowy boczny", "S1–S3", "palce_st_dal", "Koryguje skośne ustawienie ścięgien zginacza długiego, dzięki czemu palce zginają się prosto.", "piet_podeszwa", "sciegna_zgd")
    m("glistowate_stopy", "Mięśnie glistowate stopy", "mm. lumbricales pedis", "stopa_podeszwa", ["ścięgna zginacza długiego palców"], ["przyśrodkowa strona paliczków bliższych i rozcięgna grzbietowe palców II–V"],
      "podeszwowy_przysrodkowy podeszwowy_boczny", "I: nerw podeszwowy przyśrodkowy; II–IV: nerw podeszwowy boczny", "S1–S3", "palce_st_lum", "Zapobiegają szponiastemu ustawieniu palców.", "sciegna_zgd", "pal_bl_st")
    m("odwodziciel_palca_malego_stopy", "Mięsień odwodziciel palca małego stopy", "m. abductor digiti minimi pedis", "stopa_podeszwa", ["guz piętowy: wyrostek boczny i przyśrodkowy", "rozcięgno podeszwowe"], ["boczna strona podstawy paliczka bliższego palca V"],
      "podeszwowy_boczny", "nerw podeszwowy boczny", "S1–S3", "maly_st_odwodzi maly_st_zgina", "Leży wzdłuż bocznego brzegu stopy i podtrzymuje łuk podłużny boczny.", "guz_piet_pod", "pal5_bl_st")
    m("zginacz_krotki_palca_malego_stopy", "Mięsień zginacz krótki palca małego stopy", "m. flexor digiti minimi brevis pedis", "stopa_podeszwa", ["podstawa V kości śródstopia"], ["podstawa paliczka bliższego palca V"],
      "podeszwowy_boczny", "nerw podeszwowy boczny", "S2–S3", "maly_st_zgina", "Głębsze włókna przyczepione do V kości śródstopia opisuje się czasem jako mięsień przeciwstawiacz palca małego.", "srodst5", "pal5_bl_st")
    m("miedzykostne_grzbietowe_stopy", "Mięśnie międzykostne grzbietowe stopy", "mm. interossei dorsales pedis", "stopa_podeszwa", ["zwrócone do siebie powierzchnie sąsiednich kości śródstopia I–V"], ["podstawy paliczków bliższych: palec II po obu stronach, palce III i IV po stronie bocznej"],
      "podeszwowy_boczny", "nerw podeszwowy boczny", "S2–S3", "palce_st_odwodzi palce_st_lum", "Oś stopy przechodzi przez palec II, a nie III jak w ręce.", "srodst_trzony", "pal_bl_st")
    m("miedzykostne_podeszwowe", "Mięśnie międzykostne podeszwowe", "mm. interossei plantares", "stopa_podeszwa", ["przyśrodkowa strona III, IV i V kości śródstopia"], ["przyśrodkowa strona podstaw paliczków bliższych palców III–V"],
      "podeszwowy_boczny", "nerw podeszwowy boczny", "S2–S3", "palce_st_przywodzi palce_st_lum", "Są trzy i przywodzą palce do palca II.", "srodst_trzony", "pal_bl_st pal5_bl_st")
