# Pomiary do modelu żeńskiego

Te skrypty mierzą średnie różnice między szkieletem kobiety i mężczyzny na maskach kości ze zbioru [TotalSegmentator v2.0.1](https://zenodo.org/records/10047292) (CC BY 4.0) i zapisują je jako pole przemieszczeń `ilustracje/zenski.npz`. Eksport modelu i rysunki korzystają tylko z tego gotowego pliku, więc ponowne pomiary nie są potrzebne do zbudowania aplikacji.

Potrzebne są Blender z plikiem `Startup.blend` oraz Python z pakietami numpy, scipy, nibabel i requests. Wszystkie skrypty czytają i zapisują pliki w bieżącym katalogu:

```sh
P=/ścieżka/do/projektu/ilustracje/pomiary
mkdir dane && cd dane && mkdir maski wyn wyn2
blender -b --factory-startup --disable-autoexec Startup.blend -P $P/zrzut.py -- meski   # nasz model poza Blenderem
python3 $P/spis.py && python3 $P/pobierz.py      # spis badań i same maski, bez obrazów CT
python3 $P/wzorzec.py && python3 $P/czaszka.py   # punkty wzorcowe kości modelu
python3 $P/wszyscy.py && python3 $P/wszyscy2.py  # dopasowanie wzorców do każdej osoby
python3 $P/srednie.py && python3 $P/srednie2.py && python3 $P/miednica.py
python3 $P/pole_zenskie.py $P/../zenski.npz
```
