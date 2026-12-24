"""Ktore obiekty modelu Z-Anatomy skladaja sie na naczynia i narzady.

NACZYNIA i NARZADY: strona -> {czesc: (rodzaj, obiekty)}. Nazwa bez strony oznacza prawy obiekt (.r) albo srodkowy;
lewy powstaje z odbicia, a gdy nie jest odbiciem prawego, eksport bierze go osobno. "@nazwa" to cala kolekcja modelu.
Rodzaje naczyn sa w RODZAJE (barwy liniowe).
"""
# W krazeniu plucnym tetnice niosa krew odtlenowana, wiec maja kolor zyl, i odwrotnie.
RODZAJE = {"t": ("tetnica", (.60, .030, .024)), "z": ("zyla", (.045, .13, .44)), "w": ("zyla", (.19, .085, .36)), "tp": ("tetnica", (.06, .17, .50)), "zp": ("zyla", (.66, .060, .050))}

def _(napis): return [x.strip() for x in napis.split(";") if x.strip()]

NACZYNIA = {
    # Tulow
    "aorta": {
        "aorta_wstepujaca": ("t", _("Ascending aorta")), "aorta_luk": ("t", _("Aortic arch")), "aorta_piersiowa": ("t", _("Thoracic aorta")), "aorta_brzuszna": ("t", _("Abdominal aorta"))},
    "wiencowe": {
        "wiencowa_prawa": ("t", _("Right coronary artery; Right inferolateral branch of right coronary artery")),
        "wiencowa_lewa": ("t", _("Left coronary artery; Circumflex artery of heart; Anterior interventricular artery; Septal branches of anterior interventricular artery")),
        "zyly_serca": ("z", _("Great cardiac vein; ????????; Middle cardiac vein; Inferior vein of left ventricle (//Posterior ''); Coronary sinus; Inferior vein of left ventricle"))},
    "plucne": {"tetnice_plucne": ("tp", _("@Pulmonary arteries")), "zyly_plucne": ("zp", _("@Pulmonary veins"))},
    "piersiowa_wewnetrzna": {"piersiowa_wewnetrzna": ("t", _("Internal thoracic artery; Superior epigastric artery; Musculophrenic artery"))},
    "miedzyzebrowe": {"miedzyzebrowe": ("t", _("Posterior intercostal arteries; Subcostal artery; First posterior intercostal artery; Second posterior intercostal artery; Supreme intercostal artery; Superior phrenic arteries"))},
    "pien_trzewny": {
        "pien_trzewny": ("t", _("Coeliac trunk")), "zoladkowa_lewa": ("t", _("Left gastric artery")),
        "watrobowa": ("t", _("Common hepatic artery; Proper hepatic artery; Gastroduodenal artery; Anterior inferior pancreaticoduodenal artery")), "sledzionowa": ("t", _("Splenic artery"))},
    "krezkowa_gorna": {"krezkowa_gorna": ("t", _("Superior mesenteric artery; Middle colic artery; Right colic artery; Ileocolic artery; Colic branch of ileocolic artery; Ileal branch of ileocolic artery; Appendicular artery; Marginal artery; Inferior pancreaticoduodenal artery"))},
    "krezkowa_dolna": {"krezkowa_dolna": ("t", _("Inferior mesenteric artery; Left colic artery; Ascending branch of left colic artery; Descending branch of left colic artery; Sigmoid arteries; Superior anorectal artery"))},
    "nerkowa": {
        "nerkowa": ("t", _("Right renal artery; Left renal artery; Anterior branch of renal artery.r; Anterior branch of renal artery.l; Posterior branch of renal artery.r; Posterior branch of renal artery.l; Intrarenal arteries of right kidney; Intrarenal arteries of left kidney; Inferior suprarenal artery.r; Inferior suprarenal artery.l")),
        "nerkowe_z": ("z", _("Right renal vein; Left renal vein; Intrarenal veins of right kidney; Intrarenal veins of left kidney"))},
    "gonadalne": {"gonadalne_t": ("t", _("Right testicular artery.r; Left testicular artery")), "gonadalne_z": ("z", _("Right testicular vein; Left testicular vein"))},
    "ledzwiowe": {"ledzwiowe": ("t", _("Lumbar arteries")), "krzyzowa_posrodkowa": ("t", _("Median sacral artery")), "przeponowa_dolna": ("t", _("Inferior phrenic artery"))},
    # Szyja i glowa
    "pien_ramienno_glowowy": {"pien_ramienno_glowowy": ("t", _("Brachiocephalic trunk"))},
    "szyjna_wspolna": {"szyjna_wspolna": ("t", _("Right common carotid artery; Left common carotid artery"))},
    "szyjna_zewnetrzna": {
        "szyjna_zewnetrzna": ("t", _("External carotid artery; Ascending pharyngeal artery")), "twarzowa": ("t", _("Facial artery; Angular artery; Superior labial artery; Inferior labial artery; Submental artery")),
        "potyliczna_t": ("t", _("Occipital artery")), "skroniowa_powierzchowna": ("t", _("Superficial temporal artery; Frontal branch of superficial temporal artery; Transverse facial artery")),
        "szczekowa": ("t", _("Maxillary artery; Inferior alveolar artery; Mylohyoid branch of inferior alveolar artery; Mental branch of inferior alveolar artery; Middle meningeal artery; Accessory branch of middle meningeal artery; Posterior deep temporal artery; Anterior deep temporal artery; Posterior superior alveolar artery; Artery of pterygoid canal; Posterior lateral nasal branches of sphenopalatine artery.; Posterior septal branches of sphenopalatine artery; Buccal artery; Descending palatine artery; Infra-orbital artery; Greater palatine artery; ?x"))},
    "szyjna_wewnetrzna": {
        "szyjna_wewnetrzna": ("t", _("Internal carotid artery")),
        "oczna": ("t", _("Ophthalmic artery; Central retinal artery; Short posterior ciliary arteries; Long posterior ciliary arteries; Anterior ethmoidal artery; Anterior septal branches of anterior ethmoidal artery; Posterior ethmoidal artery; Septal branches of posterior ethmoidal artery; Lacrimal artery; Supra-orbital artery; Supratrochlear artery"))},
    "mozgu": {
        "mozgu_przednia": ("t", _("Anterior cerebral artery; Callosomarginal artery; Frontal branches of callosomarginal artery; Pericallosal artery; Orbitofrontal branches of anterior cerebral artery")),
        "mozgu_srodkowa": ("t", _("Middle cerebral artery (M1-segment); Middle cerebral artery (M3-segment); Insular branches of middle cerebral artery (M2); Proximal lateral striate branches; Distal lateral striate branches; Anterior temporal branch; Temporal branches of middle cerebral artery; Posterior temporal branch; Branch to angular gyrus; Temporo-occipital branch; Prefrontal artery; Lateral frontobasal artery; Posterior parietal artery; Artery of central sulcus; Artery of precentral sulcus; Postcentral arterial branch; Parietal branches of middle cerebral artery")),
        "mozgu_tylna": ("t", _("Posterior cerebral artery; Lateral occipital artery; Medial occipital artery; Parieto-occipital artery")),
        "laczace": ("t", _("Anterior communicating artery; Posterior communicating artery"))},
    "kregowa": {
        "kregowa": ("t", _("Vertebral artery; Anterior spinal artery")), "podstawna": ("t", _("Basilar artery; Lateral pontine branches of basilar artery; Medial pontine branches of basilar artery")),
        "mozdzkowe": ("t", _("Superior cerebellar artery; Anterior inferior cerebellar artery; Posterior inferior cerebellar artery"))},
    # Konczyna gorna
    "podobojczykowa": {
        "podobojczykowa": ("t", _("Right subclavian artery; Left subclavian artery")),
        "tarczowo_szyjny": ("t", _("Thyrocervical trunk; Inferior thyroid artery; Suprascapular artery; Transverse cervical artery; (Superficial branch of transverse cervical artery); (Deep branch of transverse cervical artery)")),
        "zebrowo_szyjny": ("t", _("Costocervical trunk; Deep cervical artery"))},
    "pachowa": {
        "pachowa": ("t", _("Axillary artery")), "piersiowo_barkowa": ("t", _("Thoraco-acromial artery; Pectoral branches of thoraco-acromial artery")), "piersiowa_boczna": ("t", _("Lateral thoracic artery")),
        "podlopatkowa": ("t", _("Subscapular artery; Circumflex scapular artery; Thoracodorsal artery")), "okalajace_ramie": ("t", _("Anterior circumflex humeral artery; Posterior circumflex humeral artery"))},
    "ramienna": {"ramienna": ("t", _("Brachial artery; Superior ulnar collateral artery; Inferior ulnar collateral artery")), "gleboka_ramienia": ("t", _("Deep brachial artery; Radial collateral artery; Middle collateral artery"))},
    "promieniowa": {"promieniowa": ("t", _("Radial artery; Palmar carpal branch of radial artery"))},
    "lokciowa": {"lokciowa": ("t", _("Ulnar artery; (Ulnar recurrent artery); Dorsal carpal branch of ulnar artery")), "miedzykostne": ("t", _("Common interosseous artery; Posterior interosseous artery; Recurrent interosseous artery"))},
    "tetnice_reki": {
        "luk_powierzchowny": ("t", _("Superficial palmar arch")), "luk_gleboki": ("t", _("Deep palmar arch; Palmar metacarpal arteries; Dorsal carpal anastomosis; Dorsal metacarpal arteries")),
        "palcowe_reki": ("t", _("Common palmar digital arteries; Proper palmar digital arteries; Dorsal digital arteries of hand"))},
    # Miednica i konczyna dolna
    "biodrowe": {"biodrowa_wspolna": ("t", _("Common iliac artery")), "biodrowa_zewnetrzna": ("t", _("External iliac artery; Inferior epigastric artery"))},
    "biodrowa_wewnetrzna": {
        "biodrowa_wewnetrzna": ("t", _("Internal iliac artery; Anterior division of internal iliac artery; Posterior division of internal iliac artery; Iliolumbar artery; Iliacus branch of iliolumbar artery; Spinal branch of iliolumbar artery; Lumbar branch of iliolumbar artery")),
        "posladkowa_gorna": ("t", _("Superior gluteal artery")), "posladkowa_dolna": ("t", _("Inferior gluteal artery")), "zaslonowa": ("t", _("Obturator artery")),
        "sromowa_wewnetrzna": ("t", _("Internal pudendal artery; Dorsal artery of penis; Deep artery of penis"))},
    "udowa": {"udowa": ("t", _("Femoral artery; Superficial epigastric artery; Superficial external pudendal artery; Deep external pudendal artery"))},
    "gleboka_uda": {
        "gleboka_uda": ("t", _("Deep femoral artery")), "okalajace_udo": ("t", _("Medial circumflex femoral artery; Lateral circumflex femoral artery; Descending branch of lateral circumflex femoral artery")), "przeszywajace": ("t", _("Perforating femoral arteries"))},
    "podkolanowa": {"podkolanowa": ("t", _("Popliteal artery")), "tetnice_kolana": ("t", _("Superior medial genicular artery; Inferior medial genicular artery; Inferior lateral genicular artery; Middle genicular artery; Superior lateral genicular artery; Patellar anastomosis"))},
    "piszczelowa_przednia": {"piszczelowa_przednia": ("t", _("Anterior tibial artery"))},
    "piszczelowa_tylna": {"piszczelowa_tylna": ("t", _("Posterior tibial artery; Calcaneal branches of posterior tibial artery")), "strzalkowa_t": ("t", _("Fibular artery; Calcaneal branches of fibular artery"))},
    "tetnice_stopy": {
        "grzbietowa_stopy": ("t", _("Dorsalis pedis artery; Arcuate artery; Lateral tarsal artery; Deep plantar artery; Dorsal metatarsal arteries; Dorsal digital arteries of foot")),
        "podeszwowe": ("t", _("Medial plantar artery; Superficial branch of medial plantar artery; Lateral plantar artery; Plantar arch; Plantar metatarsal arteries; Perforating branches of plantar metatarsal arteries; Common plantar digital arteries; Proper plantar digital arteries"))},
    # Zyly
    "glowna_gorna": {"glowna_gorna": ("z", _("Superior vena cava")), "ramienno_glowowe": ("z", _("Right brachiocephalic vein; Left brachiocephalic vein; Internal thoracic veins; Superior epigastric veins; Musculophrenic veins; Vertebral vein"))},
    "glowna_dolna": {"glowna_dolna": ("z", _("Inferior vena cava (thoracic part); Inferior vena cava (abdominal part); Lumbar veins")), "watrobowe": ("z", _("Hepatic veins"))},
    "nieparzysta": {"nieparzysta": ("z", _("Azygos vein; Right ascending lumbar vein; Right superior phrenic vein; Right subcostal vein; Right superior intercostal vein")),
                    "nieparzysta_krotka": ("z", _("Hemi-azygos vein; Accessory hemi-azygos vein; Left ascending lumbar vein; Left subcostal vein; Left superior intercostal vein"))},
    "wrotna": {
        "wrotna": ("w", _("Hepatic portal vein")), "krezkowa_gorna_z": ("w", _("Superior mesenteric vein; Middle colic vein; Right colic vein; Right gastro-omental vein")),
        "sledzionowa_z": ("w", _("Splenic vein; Left gastro-omental vein")), "krezkowa_dolna_z": ("w", _("Inferior mesenteric vein; Sigmoid veins"))},
    "szyjna_wewnetrzna_z": {"szyjna_wewnetrzna_z": ("z", _("Internal jugular vein; Superior thyroid vein; Lingual vein")), "twarzowa_z": ("z", _("Facial vein; Common facial vein; Angular vein; Submental vein; Superior labial vein; Inferior labial veins"))},
    "szyjna_zewnetrzna_z": {
        "szyjna_zewnetrzna_z": ("z", _("External jugular vein; Suprascapular vein; Posterior auricular vein; Occipital vein")), "szyjna_przednia_z": ("z", _("Anterior jugular vein")),
        "zazuchwowa": ("z", _("Retromandibular vein; Anterior division of retromandibular vein; Posterior division of retromandibular vein; Superficial temporal veins; Maxillary veins"))},
    "zatoki_opony": {
        "zatoki_strzalkowe": ("z", _("Superior sagittal sinus; Inferior sagittal sinus; Straight sinus; Occipital sinus")), "zatoki_poprzeczne": ("z", _("Transverse sinus; Sigmoid sinus")),
        "zatoki_jamiste": ("z", _("Cavernous sinus; Anterior intercavernous sinus; Posterior intercavernous sinus; Superior petrosal sinus; Inferior petrosal sinus; Basilar venous plexus")), "zyly_oczne": ("z", _("Superior ophthalmic vein; Inferior ophthalmic vein"))},
    "podobojczykowa_z": {"podobojczykowa_z": ("z", _("Right subclavian vein; Left subclavian vein")), "pachowa_z": ("z", _("Axillary vein; Subscapular vein; Circumflex scapular vein; Thoracodorsal vein; Lateral thoracic vein; Anterior circumflex humeral vein; Posterior circumflex humeral vein"))},
    "powierzchowne_gornej": {
        "odpromieniowa": ("z", _("Cephalic vein")), "odlokciowa": ("z", _("Basilic vein")), "posrodkowe_lokcia": ("z", _("Median cubital vein; Median antebrachial vein")), "siec_reki": ("z", _("Dorsal venous network of hand; Dorsal digital veins of hand"))},
    "glebokie_gornej": {"ramienne_z": ("z", _("Brachial veins")), "przedramienia_z": ("z", _("Radial veins; Ulnar veins")), "dloni_z": ("z", _("Superficial venous palmar arch; Deep venous palmar arch; Palmar digital veins"))},
    "biodrowe_z": {
        "biodrowa_wspolna_z": ("z", _("Common iliac vein")), "biodrowa_zewnetrzna_z": ("z", _("External iliac vein; Inferior epigastric vein")),
        "biodrowa_wewnetrzna_z": ("z", _("Internal iliac vein; Superior gluteal veins; Inferior gluteal veins; Internal pudendal vein; Lateral sacral veins; Iliolumbar vein; Deep dorsal vein of penis; Superficial dorsal veins of penis"))},
    "udowa_z": {"udowa_z": ("z", _("Femoral vein")), "gleboka_uda_z": ("z", _("Deep femoral vein; Lateral circumflex femoral veins; Medial circumflex femoral veins; Perforating veins")), "podkolanowa_z": ("z", _("Popliteal vein; Genicular veins"))},
    "powierzchowne_dolnej": {
        "odpiszczelowa": ("z", _("Great saphenous vein; Superficial epigastric vein; External pudendal veins")), "odstrzalkowa": ("z", _("Small saphenous vein")),
        "luk_grzbietowy_stopy": ("z", _("Dorsal venous arch of foot; Dorsal metatarsal veins; Dorsal digital veins of foot; Intercapitular veins of foot"))},
    "glebokie_goleni": {"piszczelowe_przednie_z": ("z", _("Anterior tibial veins")), "piszczelowe_tylne_z": ("z", _("Posterior tibial veins")), "strzalkowe_z": ("z", _("Fibular veins")),
                        "podeszwowe_z": ("z", _("Plantar venous arch; Lateral plantar veins; Medial plantar veins; Plantar metatarsal veins; Plantar digital veins"))},
}

