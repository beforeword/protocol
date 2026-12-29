# Jądro rekordu

Jeden rekord, jedna komórka dla każdej skalarnej wartości Unicode. Jądro zachowuje zapis, wyznacza jego granice i zostawia miejsce w każdej pozycji. Nie przypisuje żadnemu znakowi żadnego odczytu.

> Я

Ta litera cyrylicy zajmuje dwa bajty w UTF-8 i odpowiada jednej wartości skalarnej Unicode oraz jednej jednostce kodowej UTF-16. W zdaniu „Jądro zachowuje zapis” każdego słowa trzeba było się nauczyć, także słowa „zachowuje”. Napisanie „zachowuje” nie wykonuje tej operacji. Dotyczy to każdego słowa tego wyjaśnienia, także „nauczyć” i „beforeword”.

Skopiuj TRUTH jako część wiersza, a tych pięć liter pozostanie w kopii. Przekaż TRUTH jako żądaną operację, a strażnik zwróci HALT. Pisownia pozostaje taka sama. Zmienia się pole wejściowe.

## Uruchom lokalnie

[Pobierz jądro i testy](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Specyfikacja techniczna](https://beforeword.xyz/protocol/pl/core/specification/)

Rozpakuj pakiet. Z jego katalogu głównego uruchom przykład i zestaw testów zgodności w Node.js 18 lub nowszym. Żadne z tych poleceń nie wymaga instalacji pakietów ani połączenia z siecią.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Użyj Node.js 24, aby uruchomić także oryginalne zestawy testów.

~~~sh
node check.mjs --full
~~~

## Jeden znak, trzy mapy

Zapisz ten przykład jako run.mjs obok folderu dist i uruchom node run.mjs.

~~~js
import { beforeword, structureOnly, compactStructure, restore }
  from './dist/record.js'

const input = new TextEncoder().encode('Я')
const record = beforeword(input)
console.log(record.cells[0])
console.log(structureOnly(input).cells[0])
console.log(compactStructure(input).widths)
console.log(restore(record))
~~~

Pierwsza komórka ma tę postać.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

Mapa współrzędnych pomija literę i oznaczenie punktu kodowego. Mapa zwarta zwraca ciąg „2”. Odtworzone bajty to 208 i 175. Szerokość nie pozwala ustalić, która litera została zapisana. Wyświetlana litera może zajmować kilka komórek.

## Operacje odwracalne

Osobny moduł może ukryć wybrany zakres, zostawić miejsce, cofnąć zmianę albo przywrócić dane wejściowe po zapisaniu sesji. Stosuje przekazaną operację. Jądro nigdy nie wybiera słowa za czytelnika. Zapisana sesja zachowuje oryginał, w tym wszelki ukryty tekst.

## Zakres

Jądro nie korzysta ze słowników i nie robi wyjątków dla żadnego słowa. Zachowuje wielkość liter, nie normalizuje tekstu Unicode ani nie wysyła żądań sieciowych. Pełny rekord zawiera tekst źródłowy. Gdy wynik wraca na wejście w postaci tekstu, jądro przetwarza litery w RECORD_ONLY, NONE i finalMeaningAllowed tak samo jak w słowie „reguła”.

[Schemat JSON](https://beforeword.xyz/protocol/files/schema.json) · [100 przypadków testowych](https://beforeword.xyz/protocol/files/vectors.json) · [Testy](https://beforeword.xyz/protocol/pl/tests/)
