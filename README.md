# Anatoteka

Interaktywny atlas anatomii i pomoc w nauce na Androida. Działa w całości offline, bez kont i bez zbierania danych.

*Anatoteka is an interactive anatomy atlas and study aid for Android: muscles, bones, joints, nerves, blood vessels and organs in 3D, flashcards and a quiz. It works offline, collects no data and is available in English, German, Polish, Russian and Spanish. Download the APK from the [latest release](https://github.com/ArekDe/anatoteka/releases/latest).*

## Instalacja

1. Na telefonie z Androidem 8.0 lub nowszym otwórz [najnowsze wydanie](https://github.com/ArekDe/anatoteka/releases/latest) i pobierz plik `.apk`.
2. Otwórz pobrany plik. Przy pierwszym razie telefon poprosi o zgodę na instalowanie aplikacji z przeglądarki, a Play Protect może zaproponować sprawdzenie pliku. To normalne przy aplikacjach spoza sklepu.
3. Nowsze wersje instaluje się tak samo, bez usuwania poprzedniej. Postępy w nauce zostają.

## Co jest w środku

- **Mięśnie:** 180 mięśni i grup mięśni całego ciała z rysunkami, przyczepami, unerwieniem i działaniem.
- **Kości:** cały szkielet i chrząstki krtani, 52 strony z elementami kości, połączeniami i mięśniami, które się do nich przyczepiają.
- **Stawy:** 42 strony o stawach, więzadłach, kaletkach, troczkach i powięziach. Przy ruchach jest ich przybliżony zakres i mięśnie, które je wykonują.
- **Nerwy:** 59 stron o nerwach i splotach z przebiegiem, zakresem unerwienia i skutkami uszkodzenia.
- **Naczynia:** 45 stron o tętnicach i żyłach z przebiegiem, gałęziami lub dopływami i obszarem, który zaopatrują.
- **Narządy:** 48 stron o narządach wewnętrznych, mózgowiu i narządach zmysłów z położeniem, budową, czynnością, ukrwieniem i unerwieniem.
- **Model 3D, męski i żeński:** każdą część można obrócić i przybliżyć, a dotknięcie pokazuje jej nazwę. Widok pokazuje też przyczepy, więzadła i powięzie, sąsiednie mięśnie oraz nerwy, naczynia i narządy pod prześwietlonymi kośćmi. Mięśnie można zdejmować warstwami, a mięśnie, więzadła, powięzie i narządy także pojedynczo, i przywracać je po kolei. Do wyboru są dwie jakości: Wysoka (3,8 mln trójkątów) i Oszczędna (1,7 mln).
- **Fiszki o mięśniach:** powtórki planowane algorytmem FSRS-6.
- **Quiz o mięśniach:** pytania o rysunki, przyczepy, nerwy i działanie.
- **Postępy:** seria dni nauki i najsłabsze działy.
- **Języki:** polski, angielski, hiszpański, niemiecki i rosyjski, do wyboru w ustawieniach.

> **Treść to wersja robocza.** Opisów i tłumaczeń nie sprawdził jeszcze specjalista. Błędy najlepiej zgłaszać w Issues, z podaniem źródła.

## Budowanie

Potrzebne są JDK 17 i Android SDK (platforma 37.0).

```sh
./gradlew :app:assembleDebug          # APK: app/build/outputs/apk/debug
./gradlew :app:testDebugUnitTest      # testy
./gradlew :app:recordRoborazziDebug   # zrzuty ekranów: app/build/zrzuty
```

Rysowanie 3D i dotyk sprawdzają testy na podłączonym telefonie. Uruchamiaj je tak, bo `connectedAndroidTest` odinstalowuje aplikację razem z postępami:

```sh
./gradlew :app:assembleDebug :app:assembleDebugAndroidTest
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb install -r app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
adb shell am instrument -w io.github.arekde.anatoteka.test/androidx.test.runner.AndroidJUnitRunner
```

## Gdzie co jest

| Katalog | Zawartość |
|---|---|
| `app/` | aplikacja (Kotlin, Jetpack Compose, Room) |
| `app/src/main/res/values*/strings.xml` | napisy aplikacji w pięciu językach |
| `tresc/` | opisy mięśni (`zbuduj_tresc.py`, `miesnie_dolna.py`, `miesnie_tulow_glowa.py`), kości (`kosci.py`) i nerwów (`nerwy.py`) po polsku, a w `tlumaczenia/` ich przekłady; opisy stawów (`polaczenia.py`), naczyń (`naczynia.py`) i narządów (`narzady.py`) od razu w pięciu językach; po zmianie uruchom `zbuduj_tresc.py`, który odświeża `app/src/main/assets/tresc/` i wypisuje brakujące tłumaczenia |
| `app/…/anatoteka/three/` | wczytywanie i rysowanie modelu 3D (OpenGL ES 3) |
| `ilustracje/` | generowanie rysunków i modelu 3D w Blenderze |

## Rysunki i model 3D

1. Pobierz `Z-Anatomy.zip` z [repozytorium Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) i rozpakuj. Suma kontrolna użytej wersji jest w `ilustracje/zrodla/z-anatomy-2026-12-23/SHA256SUMS`.
2. Wyrenderuj rysunki (Blender 5.3; skrypt używa kart Intel Arc, a bez nich procesora):
   ```sh
   blender -b --factory-startup --disable-autoexec Startup.blend -P ilustracje/render_zanatomy.py -- png/
   python3 ilustracje/przygotuj.py png/
   ANATOTEKA_PLEC=k blender -b --factory-startup --disable-autoexec Startup.blend -P ilustracje/render_zanatomy.py -- png_k/ dzwigacz_odbytu,guziczny,zwieracz_odbytu,zwieracz_cewki,krocza
   python3 ilustracje/przygotuj.py png_k/ k
   ```
   Dwa ostatnie polecenia dają rysunki modelu żeńskiego.
   Cały komplet to około 900 obrazów. Można narysować tylko wybrane mięśnie, podając ich listę po przecinku: `przygotuj.py` podmieni wtedy tylko te. Nie uruchamiaj kilku renderów naraz na jednej karcie. Zmienna `ANATOTEKA_PAMIEC=katalog` zapamiętuje policzone pola przyczepów.
3. Wyeksportuj model 3D dla aplikacji (format plików opisuje początek skryptu):
   ```sh
   for q in wysoka oszczedna; do
     blender -b --factory-startup --disable-autoexec Startup.blend -P ilustracje/eksport3d.py -- app/src/main/assets/model $q
     blender -b --factory-startup --disable-autoexec Startup.blend -P ilustracje/eksport3d.py -- app/src/main/assets/model $q k
   done
   ```
   Końcówka `k` oznacza model żeński.
4. Zrób teksturę kości i miniatury na listy w atlasie (Python z pakietami numpy, Pillow i moderngl):
   ```sh
   python3 ilustracje/tekstura_kosci.py app/src/main/assets/model
   python3 ilustracje/miniatury_3d.py app/src/main/assets/model app/src/main/assets/mini
   ```

`ilustracje/podglad_3d.py` rysuje dowolne części modelu shaderem aplikacji i zapisuje je do pliku PNG, więc zmiany w modelu widać bez telefonu.

Które obiekty modelu składają się na mięsień, jego przyczepy, kość i nerw, opisują `ilustracje/konfiguracja.py` i `ilustracje/miesnie_ciala.py`, na stawy, więzadła i powięzie `ilustracje/stawy.py`, a na naczynia i narządy `ilustracje/naczynia_narzady.py`. Oznaczenia początku i końca zostały poprawione względem oryginału tam, gdzie były zamienione.

Lewa połowa ciała jest odbiciem prawej, jeśli w oryginale obie są takie same. Osobno zapisane są kość ciemieniowa, nerw błędny oraz naczynia i narządy, które się różnią. Stawy, powięzie, oko i ucho są zawsze odbiciem prawej strony, bo w oryginale kilka lewych części leży obok swojego miejsca.

Struktury, których w modelu Z-Anatomy nie ma, dorabia `ilustracje/dorobione.py`:

- **Pola przyczepów:** fragment kości leżący najbliżej mięśnia, w razie potrzeby zawężony zgodnie z podręcznikowym opisem przyczepu.
- **Mięśnie skopiowane z sąsiednich:** międzykostne dłoniowe I i II oraz glistowate stopy II–IV.
- **Mięśnie w uproszczonym kształcie:** dłoniowy krótki, stawowy kolana, lędźwiowy mniejszy, podżebrowe, międzypoprzeczne szyi, dźwigacz jądra, zwieracze zewnętrzne odbytu i cewki moczowej, pozostałe mięśnie krocza, podniebienia miękkiego, rylcowo-językowy, trąbkowo-gardłowy, wewnętrzne języka, uszne i ucha środkowego.
- **Kości i chrząstki:** zęby mądrości, chrząstki żeber XI i XII oraz chrząstki klinowate krtani.
- **Więzadła i torebki:** połączenia głowy z kręgosłupem (więzadła skrzydłowate, poprzeczne z pasmami podłużnymi i szczytu zęba, błony, torebki), torebki stawów międzykręgowych, więzadła mostkowo-żebrowe promieniste, torebki stawu skokowego górnego i podstawy kciuka. Więzadło rzepki jest oddzielone od mięśnia czworogłowego.
- **Troczek zginaczy i kaletka łokciowa.**
- **Małżowina uszna:** zszyta z osobnych części modelu.
- **Nerwy:** przeponowy, pośladkowy dolny, podpotyliczny, splot szyjny, gałęzie tylne, pęczki boczny i przyśrodkowy splotu ramiennego, podżebrowy, końcówka pośladkowego górnego, nerw zasłaniacza wewnętrznego oraz lędźwiowo-krzyżowa część pnia współczulnego. Ich przebieg jest uproszczony i poprowadzony według sąsiednich struktur.
- **Narządy:** domknięta ściana żołądka, migdałki podniebienne, zatoki szczękowe, źrenica oraz kobiece narządy rozrodcze (macica, jajowody, jajniki, pochwa, gruczoł piersiowy), cewka moczowa i naczynia jajnikowe. Wymiary są podręcznikowe, a gruczoł piersiowy jest pokazany jako preparat, bez skóry i tłuszczu.

Nerw błędny kończy się w modelu przy żołądku. Węzłów chłonnych jest tylko część. Serce ma jamy i zastawki, które widać po ukryciu ścian komór, a nerki i płuca są pokazane tylko z zewnątrz. Wątroba ma także osobną stronę z podziałem na segmenty, a rdzeń kręgowy stronę z przekrojem.

## Model żeński

Model żeński powstaje z męskiego przez jedno gładkie przekształcenie, zapisane w `ilustracje/zenski.npz` i stosowane przez `ilustracje/zenski.py`. Dzięki temu wszystkie struktury mają te same nazwy, a mięśnie nadal stykają się z kośćmi. To postać przeciętna, a nie skan jednej osoby. Skąd są liczby:

- **Miednica, kręgosłup, klatka piersiowa, łopatka i czaszka:** średnie różnice między kobietami i mężczyznami, zmierzone na maskach kości 966 dorosłych ze zbioru [TotalSegmentator v2.0.1](https://zenodo.org/records/10047292) (CC BY 4.0, Wasserthal i in.). Średni błąd dopasowania wynosi ok. 1 mm. Skrypty są w `ilustracje/pomiary/`. Wielkość łopatki, obojczyka i czaszki poprawiono według literatury i bazy ANSUR II, bo na skanach często są ucięte.
- **Kości kończyn:** proporcje długości i szerokości z [pomiarów kolekcji mediolańskiej](https://scholars.csus.edu/view/pdfCoverPage?instCode=01CALS_USL&filePid=13306926250001671&download=true). Dłoń i stopa: baza wymiarów [ANSUR II](https://ph.health.mil/topics/workplacehealth/ergo/Pages/Anthropometric-Database.aspx) i [pomiary kości śródręcza i śródstopia](https://pmc.ncbi.nlm.nih.gov/articles/PMC2649659/).
- **Krtań:** [pomiary 157 krtani](https://doi.org/10.5603/fm.109533).
- **Grubość mięśni:** objętości z tego samego zbioru skanów i [masa mięśni według płci](https://pubmed.ncbi.nlm.nih.gov/10904038/).
- **Narządy i naczynia:** przesuwają się i zmniejszają razem z kośćmi. Pęcherz, pętle jelita i esica ustępują miejsca macicy.
- **Krocze:** wymodelowane osobno. Mięsień opuszkowo-gąbczasty obejmuje przedsionek pochwy, a zwieracz cewki ma dodatkowe części: ściskacz cewki oraz zwieracz cewki i pochwy. Kształt jest uproszczony.

Sprawdzenie: szkielet żeński ma 0,93 wysokości męskiego, tyle samo co średni wzrost kobiet i mężczyzn w ANSUR II. Mięśnie pośladkowe mają objętość zgodną ze zmierzoną (0,71–0,77 męskiej), a biodrowo-lędźwiowy jest trochę za gruby (0,67 zamiast 0,65). Rysunki w aplikacji pochodzą z modelu męskiego; w trybie żeńskim własne rysunki mają mięśnie dna miednicy i krocza.

## Licencje

- **Kod:** [GPL-3.0-or-later](LICENSE).
- **Model 3D i rysunki** (`app/src/main/assets/model`, `rys`, `mini`): [CC BY-SA 4.0](licencje/CC-BY-SA-4.0.txt). Pochodzą z modelu [Z-Anatomy](https://www.z-anatomy.com) (Gauthier Kervyn i współautorzy, CC BY-SA 4.0), opartego na BodyParts3D, © The Database Center for Life Science (CC BY 4.0). Zmiany: wybór struktur, uproszczone siatki, zapieczone cieniowanie, kolory, oświetlenie, poprawione oznaczenia przyczepów oraz dorobione struktury opisane wyżej.
- **Opisy** (`tresc/`, `app/src/main/assets/tresc/`): CC BY-SA 4.0.
- **Algorytm powtórek:** port [py-fsrs](https://github.com/open-spaced-repetition/py-fsrs) ([MIT](licencje/py-fsrs-MIT.txt)).