# strona -> {czesc: (barwa, obiekty)}
NARZADY = {
    "serce": {
        "przedsionek_prawy": ((.40, .085, .075), _("Right atrium")), "komora_prawa": ((.47, .070, .055), _("Right ventricle")), "przedsionek_lewy": ((.46, .10, .085), _("Left atrium")), "komora_lewa": ((.42, .050, .040), _("Left ventricle")),
        "zastawki": ((.80, .70, .56), _("Inferior leaflet of right atrioventricular valve; Septal leaflet of right atrioventricular valve; Posterior leaflet of left atrioventricular valve; Left coronary leaflet; Non-coronary leaflet; Right coronary leaflet; Anterior semilunar leaflet of pulmonary valve; Left semilunar leaflet of pulmonary valve; Right semilunar leaflet of pulmonary valve")),
        "miesnie_brodawkowate": ((.52, .12, .09), _("Anterior papillary muscle of right ventricle; Inferior papillary muscle of right ventricle; Septal papillary muscle of right ventricle; Inferior papillary muscle of left ventricle"))},
    "tchawica": {"tchawica": ((.66, .70, .70), _("Trachea")), "oskrzela": ((.68, .66, .62), _("@Bronchi -Trachea"))},
    "pluca": {
        "plat_gorny_p": ((.70, .39, .38), _("Superior lobe of right lung")), "plat_srodkowy_p": ((.74, .45, .42), _("Middle lobe of right lung")), "plat_dolny_p": ((.64, .34, .34), _("Inferior lobe of right lung")),
        "plat_gorny_l": ((.70, .39, .38), _("Superior lobe of left lung")), "plat_dolny_l": ((.64, .34, .34), _("Inferior lobe of left lung"))},
    "jezyk": {"jezyk": ((.60, .17, .16), _("Tongue")), "dziasla": ((.74, .36, .34), _("Gingiva"))},
    "slinianki": {"przyuszna": ((.78, .55, .38), _("Parotid gland; (Accessory parotid gland); Parotid duct")), "podzuchwowa": ((.76, .50, .36), _("Submandibular gland; Submandibular duct")), "podjezykowa": ((.74, .46, .36), _("Sublingual gland"))},
    "przelyk": {"przelyk": ((.62, .29, .25), _("Oesophagus"))},
    "zoladek": {"zoladek": ((.68, .35, .29), _("fizjo zoladek"))},
    "dwunastnica": {"dwunastnica": ((.74, .46, .32), _("Duodenum"))},
    "jelito_cienkie": {"jelito_cienkie": ((.74, .43, .36), _("Jejunum"))},
    "jelito_grube": {
        "wstepnica": ((.62, .37, .29), _("Ascending colon")), "poprzecznica": ((.64, .39, .30), _("Transverse colon")), "zstepnica": ((.62, .37, .29), _("Descending colon")), "esica": ((.60, .35, .28), _("Sigmoid colon")),
        "wyrostek": ((.72, .40, .32), _("Vermiform appendix")), "tasmy": ((.76, .56, .46), _("Free taenia; Mesocolic taenia; Omental taenia"))},
    "watroba": {"watroba": ((.27, .062, .040), _("Liver"))},
    "pecherzyk_zolciowy": {"pecherzyk_zolciowy": ((.15, .30, .075), _("Gallbladder")), "drogi_zolciowe": ((.22, .36, .11), _("Bile duct"))},
    "trzustka": {"trzustka": ((.80, .58, .34), _("Pancreas")), "przewody_trzustkowe": ((.88, .78, .40), _("Pancreatic duct; Accessory pancreatic duct"))},
    "nerki": {"nerki": ((.33, .070, .055), _("Kidney")), "miedniczki": ((.82, .70, .44), _("Renal pelvis"))},
    "moczowody": {"moczowody": ((.82, .70, .44), _("Ureter"))},
    "pecherz": {"pecherz": ((.78, .60, .42), _("Urinary bladder")), "cewka": ((.80, .62, .46), _("Urethra"))},
    "jadra": {"jadro": ((.80, .67, .61), _("Testis")), "najadrze": ((.74, .56, .46), _("Epididymis"))},
    "nasieniowody": {"nasieniowod": ((.82, .74, .62), _("Ductus deferens; Ejaculatory duct")), "pecherzyki_nasienne": ((.76, .60, .42), _("Seminal gland"))},
    "prostata": {"prostata": ((.62, .36, .29), _("Prostate"))},
    "pracie": {"ciala_jamiste": ((.70, .42, .38), _("Corpus cavernosum of penis")), "cialo_gabczaste": ((.66, .36, .36), _("Corpus spongiosum of penis; Glans penis"))},
    "tarczyca": {"tarczyca": ((.50, .12, .09), _("Thyroid gland"))},
    "nadnercza": {"nadnercza": ((.82, .60, .24), _("Suprarenal gland"))},
    "przysadka": {"przysadka": ((.76, .46, .40), _("Adenohypophysis; Neurohypophysis")), "szyszynka": ((.62, .42, .40), _("Pineal gland"))},
    "sledziona": {"sledziona": ((.26, .050, .080), _("Spleen"))},
    "grasica": {"grasica": ((.76, .54, .44), _("Left lobe of thymus; Right lobe of thymus"))},
    "wezly": {
        "wezly_szyi": ((.36, .50, .20), _("Occipital nodes; Bucinator node; Submental nodes; Infra-auricular nodes; Mastoid nodes; Retropharyngeal nodes; Submandibular nodes; Superficial anterior cervical nodes; Supraclavicular nodes; Anterior inferior jugular nodes; Inferior deep lateral cervical nodes; Intraglandular parotid nodes; Jugulodigastric node; Lateral superior jugular node; Mandibular node; Nasolabial node; Paratracheal cervical nodes; Pre-auricular nodes; Pretracheal nodes; Superficial lateral cervical nodes; Superficial parotid nodes; Thyroid nodes")),
        "wezly_pachy": ((.36, .50, .20), _("Brachial nodes; Anterior axillary nodes; Supratrochlear nodes; Infraclavicular nodes; Apical axillary nodes; Central axillary nodes; Lateral axillary nodes; Posterior axillary nodes; Interpectoral nodes; Cubital nodes")),
        "wezly_klatki": ((.36, .50, .20), _("Brachiocephalic nodes; Inferior tracheobronchial nodes; Superior tracheobronchial nodes; Paratracheal thoracic nodes; Intrapulmonary nodes; Juxta-oesophageal nodes; Lateral pericardial nodes; Prepericardial nodes; Node of arch of azygos vein; Node of ligamentum arteriosum; Intercostal nodes; Parasternal nodes; Inferior diaphragmatic nodes; Superior diaphragmatic nodes; Prevertebral nodes")),
        "wezly_tulowia": ((.36, .50, .20), _("Retrocaval nodes; Superior pancreatic nodes; Precaecal nodes; Retrocaecal nodes; Retro-aortic nodes; Cystic node; Medial common iliac nodes; Medial external iliac nodes; Inferior epigastric nodes; Postvesical nodes; (Retropyloric nodes); (Subpyloric nodes); (Suprapyloric node); Appendicular nodes; Central superior mesenteric nodes; Coeliac nodes; Ileocolic nodes; Inferior pancreatic nodes; Intermediate common iliac nodes; Intermediate external iliac nodes; Intermediate lumbar nodes; Juxta-intestinal mesenteric nodes; Lateral aortic nodes; Lateral caval nodes; Lateral common iliac nodes; Lateral sacral nodes; Lateral vesical nodes; Left colic nodes; Middle colic nodes; Obturator nodes; Paracolic superior mesenteric nodes; Pararectal nodes; Pre-aortic nodes; Precaval nodes; Prevesical nodes; Right colic nodes; Right gastric nodes; Right gastro-omental nodes; Sigmoid nodes; Splenic nodes; Subaortic nodes; Superior gluteal nodes; Inferior gluteal nodes; Superior pancreaticoduodenal nodes")),
        "wezly_dolnej": ((.36, .50, .20), _("(Proximal deep inguinal node); (Intermediate deep inguinal node); Superficial popliteal nodes; Deep popliteal nodes; (Anterior tibial node); (Posterior tibial node); (Fibular node); (Lateral lacunar node); Inferior superficial inguinal nodes; Superolateral superficial inguinal nodes; Superomedial superficial inguinal nodes"))},
    "migdalki": {"migdalki": ((.70, .34, .32), _("fizjo migdalek"))},
    "mozg": {
        "plat_czolowy": ((.76, .58, .51), _("@Frontal lobe; Central sulcus")), "plat_ciemieniowy": ((.72, .55, .50), _("@Parietal lobe; Subparietal sulcus; Sulcus interm_prim-Jensen")),
        "plat_skroniowy": ((.78, .60, .50), _("@Temporal lobe; Collateral sulcus; Lat_Fis-post")), "plat_potyliczny": ((.70, .52, .48), _("@Occipital lobe; Parieto-occipital sulcus; Anterior occipital sulcus*")),
        "wyspa": ((.74, .54, .50), _("@Insula; Circular sulcus of insula")), "plat_brzezny": ((.72, .50, .46), _("@Limbic lobe -Hippocampus.r")),
        "istota_biala": ((.86, .82, .74), _("White matter of telencephalon"))},
    "miedzymozgowie": {"wzgorze": ((.78, .60, .50), _("Thalamus")), "podwzgorze": ((.80, .56, .46), _("Hypothalamus; Mamillary body")), "cialo_modzelowate": ((.86, .80, .70), _("Corpus callosum")),
                       "jadra_podstawy": ((.66, .46, .44), _("Caudate nucleus; Putamen; Globus pallidus")), "hipokamp": ((.76, .52, .40), _("Hippocampus; Fornix; Amygdaloid body")),
                       "ciala_kolankowate": ((.70, .50, .62), _("Lateral geniculate body; Medial geniculate body")), "spoidla": ((.88, .82, .60), _("Anterior commissure; Posterior commissure; Habenula; Hippocampal commissure"))},
    "mozdzek": {"polkule_mozdzku": ((.70, .50, .44), _("@Cerebellum"))},
    "pien_mozgu": {"jadro_czerwienne": ((.70, .20, .16), _("Red nucleus")), "srodmozgowie": ((.82, .70, .58), _("Midbrain; Superior colliculus; Inferior colliculus; Base of peduncle")), "most": ((.80, .66, .54), _("Pons")), "rdzen_przedluzony": ((.78, .64, .54), _("Medulla oblongata; Olive; Pyramid of medulla oblongata"))},
    "komory_mozgu": {
        "komory_boczne": ((.16, .46, .72), _("Lateral ventricle")), "komora_trzecia": ((.12, .58, .56), _("Third ventricle")), "wodociag": ((.34, .62, .28), _("Aqueduct of midbrain")), "komora_czwarta": ((.30, .34, .70), _("Fourth ventricle; Central canal'")),
        "splot_naczyniowkowy": ((.70, .16, .16), _("Choroid plexus")), "przegroda_przezroczysta": ((.84, .78, .68), _("Septum pellucidum"))},
    "opony": {"sierp_mozgu": ((.70, .70, .62), _("Falx cerebri")), "namiot_mozdzku": ((.58, .68, .70), _("Tentorium cerebelli"))},
    "rdzen_drogi": {
        "rogi_przednie": ((.62, .22, .20), _("Anterior horn of spinal cord")), "rogi_tylne": ((.60, .34, .44), _("Posterior horn of spinal cord; Nucleus proprius")),
        "istota_posrednia": ((.66, .42, .30), _("Lateral intermediate substance; Intermediolateral nucleus; Intermediomedial nucleus; Spinal reticular process; Central canal")),
        "sznury_tylne": ((.10, .34, .70), _("Gracile fasciculus; Cuneate fasciculus")), "drogi_korowe": ((.80, .34, .05), _("Lateral corticospinal tract; Anterior corticospinal tract")),
        "drogi_wzgorzowe": ((.10, .50, .20), _("Lateral spinothalamic tract; Anterior spinothalamic tract; Spinotectal tract; Posterolateral tract")), "drogi_mozdzkowe": ((.42, .20, .62), _("Anterior spinocerebellar tract; Posterior spinocerebellar tract")),
        "drogi_pozapiramidowe": ((.80, .62, .08), _("Rubrospinal tract; Tectospinal tract; Lateral vestibulospinal tract; Medial vestibulospinal tract; Lateral reticulospinal tract; Medial reticulospinal tract")),
        "peczki_wlasne": ((.72, .72, .66), _("Anterior fasciculus proprius; Lateral fasciculus proprius; Posterior fasciculus proprius"))},
    "jadra_nerwow": {
        "jadra_ruchowe": ((.76, .22, .06), _("Nucleus of oculomotor nerve; Nucleus of trochlear nerve; Nucleus of abducens nerve; Motor nucleus of facial nerve; Nucleus ambiguus; Nucleus of accessory nerve; Nucleus of hypoglossal nerve")),
        "jadra_przywspolczulne": ((.14, .52, .20), _("Accessory nucleus of oculomotor nerve; Superior salivatory nucleus; Inferior salivatory nucleus; Posterior nucleus of vagus nerve")),
        "jadra_czuciowe": ((.10, .34, .72), _("Vestibular nuclei; Anterior cochlear nucleus; Posterior cochlear nucleus"))},
    "oko": {
        "galka_oczna": ((.86, .85, .82), _("Sclera")), "rogowka": ((.50, .66, .74), _("Cornea")), "teczowka": ((.10, .30, .38), _("Iris")), "zrenica": ((.012, .012, .016), _("fizjo zrenica")), "soczewka": ((.80, .82, .70), _("Lens")), "obwodka_rzeskowa": ((.84, .74, .48), _("Zonular fibres")),
        "siatkowka": ((.78, .32, .16), _("Retina")), "cialo_szkliste": ((.56, .72, .76), _("Vitreous body")), "wiezadlo_galki": ((.66, .70, .64), _("Suspensory ligament of eyeball"))},
    "aparat_lzowy": {
        "gruczol_lzowy": ((.80, .54, .40), _("Lacrimal gland")), "kanaliki_lzowe": ((.24, .54, .70), _("Lacrimal canaliculus; Ampulla of lacrimal canaliculus")), "woreczek_lzowy": ((.16, .44, .66), _("Lacrimal sac")),
        "przewod_nosowo_lzowy": ((.30, .58, .62), _("Nasolacrimal duct")), "tarczki_powiek": ((.80, .74, .62), _("Superior tarsus; Inferior tarsus"))},
    "ucho": {
        "malzowina_uszna": ((.76, .56, .48), _("fizjo malzowina")), "blona_bebenkowa": ((.80, .76, .68), _("Tympanic membrane")), "trabka_sluchowa": ((.78, .52, .44), _("Auditory tube")),
        "slimak": ((.62, .44, .70), _("Cochlea")), "przedsionek": ((.36, .54, .72), _("Vestibule"))},
    "gardlo": {
        "nosogardlo": ((.74, .42, .38), _("Nasopharynx")), "gardlo_ustne": ((.70, .34, .31), _("Oropharynx")), "gardlo_krtaniowe": ((.64, .30, .28), _("Laryngopharynx")),
        "podniebienie_miekkie": ((.78, .46, .42), _("Soft palate")), "jezyczek": ((.76, .40, .38), _("Uvula of palate"))},
    "siec": {
        "siec_wieksza": ((.84, .68, .34), _("Greater omentum")), "siec_mniejsza": ((.82, .72, .46), _("Lesser omentum")), "krezka_okreznicy": ((.80, .62, .40), _("Mesocolon")), "krezka_wyrostka": ((.78, .58, .42), _("Meso-appendix"))},
    "segmenty_watroby": {
        "segment_1": ((.60, .50, .10), _("Posterior segment of liver (I)")), "segment_2": ((.12, .42, .56), _("Left posterior lateral segment of liver (II)")), "segment_3": ((.20, .56, .42), _("Left anterior lateral segment of liver (III)")),
        "segment_4": ((.62, .30, .08), _("Left medial segment of liver (IV)")), "segment_5": ((.52, .10, .10), _("Anterior medial segment of liver (V)")), "segment_6": ((.44, .20, .50), _("Anterior lateral segment of liver (VI)")),
        "segment_7": ((.16, .26, .62), _("Posterior lateral segment of liver (VII)")), "segment_8": ((.66, .24, .30), _("Posterior medial segment of liver (VIII)"))},
    "oplucna": {"oplucna": ((.46, .52, .70), _("Pleura"))},
    "jama_nosowa": {
        "blona_sluzowa_nosa": ((.74, .32, .30), _("Mucosa of nasal cavity")), "zatoki_czolowe": ((.20, .50, .70), _("Sinus of frontal bone")), "zatoka_klinowa": ((.46, .30, .66), _("Sinus of sphenoid bone")),
        "komorki_sitowe": ((.20, .56, .34), _("Anterior cells of ethmoid bone; Middle cells of ethmoid bone; Posterior cells of ethmoid bone")), "zatoki_szczekowe": ((.76, .50, .12), _("fizjo zatoka szczekowa"))},
    "przytarczyce": {"przytarczyce": ((.80, .60, .22), _("Superior parathyroid gland; Inferior parathyroid gland"))},
    "macica": {"macica": ((.68, .30, .29), _("fizjo macica")), "jajowody": ((.74, .38, .35), _("fizjo jajowod"))},
    "jajniki": {"jajniki": ((.84, .72, .62), _("fizjo jajnik"))},
    "pochwa": {"pochwa": ((.74, .40, .39), _("fizjo pochwa"))},
    "piersi": {"gruczol_piersiowy": ((.80, .52, .30), _("fizjo gruczol piersiowy")), "przewody_mleczne": ((.90, .82, .66), _("fizjo przewody mleczne")), "brodawka": ((.56, .29, .25), _("fizjo brodawka"))},
}
# Strony, ktorych czesci sa tylko na nich: powtarzaja inna czesc (watroba) albo zaslaniaja pol tulowia.
OSOBNE = {"segmenty_watroby", "oplucna", "siec", "rdzen_drogi"}
# Z rdzenia zostaje plaster (od, do w mm) na wysokosci zgrubienia szyjnego: cala dlugosc ukladu istoty szarej i drog jest nieczytelna.
PLASTER = {"rdzen_drogi": (1483, 1497)}
PRZEZROCZYSTE = {"oplucna", "rogowka", "blona_sluzowa_nosa"}
MESKIE = {"jadra", "nasieniowody", "prostata", "pracie"}
ZENSKIE = {"macica", "jajniki", "pochwa", "piersi"}
# Czesci mezczyzny, ktorych w modelu zenskim nie ma albo ktore dorabia dorobione.py.
BEZ_KOBIETY = ("Dorsal artery of penis", "Deep artery of penis", "Deep dorsal vein of penis", "Superficial dorsal veins of penis")
ZAMIANA_K = {"Urethra": "fizjo cewka moczowa", "Right testicular artery.r": "fizjo jajnikowa t r", "Left testicular artery": "fizjo jajnikowa t l", "Right testicular vein": "fizjo jajnikowa z r", "Left testicular vein": "fizjo jajnikowa z l"}
