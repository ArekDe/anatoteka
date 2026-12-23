# Fizjo

Aplikacja na Androida do nauki mięśni dla studentów fizjoterapii. Działa w całości offline, bez kont i bez zbierania danych.

- **Atlas:** 49 mięśni i grup mięśni kończyny górnej z rysunkami, przyczepami, unerwieniem i działaniem.
- **Fiszki:** powtórki planowane algorytmem FSRS-6.
- **Quiz:** pytania o rysunki, przyczepy, nerwy i działanie.
- **Postępy:** seria dni nauki i najsłabsze działy.

> **Treść to wersja robocza.** Opisów nie sprawdził jeszcze specjalista. Błędy najlepiej zgłaszać w Issues, z podaniem źródła.

## Budowanie

Potrzebne są JDK 17 i Android SDK (platforma 37.0).

```sh
./gradlew :app:assembleDebug          # APK: app/build/outputs/apk/debug
./gradlew :app:testDebugUnitTest      # testy
./gradlew :app:recordRoborazziDebug   # zrzuty ekranów: app/build/zrzuty
```

## Gdzie co jest

| Katalog | Zawartość |
|---|---|
| `app/` | aplikacja (Kotlin, Jetpack Compose, Room) |
| `tresc/zbuduj_tresc.py` | opisy mięśni; po zmianie uruchom go, żeby odświeżyć `tresc.json` |
| `ilustracje/` | generowanie rysunków z modelu 3D w Blenderze |

## Rysunki

1. Pobierz `Z-Anatomy.zip` z [repozytorium Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) i rozpakuj. Suma kontrolna użytej wersji jest w `ilustracje/zrodla/z-anatomy-2026-12-23/SHA256SUMS`.
2. Wyrenderuj rysunki (Blender 5.3; skrypt używa kart Intel Arc, a bez nich procesora):
   ```sh
   blender -b --factory-startup --disable-autoexec Startup.blend -P ilustracje/render_zanatomy.py -- png/
   python3 ilustracje/przygotuj.py png/
   ```

Które obiekty modelu składają się na mięsień i jego przyczepy, opisuje `ilustracje/konfiguracja.py`. Oznaczenia początku i końca zostały poprawione względem oryginału tam, gdzie były zamienione.

Znane braki modelu: jeden z trzech mięśni międzykostnych dłoniowych, brak pól przyczepów u części mięśni, niepełne pola m.in. u czworobocznego i najszerszego grzbietu.

## Licencje

- **Kod:** [GPL-3.0-or-later](LICENSE).
- **Rysunki** (`app/src/main/assets/rys`, `mini`): [CC BY-SA 4.0](licencje/CC-BY-SA-4.0.txt). Powstały z modelu [Z-Anatomy](https://www.z-anatomy.com) (Gauthier Kervyn i współautorzy, CC BY-SA 4.0), opartego na BodyParts3D, © The Database Center for Life Science (CC BY 4.0). Zmiany: wybór struktur, kolory, oświetlenie, poprawione oznaczenia przyczepów.
- **Opisy mięśni** (`tresc/`, `tresc.json`): CC BY-SA 4.0.
- **Algorytm powtórek:** port [py-fsrs](https://github.com/open-spaced-repetition/py-fsrs) ([MIT](licencje/py-fsrs-MIT.txt)).
