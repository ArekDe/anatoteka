"""Miesnie tulowia, szyi i glowy. STATUS: szkic, wymaga sprawdzenia przez osobe z wiedza medyczna."""
def dodaj(m):
    GT, MZ = "galezie_tylne", "miedzyzebrowe"
    # ---------------- GRZBIET GLEBOKI
    m("zebaty_tylny_gorny", "Mięsień zębaty tylny górny", "m. serratus posterior superior", "grzbiet_gleboki", ["wyrostki kolczyste C6–Th2", "więzadło karkowe"], ["żebra II–V, na zewnątrz od kątów żeber"],
      MZ, "nerwy międzyżebrowe II–V", "Th2–Th5", "zebra_unosi wdech", "Leży pod równoległobocznymi. Jego rola w oddychaniu jest niewielka.", "kolcz_szp", "zebra_gorne")
    m("zebaty_tylny_dolny", "Mięsień zębaty tylny dolny", "m. serratus posterior inferior", "grzbiet_gleboki", ["wyrostki kolczyste Th11–L2 (przez powięź piersiowo-lędźwiową)"], ["dolne brzegi żeber IX–XII"],
      MZ, "nerwy międzyżebrowe IX–XI i nerw podżebrowy", "Th9–Th12", "zebra_obniza wydech", "Leży pod najszerszym grzbietu. Ustala dolne żebra, gdy kurczy się przepona.", "kolcz_pl", "zebra_dolne")
    m("platowaty_glowy", "Mięsień płatowaty głowy", "m. splenius capitis", "grzbiet_gleboki", ["dolna część więzadła karkowego", "wyrostki kolczyste C7–Th3"], ["wyrostek sutkowaty", "boczna część kresy karkowej górnej"],
      GT, "gałęzie tylne nerwów szyjnych", "C3–C6", "glowa_prostuje glowa_rot_ta glowa_bok", "Obustronnie prostuje głowę, jednostronnie obraca ją w swoją stronę.", "kolcz_szp", "sutk potylica")
    m("platowaty_szyi", "Mięsień płatowaty szyi", "m. splenius cervicis", "grzbiet_gleboki", ["wyrostki kolczyste Th3–Th6"], ["guzki tylne wyrostków poprzecznych C1–C3"],
      GT, "gałęzie tylne nerwów szyjnych", "C5–C8", "szyja_prostuje szyja_rot_ta szyja_bok", "Biegnie jak pas od środka pleców do górnych kręgów szyjnych.", "kolcz_p", "poprzeczne_c")
    m("biodrowo_zebrowy", "Mięsień biodrowo-żebrowy", "m. iliocostalis", "grzbiet_gleboki", ["grzebień biodrowy i kość krzyżowa", "kąty żeber (części piersiowa i szyjna)"], ["kąty żeber", "wyrostki poprzeczne C4–C6"],
      GT, "gałęzie tylne nerwów rdzeniowych", "C8–L1", "kreg_prostuje kreg_bok", "Boczne pasmo prostownika grzbietu. Ma część lędźwiową, piersiową i szyjną.", "biodro krzyz zebra", "zebra poprzeczne_c")
    m("najdluzszy", "Mięsień najdłuższy", "m. longissimus", "grzbiet_gleboki", ["kość krzyżowa i grzebień biodrowy", "wyrostki kolczyste kręgów lędźwiowych", "wyrostki poprzeczne kręgów piersiowych i dolnych szyjnych"], ["wyrostki poprzeczne i żebra", "wyrostek sutkowaty (część głowowa)"],
      GT, "gałęzie tylne nerwów rdzeniowych", "C1–L5", "kreg_prostuje kreg_bok glowa_prostuje", "Środkowe i najmocniejsze pasmo prostownika grzbietu.", "biodro krzyz kolcz_l poprz_p", "poprz_p zebra sutk")
    m("kolcowy", "Mięsień kolcowy", "m. spinalis", "grzbiet_gleboki", ["wyrostki kolczyste Th10–L2", "wyrostki kolczyste C7–Th1 (część szyjna)"], ["wyrostki kolczyste Th2–Th8", "wyrostki kolczyste C2–C4 (część szyjna)"],
      GT, "gałęzie tylne nerwów rdzeniowych", "C2–Th10", "kreg_prostuje", "Przyśrodkowe i najcieńsze pasmo prostownika grzbietu. Łączy same wyrostki kolczyste.", "kolcz_pl kolcz_szp", "kolcz_p kolcz_szp kolcz_c2")
    m("polkolcowy", "Mięsień półkolcowy", "m. semispinalis", "grzbiet_gleboki", ["wyrostki poprzeczne C4–Th10"], ["wyrostki kolczyste C2–Th4", "kość potyliczna między kresami karkowymi (część głowowa)"],
      GT, "gałęzie tylne nerwów rdzeniowych", "C1–Th6", "glowa_prostuje szyja_prostuje kreg_rot_przeciw", "Część głowowa to jeden z najsilniejszych prostowników głowy. Przebija ją nerw potyliczny większy.", "poprz_p poprzeczne_c", "kolcz_szp potylica")
    m("wielodzielny", "Mięsień wielodzielny", "mm. multifidi", "grzbiet_gleboki", ["kość krzyżowa", "wyrostki suteczkowate L1–L5", "wyrostki poprzeczne Th1–Th12", "wyrostki stawowe C4–C7"], ["wyrostki kolczyste położone 2–4 kręgi wyżej"],
      GT, "gałęzie tylne nerwów rdzeniowych", "C3–S3", "kreg_stabilizuje kreg_prostuje kreg_rot_przeciw", "Główny stabilizator odcinka lędźwiowego. U osób z bólem krzyża bywa osłabiony i zanikły, więc często ćwiczy się go w terapii.", "krzyz poprz_l poprz_p poprzeczne_c", "kolcz_all")
    m("skrecajace", "Mięśnie skręcające", "mm. rotatores", "grzbiet_gleboki", ["wyrostki poprzeczne"], ["podstawy wyrostków kolczystych jeden lub dwa kręgi wyżej"],
      GT, "gałęzie tylne nerwów rdzeniowych", "C1–L5", "kreg_rot_przeciw kreg_stabilizuje", "Najgłębsza warstwa. Mają bardzo dużo wrzecion mięśniowych, więc służą głównie czuciu ustawienia kręgosłupa.", "poprz_p poprz_l poprzeczne_c", "kolcz_all")
    m("miedzykolcowe", "Mięśnie międzykolcowe", "mm. interspinales", "grzbiet_gleboki", ["górne brzegi wyrostków kolczystych"], ["dolne brzegi wyrostków kolczystych kręgów leżących wyżej"],
      GT, "gałęzie tylne nerwów rdzeniowych", "C1–L5", "kreg_prostuje kreg_stabilizuje", "Są wyraźne w odcinku szyjnym i lędźwiowym, a w piersiowym prawie ich nie ma.", "kolcz_all", "kolcz_all")
    m("miedzypoprzeczne", "Mięśnie międzypoprzeczne", "mm. intertransversarii", "grzbiet_gleboki", ["wyrostki poprzeczne kręgów szyjnych i lędźwiowych"], ["wyrostki poprzeczne sąsiednich kręgów"],
      f"{GT} splot_szyjny splot_ledzwiowy", "gałęzie tylne i przednie nerwów szyjnych i lędźwiowych", "C2–C8, L1–L4", "szyja_bok kreg_bok kreg_stabilizuje", "Łączą sąsiednie kręgi w odcinku szyjnym i lędźwiowym. W piersiowym prawie ich nie ma.", "poprzeczne_c poprz_l", "poprzeczne_c poprz_l")
    m("dzwigacze_zeber", "Mięśnie dźwigacze żeber", "mm. levatores costarum", "grzbiet_gleboki", ["wyrostki poprzeczne C7–Th11"], ["żebro leżące niżej, między guzkiem a kątem"],
      GT, "gałęzie tylne nerwów rdzeniowych", "C8–Th11", "zebra_unosi wdech", "Krótkie włókna sięgają do następnego żebra, a długie omijają jedno.", "poprz_p", "zebra")
    # ---------------- PODPOTYLICZNE
    m("prosty_tylny_wiekszy_glowy", "Mięsień prosty tylny większy głowy", "m. rectus capitis posterior major", "podpotyliczne", ["wyrostek kolczysty C2"], ["boczna część kresy karkowej dolnej"],
      "podpotyliczny", "nerw podpotyliczny", "C1", "glowa_prostuje glowa_rot_ta", "Tworzy przyśrodkowy bok trójkąta podpotylicznego, w którym biegnie tętnica kręgowa.", "kolcz_c2", "karkowa_dol")
    m("prosty_tylny_mniejszy_glowy", "Mięsień prosty tylny mniejszy głowy", "m. rectus capitis posterior minor", "podpotyliczne", ["guzek tylny kręgu szczytowego"], ["przyśrodkowa część kresy karkowej dolnej"],
      "podpotyliczny", "nerw podpotyliczny", "C1", "glowa_prostuje", "Łączy się z oponą twardą, dlatego bywa wiązany z bólami głowy.", "poprz_c1", "karkowa_dol")
    m("skosny_gorny_glowy", "Mięsień skośny górny głowy", "m. obliquus capitis superior", "podpotyliczne", ["wyrostek poprzeczny kręgu szczytowego"], ["kość potyliczna między kresami karkowymi"],
      "podpotyliczny", "nerw podpotyliczny", "C1", "glowa_prostuje glowa_bok", "Tworzy górny i boczny bok trójkąta podpotylicznego.", "poprz_c1", "karkowa_dol")
    m("skosny_dolny_glowy", "Mięsień skośny dolny głowy", "m. obliquus capitis inferior", "podpotyliczne", ["wyrostek kolczysty C2"], ["wyrostek poprzeczny kręgu szczytowego"],
      "podpotyliczny", "nerw podpotyliczny", "C1", "glowa_rot_ta", "Jedyny z tej grupy, który nie przyczepia się do czaszki. Obraca kręg szczytowy razem z głową.", "kolcz_c2", "poprz_c1")
    # ---------------- KLATKA: ODDYCHANIE
    m("przepona", "Przepona", "diaphragma", "klatka_oddech", ["część mostkowa: wyrostek mieczykowaty", "część żebrowa: żebra VII–XII i ich chrząstki", "część lędźwiowa: kręgi L1–L3 (odnogi) i więzadła łukowate"], ["środek ścięgnisty"],
      "przeponowy", "nerw przeponowy", "C3–C5", "wdech tlocznia", "Główny mięsień wdechowy. Podczas wdechu obniża się i spłaszcza. Przechodzą przez nią przełyk, aorta i żyła główna dolna.", "mostek_dol zebra_dolne chrz_zebr trzony_l", "srodek_sc")
    m("miedzyzebrowe_zewnetrzne", "Mięśnie międzyżebrowe zewnętrzne", "mm. intercostales externi", "klatka_oddech", ["dolny brzeg żebra leżącego wyżej"], ["górny brzeg żebra leżącego niżej"],
      MZ, "nerwy międzyżebrowe", "Th1–Th11", "zebra_unosi wdech", "Włókna biegną w dół i do przodu, jak ręce wsunięte do kieszeni.", "zebra", "zebra")
    m("miedzyzebrowe_wewnetrzne", "Mięśnie międzyżebrowe wewnętrzne", "mm. intercostales interni", "klatka_oddech", ["górny brzeg żebra leżącego niżej"], ["dolny brzeg żebra leżącego wyżej"],
      MZ, "nerwy międzyżebrowe", "Th1–Th11", "zebra_obniza wydech", "Biegną prostopadle do zewnętrznych i pracują przy nasilonym wydechu. Rysunek obejmuje też mięśnie międzyżebrowe najgłębsze.", "zebra", "zebra")
    m("poprzeczny_klatki", "Mięsień poprzeczny klatki piersiowej", "m. transversus thoracis", "klatka_oddech", ["tylna powierzchnia dolnej części mostka i wyrostek mieczykowaty"], ["wewnętrzna powierzchnia chrząstek żeber II–VI"],
      MZ, "nerwy międzyżebrowe", "Th2–Th6", "zebra_obniza wydech", "Leży po wewnętrznej stronie klatki piersiowej, za mostkiem.", "mostek_dol", "chrz_zebr")
    m("podzebrowe", "Mięśnie podżebrowe", "mm. subcostales", "klatka_oddech", ["wewnętrzna powierzchnia żeber w pobliżu kąta żebra"], ["drugie lub trzecie żebro poniżej (wewnętrzna powierzchnia)"],
      MZ, "nerwy międzyżebrowe", "Th1–Th11", "zebra_obniza wydech", "Biegną w tym samym kierunku co międzyżebrowe wewnętrzne, ale omijają jedno lub dwa żebra. Najlepiej rozwinięte są w dolnej części klatki piersiowej.", "zebra", "zebra",
      rys="Kształt tych mięśni jest w modelu uproszczony.")
    # ---------------- BRZUCH
    m("prosty_brzucha", "Mięsień prosty brzucha", "m. rectus abdominis", "brzuch", ["grzebień kości łonowej i spojenie łonowe"], ["chrząstki żeber V–VII", "wyrostek mieczykowaty"],
      f"{MZ}", "nerwy międzyżebrowe i podżebrowy", "Th5–Th12", "kreg_zgina miednica_tyl tlocznia", "Smugi ścięgniste dzielą go na widoczne „kostki”. Rozejście obu mięśni wzdłuż kresy białej często występuje po ciąży.", "lonowa_gora spojenie", "chrz_zebr mostek_dol")
    m("piramidowy", "Mięsień piramidowy", "m. pyramidalis", "brzuch", ["kość łonowa przed przyczepem prostego brzucha"], ["kresa biała"],
      MZ, "nerw podżebrowy", "Th12", "kresa_napina", "Mały mięsień, którego u części osób nie ma.", "lonowa_gora", "kresa_biala")
    m("skosny_zewnetrzny_brzucha", "Mięsień skośny zewnętrzny brzucha", "m. obliquus externus abdominis", "brzuch", ["zewnętrzne powierzchnie żeber V–XII"], ["grzebień biodrowy i więzadło pachwinowe", "kresa biała i guzek łonowy (przez rozcięgno)"],
      MZ, "nerwy międzyżebrowe i podżebrowy", "Th5–Th12", "kreg_rot_przeciw kreg_bok kreg_zgina tlocznia", "Obraca tułów w stronę przeciwną, razem ze skośnym wewnętrznym drugiej strony.", "zebra", "biodro kresa_biala")
    m("skosny_wewnetrzny_brzucha", "Mięsień skośny wewnętrzny brzucha", "m. obliquus internus abdominis", "brzuch", ["powięź piersiowo-lędźwiowa", "grzebień biodrowy", "więzadło pachwinowe"], ["dolne brzegi żeber X–XII i ich chrząstek", "kresa biała (przez rozcięgno)"],
      f"{MZ} biodrowo_podbrzuszny biodrowo_pachwinowy", "nerwy międzyżebrowe, podżebrowy, biodrowo-podbrzuszny i biodrowo-pachwinowy", "Th8–L1", "kreg_rot_ta kreg_bok kreg_zgina tlocznia", "Włókna biegną prostopadle do skośnego zewnętrznego. Najniższe tworzą u mężczyzn mięsień dźwigacz jądra.", "biodro powiez_pl", "zebra_dolne kresa_biala")
    m("poprzeczny_brzucha", "Mięsień poprzeczny brzucha", "m. transversus abdominis", "brzuch", ["wewnętrzne powierzchnie chrząstek żeber VII–XII", "powięź piersiowo-lędźwiowa", "grzebień biodrowy i więzadło pachwinowe"], ["kresa biała i grzebień kości łonowej (przez rozcięgno)"],
      f"{MZ} biodrowo_podbrzuszny biodrowo_pachwinowy", "nerwy międzyżebrowe, podżebrowy, biodrowo-podbrzuszny i biodrowo-pachwinowy", "Th7–L1", "tlocznia kreg_stabilizuje", "Działa jak gorset. Zwykle napina się tuż przed ruchem kończyn i stabilizuje odcinek lędźwiowy.", "chrz_zebr biodro powiez_pl", "kresa_biala lonowa_gora")
    m("czworoboczny_ledzwi", "Mięsień czworoboczny lędźwi", "m. quadratus lumborum", "brzuch", ["grzebień biodrowy", "więzadło biodrowo-lędźwiowe"], ["żebro XII", "wyrostki poprzeczne L1–L4"],
      f"splot_ledzwiowy {MZ}", "nerw podżebrowy i gałęzie splotu lędźwiowego", "Th12–L4", "kreg_bok miednica_unosi wydech", "Zgina lędźwie w bok i unosi miednicę po swojej stronie. Ustala żebro XII podczas wdechu.", "biodro", "zebro12 poprz_l")
    m("dzwigacz_jadra", "Mięsień dźwigacz jądra", "m. cremaster", "brzuch", ["dolny brzeg mięśnia skośnego wewnętrznego brzucha i więzadło pachwinowe"], ["guzek łonowy", "osłonki powrózka nasiennego i jądra"],
      "plciowo_udowy", "gałąź płciowa nerwu płciowo-udowego", "L1–L2", "jadro_unosi",
      "Unosi jądro, gdy jest zimno, i tak reguluje jego temperaturę. Odruch nosidłowy sprawdza segmenty L1–L2: po podrażnieniu skóry na przyśrodkowej stronie uda jądro się unosi. U kobiet są to tylko pojedyncze włókna na więzadle obłym macicy.",
      "biodro", "lonowa_gora jadro", rys="Kształt tego mięśnia jest w modelu uproszczony.")
    # ---------------- DNO MIEDNICY
    m("dzwigacz_odbytu", "Mięsień dźwigacz odbytu", "m. levator ani", "dno_miednicy", ["tylna powierzchnia kości łonowej", "łuk ścięgnisty powięzi zasłonowej", "kolec kulszowy"], ["kość guziczna i więzadło odbytowo-guziczne", "ściany odbytnicy i pochwy lub okolica gruczołu krokowego"],
      "sromowy splot_krzyzowy", "nerw mięśnia dźwigacza odbytu i nerw sromowy", "S2–S4", "dno_podpiera dno_zamyka", "Podpiera narządy miednicy i pomaga utrzymać mocz i stolec. Jego trening to podstawa leczenia nietrzymania moczu.", "lonowa_dol kolec_kulsz", "guzicz")
    m("guziczny", "Mięsień guziczny", "m. ischiococcygeus", "dno_miednicy", ["kolec kulszowy"], ["boczny brzeg kości guzicznej i dolnej części krzyżowej"],
      "splot_krzyzowy", "gałęzie splotu krzyżowego", "S4–S5", "dno_podpiera", "Zamyka tylną część dna miednicy. Leży na więzadle krzyżowo-kolcowym.", "kolec_kulsz", "guzicz krzyz")
    m("zwieracz_odbytu", "Mięsień zwieracz zewnętrzny odbytu", "m. sphincter ani externus", "dno_miednicy", ["środek ścięgnisty krocza"], ["więzadło odbytowo-guziczne i skóra wokół odbytu"],
      "sromowy", "nerw sromowy (nerwy odbytnicze dolne)", "S2–S4", "dno_zamyka", "Zależy od woli, w przeciwieństwie do zwieracza wewnętrznego.", "krocze", "krocze_skora",
      rys="Kształt tego mięśnia jest w modelu uproszczony.")
    m("zwieracz_cewki", "Mięsień zwieracz zewnętrzny cewki moczowej", "m. sphincter urethrae externus", "dno_miednicy", ["miejsce połączenia gałęzi kości łonowej i kulszowej (część włókien)"], ["pierścień włókien wokół cewki moczowej"],
      "sromowy", "nerw sromowy (nerwy krocza)", "S2–S4", "cewka_zamyka",
      "Zależy od woli, w przeciwieństwie do zwieracza wewnętrznego. Ćwiczy się go razem z całym dnem miednicy, na przykład przy nietrzymaniu moczu. U kobiet pomagają mu dwa dodatkowe mięśnie: ściskacz cewki oraz zwieracz cewki i pochwy. W modelu żeńskim są pokazane razem z nim.", "lonowa_dol", "cewka",
      rys="Kształt tego mięśnia jest w modelu uproszczony.")
    m("krocza", "Mięśnie krocza", "mm. perinei", "dno_miednicy", ["kulszowo-jamisty: gałąź kości kulszowej", "opuszkowo-gąbczasty: środek ścięgnisty krocza", "poprzeczne krocza: gałąź i guz kości kulszowej"], ["kulszowo-jamisty i opuszkowo-gąbczasty: ciała jamiste i gąbczaste", "poprzeczne krocza: środek ścięgnisty krocza"],
      "sromowy", "nerw sromowy (nerwy krocza)", "S2–S4", "dno_podpiera", "Leżą poniżej dźwigacza odbytu. Środek ścięgnisty krocza łączy je z dnem miednicy i bywa uszkodzony przy porodzie. U kobiet mięsień opuszkowo-gąbczasty obejmuje z obu stron przedsionek pochwy, a u mężczyzn opuszkę prącia.", "guz_kulsz krocze", "krocze", rys="Kształt tych mięśni jest w modelu uproszczony.")
    # ---------------- SZYJA: przednie i boczne
    m("szeroki_szyi", "Mięsień szeroki szyi", "platysma", "szyja_przod", ["powięź i skóra nad obojczykiem i mięśniem piersiowym większym"], ["brzeg dolny żuchwy", "skóra dolnej części twarzy i kącik ust"],
      "cz7", "nerw twarzowy (gałąź szyjna)", "VII", "szyja_skora kacik_obniza", "Leży tuż pod skórą. Należy do mięśni mimicznych, dlatego unerwia go nerw twarzowy.", "powiez_szyi", "zuch_brzeg skora")
    m("mostkowo_obojczykowo_sutkowy", "Mięsień mostkowo-obojczykowo-sutkowy", "m. sternocleidomastoideus", "szyja_przod", ["głowa mostkowa: rękojeść mostka", "głowa obojczykowa: przyśrodkowa część obojczyka"], ["wyrostek sutkowaty", "boczna część kresy karkowej górnej"],
      "dodatkowy", "nerw dodatkowy (XI) oraz gałęzie splotu szyjnego", "XI, C2–C3", "glowa_rot_przeciw szyja_bok szyja_zgina wdech", "Obraca głowę w przeciwną stronę i przechyla w swoją. Jego przykurcz powoduje kręcz szyi.", "mostek obojczyk_przysr", "sutk potylica")
    m("pochyly_przedni", "Mięsień pochyły przedni", "m. scalenus anterior", "szyja_przod", ["guzki przednie wyrostków poprzecznych C3–C6"], ["guzek mięśnia pochyłego przedniego na żebrze I"],
      "splot_szyjny", "gałęzie przednie nerwów szyjnych", "C4–C6", "szyja_bok zebra_unosi wdech", "Na jego przedniej powierzchni leży nerw przeponowy. Między nim a pochyłym środkowym przechodzą splot ramienny i tętnica podobojczykowa.", "poprzeczne_c", "zebro1")
    m("pochyly_srodkowy", "Mięsień pochyły środkowy", "m. scalenus medius", "szyja_przod", ["wyrostki poprzeczne C2–C7"], ["żebro I, za bruzdą tętnicy podobojczykowej"],
      "splot_szyjny", "gałęzie przednie nerwów szyjnych", "C3–C8", "szyja_bok zebra_unosi wdech", "Największy z pochyłych. Tworzy tylną ścianę szczeliny, w której splot ramienny może być uciskany.", "poprzeczne_c", "zebro1")
    m("pochyly_tylny", "Mięsień pochyły tylny", "m. scalenus posterior", "szyja_przod", ["guzki tylne wyrostków poprzecznych C5–C7"], ["żebro II"],
      "splot_szyjny", "gałęzie przednie nerwów szyjnych", "C6–C8", "szyja_bok zebra_unosi wdech", "Najmniejszy z pochyłych i jedyny, który sięga do żebra II.", "poprzeczne_c", "zebro2")
    # ---------------- SZYJA: glebokie
    m("dlugi_szyi", "Mięsień długi szyi", "m. longus colli", "szyja_gleboka", ["przednie powierzchnie trzonów C5–Th3", "guzki przednie wyrostków poprzecznych C3–C5"], ["trzony C2–C4", "guzki przednie wyrostków poprzecznych C5–C6", "guzek przedni kręgu szczytowego"],
      "splot_szyjny", "gałęzie przednie nerwów szyjnych", "C2–C6", "szyja_zgina szyja_stabilizuje", "Główny głęboki zginacz szyi. Po urazach szyi bywa osłabiony, a ćwiczy się go delikatnym przytakiwaniem.", "trzony_c trzony_p poprzeczne_c", "trzony_c poprzeczne_c")
    m("dlugi_glowy", "Mięsień długi głowy", "m. longus capitis", "szyja_gleboka", ["guzki przednie wyrostków poprzecznych C3–C6"], ["część podstawna kości potylicznej"],
      "splot_szyjny", "gałęzie przednie nerwów szyjnych", "C1–C3", "glowa_zgina szyja_zgina", "Przyciąga brodę do szyi.", "poprzeczne_c", "potyl_podst")
    m("prosty_przedni_glowy", "Mięsień prosty przedni głowy", "m. rectus capitis anterior", "szyja_gleboka", ["część boczna kręgu szczytowego"], ["część podstawna kości potylicznej"],
      "splot_szyjny", "gałęzie przednie nerwów szyjnych", "C1–C2", "glowa_zgina glowa_stabilizuje", "Krótki mięsień pod długim głowy.", "poprz_c1", "potyl_podst")
    m("prosty_boczny_glowy", "Mięsień prosty boczny głowy", "m. rectus capitis lateralis", "szyja_gleboka", ["wyrostek poprzeczny kręgu szczytowego"], ["wyrostek szyjny kości potylicznej"],
      "splot_szyjny", "gałęzie przednie nerwów szyjnych", "C1–C2", "glowa_bok glowa_stabilizuje", "Przechyla głowę w swoją stronę.", "poprz_c1", "potyl_podst")
    # ---------------- PRZY KOSCI GNYKOWEJ
    m("dwubrzuscowy", "Mięsień dwubrzuścowy", "m. digastricus", "gnykowe", ["brzusiec tylny: wcięcie sutkowe kości skroniowej", "brzusiec przedni: dół dwubrzuścowy żuchwy"], ["kość gnykowa (przez ścięgno pośrednie)"],
      "cz7 cz5", "brzusiec tylny: nerw twarzowy; brzusiec przedni: nerw żuchwowy (V3)", "VII, V3", "zuchwa_opuszcza gnyk_unosi", "Otwiera usta przy ustalonej kości gnykowej.", "sutk zuch_przod", "gnyk")
    m("rylcowo_gnykowy", "Mięsień rylcowo-gnykowy", "m. stylohyoideus", "gnykowe", ["wyrostek rylcowaty kości skroniowej"], ["róg większy i trzon kości gnykowej"],
      "cz7", "nerw twarzowy", "VII", "gnyk_unosi", "Unosi i cofa kość gnykową podczas połykania.", "rylc", "gnyk")
    m("zuchwowo_gnykowy", "Mięsień żuchwowo-gnykowy", "m. mylohyoideus", "gnykowe", ["kresa żuchwowo-gnykowa żuchwy"], ["trzon kości gnykowej", "szew żuchwowo-gnykowy"],
      "cz5", "nerw żuchwowo-gnykowy (od V3)", "V3", "gnyk_unosi zuchwa_opuszcza", "Lewy i prawy tworzą razem dno jamy ustnej.", "zuch_wewn", "gnyk")
    m("brodkowo_gnykowy", "Mięsień bródkowo-gnykowy", "m. geniohyoideus", "gnykowe", ["kolec bródkowy żuchwy"], ["trzon kości gnykowej"],
      "splot_szyjny", "włókna C1 biegnące z nerwem podjęzykowym", "C1", "gnyk_unosi zuchwa_opuszcza", "Leży nad mięśniem żuchwowo-gnykowym. Pociąga kość gnykową do przodu.", "zuch_przod", "gnyk")
    m("mostkowo_gnykowy", "Mięsień mostkowo-gnykowy", "m. sternohyoideus", "gnykowe", ["rękojeść mostka i koniec mostkowy obojczyka"], ["trzon kości gnykowej"],
      "splot_szyjny", "pętla szyjna", "C1–C3", "gnyk_obniza", "Obniża kość gnykową po połknięciu.", "mostek obojczyk_przysr", "gnyk")
    m("mostkowo_tarczowy", "Mięsień mostkowo-tarczowy", "m. sternothyroideus", "gnykowe", ["rękojeść mostka i chrząstka żebra I"], ["kresa skośna chrząstki tarczowatej"],
      "splot_szyjny", "pętla szyjna", "C1–C3", "krtan_obniza", "Leży pod mostkowo-gnykowym i przykrywa tarczycę.", "mostek chrz_zebr", "tarcz")
    m("tarczowo_gnykowy", "Mięsień tarczowo-gnykowy", "m. thyrohyoideus", "gnykowe", ["kresa skośna chrząstki tarczowatej"], ["trzon i róg większy kości gnykowej"],
      "splot_szyjny", "włókna C1 biegnące z nerwem podjęzykowym", "C1", "krtan_unosi gnyk_obniza", "Przedłuża ku górze mięsień mostkowo-tarczowy.", "tarcz", "gnyk")
    m("lopatkowo_gnykowy", "Mięsień łopatkowo-gnykowy", "m. omohyoideus", "gnykowe", ["górny brzeg łopatki przy wcięciu łopatki"], ["trzon kości gnykowej"],
      "splot_szyjny", "pętla szyjna", "C1–C3", "gnyk_obniza", "Ma dwa brzuśce połączone ścięgnem. Napina powięź szyi i chroni żyłę szyjną wewnętrzną przed zapadaniem się.", "lopatka_gora", "gnyk")
    # ---------------- GARDLO, KRTAN, JEZYK
    m("zwieracze_gardla", "Mięśnie zwieracze gardła", "mm. constrictores pharyngis", "gardlo_krtan", ["górny: wyrostek skrzydłowaty i żuchwa", "środkowy: kość gnykowa", "dolny: chrząstki tarczowata i pierścieniowata"], ["szew gardła"],
      "cz10", "nerw błędny (splot gardłowy)", "X", "polykanie", "Kurczą się kolejno od góry i przesuwają kęs do przełyku.", "skrzyd gnyk tarcz", "szew_gardla")
    m("dzwigacze_gardla", "Mięśnie dźwigacze gardła", "mm. levatores pharyngis", "gardlo_krtan", ["rylcowo-gardłowy: wyrostek rylcowaty", "podniebienno-gardłowy: podniebienie", "trąbkowo-gardłowy: chrząstka trąbki słuchowej"], ["ściana gardła i chrząstka tarczowata"],
      "cz9 cz10", "rylcowo-gardłowy: nerw językowo-gardłowy; podniebienno-gardłowy i trąbkowo-gardłowy: nerw błędny", "IX, X", "gardlo_unosi polykanie", "Skracają i unoszą gardło podczas połykania.", "rylc podnieb", "sciana_gardla tarcz")
    m("pierscienno_tarczowy", "Mięsień pierścienno-tarczowy", "m. cricothyroideus", "gardlo_krtan", ["przednia część łuku chrząstki pierścieniowatej"], ["dolny brzeg i róg dolny chrząstki tarczowatej"],
      "cz10", "nerw krtaniowy górny (od błędnego)", "X", "glos_napina", "Napina fałdy głosowe i podwyższa głos.", "pierc", "tarcz")
    m("wewnetrzne_krtani", "Mięśnie wewnętrzne krtani", "mm. laryngis", "gardlo_krtan", ["chrząstki pierścieniowata, tarczowata i nalewkowate"], ["chrząstki nalewkowate i nagłośnia"],
      "cz10", "nerw krtaniowy wsteczny (od błędnego)", "X", "glos_porusza", "Zamykają i otwierają szparę głośni. Otwiera ją tylko mięsień pierścienno-nalewkowy tylny.", "pierc tarcz", "nalewk",
      rys="Chrząstka tarczowata zasłania te mięśnie, dlatego widać ją tylko na rysunku „Przyczep początkowy”.")
    m("zewnetrzne_jezyka", "Mięśnie zewnętrzne języka", "mm. linguae externi", "gardlo_krtan", ["bródkowo-językowy: kolec bródkowy żuchwy", "gnykowo-językowy: kość gnykowa", "rylcowo-językowy: wyrostek rylcowaty"], ["język"],
      "cz12", "nerw podjęzykowy", "XII", "jezyk_porusza", "Bródkowo-językowy wysuwa język. Przy porażeniu wysunięty język zbacza w stronę chorą. Rylcowo-językowy cofa język i unosi jego boki.", "zuch_przod gnyk rylc", "jezyk")
    m("wewnetrzne_jezyka", "Mięśnie wewnętrzne języka", "mm. linguae interni", "gardlo_krtan", ["podłużne: nasada języka", "poprzeczny: przegroda języka", "pionowy: grzbiet języka"], ["podłużne: koniuszek języka", "poprzeczny: boki języka", "pionowy: spód języka"],
      "cz12", "nerw podjęzykowy", "XII", "jezyk_ksztalt", "Zaczynają się i kończą w języku, bez przyczepów na kościach. Skracają go, zwężają i spłaszczają, co jest potrzebne przy mowie i żuciu.", "jezyk", "jezyk",
      rys="Kształt tych mięśni jest w modelu uproszczony.")
    m("podniebienia", "Mięśnie podniebienia miękkiego", "mm. palati mollis", "gardlo_krtan", ["dźwigacz: część skalista kości skroniowej i trąbka słuchowa", "napinacz: kość klinowa i trąbka słuchowa", "podniebienno-językowy: rozcięgno podniebienne"], ["podniebienie miękkie", "podniebienno-językowy: bok języka"],
      "cz10 cz5", "nerw błędny; napinacz: nerw żuchwowy (V3)", "V3, X", "podniebienie_unosi polykanie", "Zamykają drogę do nosa podczas połykania i mowy. Napinacz i dźwigacz otwierają też trąbkę słuchową, dlatego przełykanie wyrównuje ciśnienie w uchu.", "skal skrzyd podnieb", "podnieb jezyk",
      rys="Kształt tych mięśni jest w modelu uproszczony.")
    # ---------------- ZUCIE
    m("zwacz", "Mięsień żwacz", "m. masseter", "zucie", ["łuk jarzmowy"], ["kąt i gałąź żuchwy (zewnętrzna powierzchnia)"], "cz5", "nerw żuchwowy (V3)", "V3", "zuchwa_unosi zuchwa_wysuwa", "Wyczuwa się go na policzku po zaciśnięciu zębów. Bywa przeciążony u osób, które zgrzytają zębami.", "luk_jarzm", "zuch_kat")
    m("skroniowy", "Mięsień skroniowy", "m. temporalis", "zucie", ["dół skroniowy"], ["wyrostek dziobiasty żuchwy"], "cz5", "nerw żuchwowy (V3)", "V3", "zuchwa_unosi zuchwa_cofa", "Przednie włókna unoszą żuchwę, a tylne ją cofają.", "dol_skron", "zuch_dziob")
    m("skrzydlowy_boczny", "Mięsień skrzydłowy boczny", "m. pterygoideus lateralis", "zucie", ["skrzydło większe kości klinowej", "boczna powierzchnia blaszki bocznej wyrostka skrzydłowatego"], ["wyrostek kłykciowy żuchwy", "krążek i torebka stawu skroniowo-żuchwowego"],
      "cz5", "nerw żuchwowy (V3)", "V3", "zuchwa_wysuwa zuchwa_opuszcza zuchwa_bok", "Jedyny mięsień żucia, który pomaga otwierać usta. Ma znaczenie w bólach stawu skroniowo-żuchwowego.", "skrzyd", "zuch_klyk")
    m("skrzydlowy_przysrodkowy", "Mięsień skrzydłowy przyśrodkowy", "m. pterygoideus medialis", "zucie", ["przyśrodkowa powierzchnia blaszki bocznej wyrostka skrzydłowatego", "guz szczęki"], ["kąt żuchwy (wewnętrzna powierzchnia)"],
      "cz5", "nerw żuchwowy (V3)", "V3", "zuchwa_unosi zuchwa_wysuwa zuchwa_bok", "Razem ze żwaczem obejmuje kąt żuchwy jak pętla.", "skrzyd szcz", "zuch_kat")
    # ---------------- MIMIKA
    F, V = "nerw twarzowy", "VII"
    m("naczaszny", "Mięsień naczaszny", "m. epicranius", "mimika", ["brzusiec potyliczny: kresa karkowa najwyższa", "brzusiec czołowy: czepiec ścięgnisty"], ["czepiec ścięgnisty", "skóra brwi i czoła"], "cz7", F, V, "brwi_unosi", "Brzuśce czołowy i potyliczny łączy czepiec ścięgnisty. Przy porażeniu ośrodkowym twarzy czoło nadal się marszczy, przy obwodowym nie.", "potylica", "skora_czola")
    m("okrezny_oka", "Mięsień okrężny oka", "m. orbicularis oculi", "mimika", ["przyśrodkowy brzeg oczodołu", "więzadło powiekowe przyśrodkowe"], ["skóra wokół oczodołu", "powieki"], "cz7", F, V, "powieki_zamyka", "Zamyka oko i rozprowadza łzy. Gdy jest porażony, oko się nie domyka i trzeba chronić rogówkę.", "szcz_oczodol", "powieki")
    m("marszczacy_brwi", "Mięsień marszczący brwi", "m. corrugator supercilii", "mimika", ["przyśrodkowa część łuku brwiowego"], ["skóra nad środkiem brwi"], "cz7", F, V, "brwi_marszczy", "Ściąga brwi do środka i tworzy pionowe zmarszczki.", "czolo", "skora_czola")
    m("podluzny_nosa", "Mięsień podłużny nosa", "m. procerus", "mimika", ["kość nosowa"], ["skóra między brwiami"], "cz7", F, V, "nos_marszczy", "Tworzy poprzeczne zmarszczki u nasady nosa.", "nos", "skora_czola")
    m("nosowy", "Mięsień nosowy", "m. nasalis", "mimika", ["szczęka nad siekaczami i kłem"], ["grzbiet i skrzydło nosa"], "cz7", F, V, "nozdrza", "Zwęża i rozszerza nozdrza. Rysunek obejmuje też mięsień obniżacz przegrody nosa.", "szcz", "skora_nosa")
    m("okrezny_ust", "Mięsień okrężny ust", "m. orbicularis oris", "mimika", ["szczęka i żuchwa przy linii pośrodkowej", "włókna sąsiednich mięśni"], ["skóra i błona śluzowa warg"], "cz7", F, V, "usta_zamyka", "Zamyka i wysuwa wargi. Jest potrzebny do mówienia, jedzenia i gwizdania.", "szcz zuch_przod", "wargi")
    m("dzwigacz_wargi_gornej", "Mięsień dźwigacz wargi górnej", "m. levator labii superioris", "mimika", ["dolny brzeg oczodołu"], ["warga górna"], "cz7", F, V, "warga_unosi", "Odsłania górne zęby.", "szcz_oczodol", "wargi")
    m("dzwigacz_wargi_i_nosa", "Mięsień dźwigacz wargi górnej i skrzydła nosa", "m. levator labii superioris alaeque nasi", "mimika", ["wyrostek czołowy szczęki"], ["skrzydło nosa i warga górna"], "cz7", F, V, "warga_unosi nozdrza", "Pracuje przy grymasie obrzydzenia.", "szcz_oczodol", "wargi skora_nosa")
    m("dzwigacz_kata_ust", "Mięsień dźwigacz kąta ust", "m. levator anguli oris", "mimika", ["dół nadkłowy szczęki"], ["kącik ust"], "cz7", F, V, "kacik_unosi", "Leży pod dźwigaczem wargi górnej.", "szcz", "kacik")
    m("jarzmowy_wiekszy", "Mięsień jarzmowy większy", "m. zygomaticus major", "mimika", ["kość jarzmowa"], ["kącik ust"], "cz7", F, V, "kacik_unosi", "Główny mięsień uśmiechu: ciągnie kącik ust w górę i w bok.", "jarzm", "kacik")
    m("jarzmowy_mniejszy", "Mięsień jarzmowy mniejszy", "m. zygomaticus minor", "mimika", ["kość jarzmowa, bliżej nosa niż jarzmowy większy"], ["warga górna"], "cz7", F, V, "warga_unosi", "Pogłębia bruzdę nosowo-wargową.", "jarzm", "wargi")
    m("smiechowy", "Mięsień śmiechowy", "m. risorius", "mimika", ["powięź przyusznicza i żwaczowa"], ["kącik ust"], "cz7", F, V, "kacik_bok", "Rozciąga usta poziomo. U części osób go nie ma.", "powiez_policzka", "kacik")
    m("policzkowy", "Mięsień policzkowy", "m. buccinator", "mimika", ["wyrostki zębodołowe szczęki i żuchwy przy zębach trzonowych", "szew skrzydłowo-żuchwowy"], ["mięsień okrężny ust i kącik ust"], "cz7", "nerw twarzowy (nerw policzkowy od V3 jest tylko czuciowy)", V, "policzek", "Dociska policzek do zębów, więc jedzenie nie zalega między nimi. Pracuje też przy dmuchaniu.", "szcz zuch_wewn", "kacik")
    m("obnizacz_kata_ust", "Mięsień obniżacz kąta ust", "m. depressor anguli oris", "mimika", ["dolny brzeg żuchwy"], ["kącik ust"], "cz7", F, V, "kacik_obniza", "Nadaje twarzy smutny wyraz.", "zuch_brzeg", "kacik")
    m("obnizacz_wargi_dolnej", "Mięsień obniżacz wargi dolnej", "m. depressor labii inferioris", "mimika", ["dolny brzeg żuchwy pod otworem bródkowym"], ["warga dolna"], "cz7", F, V, "warga_dolna", "Leży pod obniżaczem kąta ust.", "zuch_brzeg", "wargi")
    m("brodkowy", "Mięsień bródkowy", "m. mentalis", "mimika", ["żuchwa pod siekaczami"], ["skóra bródki"], "cz7", F, V, "broda", "Unosi i wysuwa wargę dolną, na przykład przy dąsaniu się.", "zuch_przod", "skora_brody")
    # ---------------- OKO
    m("proste_oka", "Mięśnie proste gałki ocznej", "mm. recti bulbi", "oko", ["pierścień ścięgnisty wspólny w głębi oczodołu"], ["twardówka przed równikiem gałki ocznej"], "cz3 cz6", "górny, dolny i przyśrodkowy: nerw okoruchowy; boczny: nerw odwodzący", "III, VI", "galka_porusza", "Są cztery: górny, dolny, przyśrodkowy i boczny. Porażenie bocznego powoduje zeza zbieżnego.", "oczodol", "twardowka")
    m("skosne_oka", "Mięśnie skośne gałki ocznej", "mm. obliqui bulbi", "oko", ["górny: trzon kości klinowej", "dolny: szczęka w dnie oczodołu"], ["twardówka za równikiem gałki ocznej"], "cz4 cz3", "górny: nerw bloczkowy; dolny: nerw okoruchowy", "IV, III", "galka_skosnie", "Ścięgno górnego zawraca na chrzęstnym bloczku. Przy porażeniu nerwu bloczkowego trudno schodzić po schodach.", "oczodol szcz_oczodol", "twardowka")
    m("dzwigacz_powieki", "Mięsień dźwigacz powieki górnej", "m. levator palpebrae superioris", "oko", ["skrzydło mniejsze kości klinowej"], ["powieka górna i jej tarczka"], "cz3", "nerw okoruchowy", "III", "powieka_unosi", "Jego porażenie powoduje opadanie powieki.", "oczodol", "powieki")
    # ---------------- UCHO
    m("uszne", "Mięśnie uszne", "mm. auriculares", "ucho", ["przedni i górny: czepiec ścięgnisty i powięź skroniowa", "tylny: wyrostek sutkowaty"], ["małżowina uszna"], "cz7", "nerw twarzowy (gałęzie skroniowe i nerw uszny tylny)", V, "ucho_porusza",
      "U ludzi są słabe i szczątkowe. Tylko część osób potrafi świadomie poruszać uszami.", "czepiec sutk", "malzowina_u",
      rys="Kształt tych mięśni jest w modelu uproszczony.")
    m("ucha_srodkowego", "Mięśnie ucha środkowego", "mm. ossiculorum auditus", "ucho", ["mięsień strzemiączkowy: wyniosłość piramidowa kości skroniowej", "mięsień napinacz błony bębenkowej: chrząstka trąbki słuchowej i kość klinowa"],
      ["mięsień strzemiączkowy: szyjka strzemiączka", "mięsień napinacz błony bębenkowej: rękojeść młoteczka"], "cz7 cz5", "strzemiączkowy: nerw twarzowy; napinacz błony bębenkowej: nerw żuchwowy (V3)", "V3, VII", "kosteczki_napina",
      "Kurczą się odruchowo przy głośnym dźwięku i chronią ucho wewnętrzne. Strzemiączkowy to najmniejszy mięsień szkieletowy. Gdy nerw twarzowy jest porażony, dźwięki wydają się zbyt głośne.", "skal skrzyd", "kosteczki_sl",
      rys="Kształt tych mięśni jest w modelu uproszczony.")
