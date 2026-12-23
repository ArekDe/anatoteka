# Anatoteka

Interaktywny atlas anatomii i pomoc w nauce na Androida. Działa w całości offline, bez kont i bez zbierania danych.

*Anatoteka is an interactive anatomy atlas and study aid for Android: muscles, bones and nerves in 3D, flashcards and a quiz. It works offline, collects no data and is available in English, German, Polish, Russian and Spanish. Download the APK from the [latest release](https://github.com/ArekDe/anatoteka/releases/latest).*

## Instalacja

1. Na telefonie z Androidem 8.0 lub nowszym otwórz [najnowsze wydanie](https://github.com/ArekDe/anatoteka/releases/latest) i pobierz plik `.apk`.
2. Otwórz pobrany plik. Przy pierwszym razie telefon poprosi o zgodę na instalowanie aplikacji z przeglądarki, a Play Protect może zaproponować sprawdzenie pliku. To normalne przy aplikacjach spoza sklepu.
3. Nowsze wersje instaluje się tak samo, bez usuwania poprzedniej. Postępy w nauce zostają.

## Co jest w środku

- **Mięśnie:** 180 mięśni i grup mięśni całego ciała z rysunkami, przyczepami, unerwieniem i działaniem.
- **Kości:** cały szkielet i chrząstki krtani, 52 strony z elementami kości, połączeniami i mięśniami, które się do nich przyczepiają.
- **Nerwy:** 59 stron o nerwach i splotach z przebiegiem, zakresem unerwienia i skutkami uszkodzenia.
- **Model 3D:** mięśnie, kości i nerwy można obracać i przybliżać, a dotknięcie części pokazuje jej nazwę. Widok pokazuje też przyczepy, sąsiednie mięśnie i nerwy pod prześwietlonymi kośćmi. Na całym szkielecie można ukrywać mięśnie warstwami albo pojedynczo i przywracać je po kolei. Do wyboru są dwie jakości: Wysoka (2,2 mln trójkątów) i Oszczędna (1 mln).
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
| `tresc/` | opisy mięśni (`zbuduj_tresc.py`, `miesnie_dolna.py`, `miesnie_tulow_glowa.py`), kości (`kosci.py`) i nerwów (`nerwy.py`) po polsku, a w `tlumaczenia/` ich przekłady; po zmianie uruchom `zbuduj_tresc.py`, który odświeża `app/src/main/assets/tresc/` i wypisuje brakujące tłumaczenia |
| `app/…/anatoteka/three/` | wczytywanie i rysowanie modelu 3D (OpenGL ES 3) |
| `ilustracje/` | generowanie rysunków i modelu 3D w Blenderze |

## Rysunki i model 3D

1. Pobierz `Z-Anatomy.zip` z [repozytorium Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) i rozpakuj. Suma kontrolna użytej wersji jest w `ilustracje/zrodla/z-anatomy-2026-12-23/SHA256SUMS`.
2. Wyrenderuj rysunki (Blender 5.3; skrypt używa kart Intel Arc, a bez nich procesora):
   ```sh
   blender -b --factory-startup --disable-autoexec Startup.blend -P ilustracje/render_zanatomy.py -- png/
   python3 ilustracje/przygotuj.py png/
   ```
   Cały komplet to około 900 obrazów. Można narysować tylko wybrane mięśnie, podając ich listę po przecinku: `przygotuj.py` podmieni wtedy tylko te. Nie uruchamiaj kilku renderów naraz na jednej karcie. Zmienna `ANATOTEKA_PAMIEC=katalog` zapamiętuje policzone pola przyczepów.
3. Wyeksportuj model 3D dla aplikacji (format plików opisuje początek skryptu):
   ```sh
   for q in wysoka oszczedna; do
     blender -b --factory-startup --disable-autoexec Startup.blend -P ilustracje/eksport3d.py -- app/src/main/assets/model $q
   done
   ```
4. Odśwież miniatury kości, nerwów i całego ciała na listy w atlasie:
   ```sh
   blender -b --factory-startup --disable-autoexec Startup.blend -P ilustracje/miniatury.py -- app/src/main/assets/mini
   ```

Które obiekty modelu składają się na mięsień, jego przyczepy, kość i nerw, opisują `ilustracje/konfiguracja.py` i `ilustracje/miesnie_ciala.py`. Oznaczenia początku i końca zostały poprawione względem oryginału tam, gdzie były zamienione.

Lewa połowa ciała jest odbiciem prawej (poza kością ciemieniową i nerwem błędnym), bo oryginał jest symetryczny.

Struktury, których w modelu Z-Anatomy nie ma, dorabia `ilustracje/dorobione.py`:

- **Pola przyczepów:** fragment kości leżący najbliżej mięśnia, w razie potrzeby zawężony zgodnie z podręcznikowym opisem przyczepu.
- **Mięśnie skopiowane z sąsiednich:** międzykostne dłoniowe I i II oraz glistowate stopy II–IV.
- **Mięśnie w uproszczonym kształcie:** dłoniowy krótki, stawowy kolana, lędźwiowy mniejszy, podżebrowe, międzypoprzeczne szyi, dźwigacz jądra, zwieracze zewnętrzne odbytu i cewki moczowej, pozostałe mięśnie krocza, podniebienia miękkiego, rylcowo-językowy, trąbkowo-gardłowy, wewnętrzne języka, uszne i ucha środkowego.
- **Kości i chrząstki:** zęby mądrości, chrząstki żeber XI i XII oraz chrząstki klinowate krtani.
- **Małżowina uszna:** zszyta z osobnych części modelu.
- **Nerwy:** przeponowy, pośladkowy dolny, podpotyliczny, splot szyjny, gałęzie tylne, pęczki boczny i przyśrodkowy splotu ramiennego, podżebrowy, końcówka pośladkowego górnego, nerw zasłaniacza wewnętrznego oraz lędźwiowo-krzyżowa część pnia współczulnego. Ich przebieg jest uproszczony i poprowadzony według sąsiednich struktur.

Nerw błędny kończy się w modelu przy żołądku.

## Licencje

- **Kod:** [GPL-3.0-or-later](LICENSE).
- **Model 3D i rysunki** (`app/src/main/assets/model`, `rys`, `mini`): [CC BY-SA 4.0](licencje/CC-BY-SA-4.0.txt). Pochodzą z modelu [Z-Anatomy](https://www.z-anatomy.com) (Gauthier Kervyn i współautorzy, CC BY-SA 4.0), opartego na BodyParts3D, © The Database Center for Life Science (CC BY 4.0). Zmiany: wybór struktur, uproszczone siatki, zapieczone cieniowanie, kolory, oświetlenie, poprawione oznaczenia przyczepów oraz dorobione struktury opisane wyżej.
- **Opisy** (`tresc/`, `app/src/main/assets/tresc/`): CC BY-SA 4.0.
- **Algorytm powtórek:** port [py-fsrs](https://github.com/open-spaced-repetition/py-fsrs) ([MIT](licencje/py-fsrs-MIT.txt)).
