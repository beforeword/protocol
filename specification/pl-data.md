# 15,000 fragmentów · Liczności znaków i kolejność

> listen  
> silent

Każdy wiersz zawiera po jednym l, jednym i, jednym s, jednym t, jednym e i jednym n. Przestawienie liter daje inny wiersz. Same liczności nie pozwalają ustalić, która litera była pierwsza.

Litery można policzyć. Słów „litery”, „można” i „policzyć” też trzeba było się nauczyć, tak jak każdego słowa tego objaśnienia.

> `beforeword → drowerofeb → beforeword`

[Pobierz indeks, mapy znaków i kontrole offline](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Zakres

Każda z 15 serii testów od 53 do 67 używała 1 000 fragmentów. Każda seria obejmowała 496 fragmentów angielskich oraz po 36 w każdym z 14 pozostałych ustawień regionalnych. Daje to 7 440 fragmentów angielskich i po 540 na każde inne ustawienie regionalne. Portugalski i chiński mają po dwa oznaczenia ustawień regionalnych.

| Miara | Liczba |
| --- | ---: |
| Różne źródłowe adresy URL | 3 867 |
| Nazwy hostów | 35 |
| Punkty kodowe Unicode | 2 900 890 |
| Bajty UTF-8 | 3 723 451 |
| Jednostki kodowe UTF-16 | 2 900 893 |
| Punkty kodowe na fragment | 20–919 |

Wszystkie 15 000 oryginalnych ciągów miały różne skróty SHA-256. Kilka fragmentów może pochodzić z tego samego dokumentu. Różne skróty nie ustanawiają niezależnych obserwacji.

## Dwa rekordy dla każdego fragmentu

W obu plikach `wave` i `index` identyfikują wiersz. Indeks biegnie od 0 do 999 w każdej serii.

**Indeks** w `fragments.jsonl` podaje ustawienie regionalne, URL, sekcję, długości i skrót dokładnego ciągu UTF-8. Dla serii 53–63 tekst i ustawienie regionalne 11 000 wejść sprawdzono względem zarchiwizowanych zapisów. Lokalizatory wskazują akapity oraz, tam gdzie są dostępne, zdania. Dla serii 64–67 sprawdzono skróty plików 1 067 pełnych migawek oraz wszystkie 4 000 zakresy bajtów. Pozycja początkowa jest włączna, a końcowa wyłączna.

**Mapy** w `signs.jsonl` podają szerokość w bajtach na każdej pozycji, częstość każdego punktu kodowego oraz skróty sekwencji w przód i odwróconej. W nowym przebiegu odwrócenie kolejności punktów kodowych zachowało liczności i zmieniło skrót we wszystkich 15 000 przypadkach. Drugie odwrócenie przywróciło pierwotną kolejność. Odwracanie punktów kodowych może rozdzielić wyświetlany znak.

Archiwum pomija oryginalne ustępy i pełne migawki źródeł. Mapy ujawniają liczności i długości. Ta reprezentacja nie gwarantuje poufności.

## Kontrole offline

Z wypakowanego katalogu użyj Python 3.10 lub nowszego, aby sprawdzić oba pliki pod kątem zakresu, kolejności, długości i spójności.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Aby porównać z oryginalnymi wejściami, użyj katalogu zawierającego `wave53.json` do `wave67.json`. Każdy plik jest tablicą 1 000 obiektów z polami `locale` i `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

Ostatnie polecenie odtwarza wszystkie trzy formy rekordów, sprawdza granice, odtworzenie bajtów i permutację oraz zapisuje wyniki do `replay/`. Aby sprawdzić pełne migawki źródeł dla serii 64–67, użyj `python3 -B validate.py --sources DIR`.

[Podstawa](https://beforeword.xyz/protocol/pl/core/) · [Źródła](https://beforeword.xyz/protocol/pl/sources/) · [Przykłady lektury](https://beforeword.xyz/protocol/pl/examples/)
