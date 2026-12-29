# beforeword · Mapy rekordów i odwracalne edycje

Specyfikacja implementacyjna · 29 grudnia 2026 · Kandydat do wydania `1.0.0-rc.1`

W [Protokole czytania](https://beforeword.xyz/protocol/pl/) wiersze „Kirill.” i „Kirill!” różnią się w jednej pozycji. Każdy końcowy znak interpunkcyjny zajmuje 1 bajt. Sama mapa długości daje ten sam wynik dla obu wierszy. Pełny rekord zachowuje tę różnicę. Warstwa edycji może zachować pierwszy wiersz i pokazać drugi, jeśli wywołujący dostarczy tę zmianę. Żadna z tych operacji nie dostarcza głosu osoby, która zawołała to imię.

## 1. Zakres i wersje

| Identyfikator | Dotyczy | Punkt wejścia JavaScript |
| --- | --- | --- |
| `beforeword/1.0` | Rekord, współrzędne i współrzędne zwarte | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Sesja, wariant rzutowany i zapisana historia | `dist/index.js` · `TRANSFORM` |

Wersja produktu to 2.0. Dwa powyższe ciągi znaków identyfikują formaty danych. Dopasuj każdy ciąg dokładnie, łącznie z wielkością liter. Wersja pakietu referencyjnego jest odrębna. Zachowaj oba moduły ES razem. Drugi importuje pierwszy i ponownie eksportuje jego publiczne API. Implementacja samych map rekordów może używać pierwszego modułu niezależnie.

Kontrakt obejmuje sekwencję dostarczoną do modułu. Wszystkie pozycje są traktowane tak samo, w tym interpunkcja, słowo „beforeword” i poniższe nazwy pól. Rdzeń nie wybiera fragmentu, nie narzuca sposobu jego odczytania i nie podpowiada, czym wypełnić wolne miejsce. Tylko jawne edycje tworzą wariant. Protokół ani nie wymaga zmiany, ani nie wybiera reguły odczytu dla wiersza takiego jak `1 + 1 = 10`.

Poniższe reguły określają obserwowalne wyniki. Inna implementacja może używać innych struktur danych. Szczegóły dotyczące wartości JavaScript, wyjątków i tożsamości obiektów określają referencyjne API.

## 2. Wejście i notacja

### Ścisłe dekodowanie

Rekord jest skończoną sekwencją bajtów w ścisłym UTF-8. Puste wejście jest prawidłowe. Funkcje bajtowe przyjmują `Uint8Array` z buforem w pamięci niewspółdzielonej. Kopiują wyłącznie część bufora wskazaną przez przekazany widok. Bajt 0 jest jego pierwszym bajtem, nawet dla podtablicy. Późniejsza modyfikacja wejścia nie może zmienić wyniku.

Czytaj od lewej do prawej w kolejności pamięci. Przy każdym bajcie początkowym zaakceptuj dokładnie jeden wiersz z tej tabeli. Wpisy są szesnastkowe, zakresy są domknięte, a półpauza oznacza brak dalszego bajtu. Są to sekwencje z RFC 3629 §4.

| Pierwszy | Drugi | Trzeci | Czwarty |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC lub EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

Dla pojedynczego bajtu użyj jego wartości. Dla sekwencji wielobajtowej o długości 2, 3 lub 4 weź odpowiednio dolne 5, 4 lub 3 bity pierwszego bajtu. Dołącz dolne 6 bitów każdego bajtu kontynuacji w kolejności. Jeśli żaden wiersz nie pasuje, także przy uciętym ogonie, zgłoś niepowodzenie na bajcie początkowym tej sekwencji. Nie zwracaj wyniku częściowego.

Adaptery łańcuchów przyjmują prymitywny łańcuch JavaScript. Odczytuj każdy wysoki surogat `D800–DBFF` wraz z dokładnie jednym następującym po nim niskim surogatem `DC00–DFFF`. Dla jednostek kodowych `h` i `l` wartość skalarna ma postać `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Odrzuć każdy niesparowany surogat na jego własnym indeksie UTF-16. Wszystkie pozostałe jednostki występują samodzielnie. Przekaż łańcuch bezpośrednio do adaptera, gdy ta kontrola ma znaczenie. Wstępna konwersja za pomocą `TextEncoder` mogła już zastąpić niesparowany surogat.

Zachowaj U+FEFF nawet na początku, dosłowny U+FFFD, U+0000, znaki sterujące, nieprzypisane skalary i nieznaki. Zachowaj wielkość liter, odstępy i zakończenia wierszy. Nie wykonuj normalizacji, przycinania, podstawiania błędów, konwersji typograficznej, identyfikacji języka ani segmentacji na słowa lub grafemy. CR i LF zajmują osobne pozycje. Sekwencje `"é"` i `"e\u0301"` mają odpowiednio 1 i 2 komórki. Cytowane sekwencje ucieczki w przykładach oznaczają zdekodowane wartości łańcuchów.

### Trzy układy współrzędnych

**Komórka** reprezentuje jedną wartość skalarną Unicode w logicznej kolejności sekwencji, niezależnie od układu lub kierunku pisma. Glif może obejmować wiele komórek. Dla `n` komórek istnieje `n + 1` granic ponumerowanych od 0 do `n`. Przedział `[from,to)` obejmuje lewy kraniec i wyklucza prawy. Wymagaj `0 ≤ from ≤ to ≤ n`. Pusty przedział `[n,n)` jest prawidłowy, także gdy `n = 0`.

Jedna komórka ma dwie granice, jedną przed nią i drugą za nią. Zapis `n + 1` czytamy według wyuczonej konwencji. Także słów „jedną”, „przed”, „za” oraz wszystkich słów wyjaśnienia trzeba było się nauczyć.

Wszystkie indeksy, przesunięcia i liczności są liczbami całkowitymi od 0 do 9 007 199 254 740 991, w granicach długości danej sekwencji. Odrzuć ujemne zero, ułamki, wszelkie wartości, które nie są liczbami skończonymi, oraz niejawne konwersje typów. Przesunięcia bajtowe liczą bajty UTF-8. Przesunięcia UTF-16 liczą jednostki kodowe.

| Skalar, szesnastkowo | Szerokość UTF-8 | Szerokość UTF-16 |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF lub E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Niech `B(i)` i `U(i)` liczą bajty i jednostki UTF-16 przed granicą `i`. Oba zaczynają od zera. Dla każdego skalara o indeksie `i` dodaj odpowiednie szerokości, aby otrzymać `B(i+1)` i `U(i+1)`. Jego cztery przesunięcia w kolejności to `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. Jego **slot** to obiekt `{from: i, to: i+1}`. Slot nie ma pola treści. Wszystkie edycje będą używać tych pierwotnych granic skalarów, nawet gdy wariant zmieni już długość.

## 3. Kontrakt danych

### Wspólny nagłówek

Każda mapa, sesja, projekcja i zapisana historia zaczyna się od pięciu pól. Pola występują bezpośrednio w obiekcie. Nie ma zagnieżdżonego nagłówka. Pierwsze pole zależy od warstwy.

| Pole w kolejności wyjściowej | Wymagana wartość JSON |
| --- | --- |
| `protocol` | `"beforeword/1.0"` dla map lub `"beforeword/transform/1.0"` dla warstwy edycji |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Dla każdego wejścia pole `finalMeaningAllowed` ma wartość `false`. Zgodnie z tą regułą nie przypisuje się ostatecznej interpretacji. Wartość ta nie oznacza, że tekst jest fałszywy. Nazwy i wartości pól nie potwierdzają autorstwa, zgody ani prawdziwości twierdzenia. Rekord w sesji zachowuje własny nagłówek jądra. „Regułą”, „nie” i „fałszywy” też są wyuczonymi słowami.

Każdy wymieniony obiekt ma dokładnie określone dla niego pola. Tablice są gęste i uporządkowane. Używaj zwykłych danych z własnymi wyliczalnymi właściwościami danych. Trzymaj proxy, gettery i obiekty wykonywalne poza API. Aby uzyskać identyczne bajty jak we wzorcu, wypisz klucze w podanej kolejności za pomocą funkcji `JSON.stringify` ze standardu ECMAScript. Nie podawaj parametru replacer ani nie dodawaj białych znaków czy sekwencji ucieczki. Wynik koduj w UTF-8 bez znacznika BOM przed dokumentem JSON i bez końcowego znaku nowego wiersza. Pozostawia to nienaruszone wszelkie U+FEFF wewnątrz źródła. Rozwinięte przykłady używają białych znaków dla czytelności.

Odczytujące implementacje sprawdzają zdekodowane wartości i mogą akceptować inną kolejność pól obiektu. Zapisy JSON takie jak `"Я"` i `"\u042F"` dekodują się do tej samej wartości. Tam, gdzie trzeba wymusić unikatowe klucze, sprawdź je przed parsowaniem. JavaScript `JSON.parse` zachowuje ostatnie wystąpienie.

### Trzy mapy

| Konstruktor | Wynik | Pola po nagłówku |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

Pełna mapa zawiera dokładne zdekodowane `source`. Każda tablica ma długość `n`. Każda komórka niesie indeks `id` liczony od zera, jednoskalarowy łańcuch `value`, jego etykietę `codePoint` oraz cztery przesunięcia. Zapisuj etykietę jako `U+`, po którym następują wielkie cyfry szesnastkowe, dopełnione z lewej zerami do co najmniej czterech cyfr. Konkatenacja wszystkich `value` po kolei musi dać całe źródło.

Dla bajtów `D0 AF` pełna mapa ma postać

```json
{
  "protocol": "beforeword/1.0",
  "status": "RECORD_ONLY",
  "authority": "NONE",
  "finalMeaningAllowed": false,
  "encoding": "UTF-8",
  "source": "Я",
  "cells": [
    {
      "id": 0, "value": "Я", "codePoint": "U+042F",
      "byteStart": 0, "byteEnd": 2, "utf16Start": 0, "utf16End": 1
    }
  ],
  "slots": [{"from": 0, "to": 1}]
}
```

Mapa struktury pomija `source`. Jej komórki zawierają dokładnie `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` w tej kolejności. Współrzędne i sloty zgadzają się z pełną mapą.

Mapa zwarta przechowuje po jednej cyfrze ASCII od `1` do `4` na skalar, w kolejności, jako pojedynczy łańcuch `widths` bez separatorów. Każda cyfra podaje szerokość UTF-8. Odtwórz mapę struktury, używając sum prefiksowych z §2. Przyrost UTF-16 wynosi 2 dla cyfry `4`, a w pozostałych przypadkach 1. Wygeneruj jeden slot dla każdej cyfry. Puste wejście daje `widths: ""`, albo dwie puste tablice w każdej mapie rozwiniętej, z `source: ""` w pełnej mapie.

### Walidacja i odzyskiwanie bajtów

Użyj `isRecordMap(x)`, `isStructureMap(x)` lub `isCompactMap(x)` na zdekodowanych danych. Każda zwraca wartość logiczną dla dokładnie tego kształtu. Sprawdź nagłówek, dozwolone klucze i typy. W mapie zwartej sprawdź każdą cyfrę. W mapach rozwiniętych zweryfikuj obie długości tablic, każdy indeks, każdy slot i każdą kolejną granicę od zera. W mapie struktury wymagaj szerokości bajtowej od 1 do 4 oraz odpowiadającej jej szerokości UTF-16. W pełnej mapie przejdź źródło niezależnie, porównaj każdy skalar, etykietę i szerokość oraz wymagaj, by ostatnia komórka wyczerpywała źródło. Samo sprawdzenie kształtu nie wychwyci niespójności między polami.

`expandStructure` najpierw waliduje mapę zwartą. `restore(record)` ponownie waliduje pełną mapę przed przydzieleniem świeżego `Uint8Array` o długości `B(n)`. Koduj wartość każdej komórki po kolei, używając najkrótszej sekwencji UTF-8 z §2. Dla wartości wielobajtowej umieszczaj kolejne młodsze 6-bitowe grupy w bajtach kontynuacji od prawej do lewej z prefiksem `10`. Pozostałe bity poprzedź prefiksem `110`, `1110` lub `11110` dla szerokości 2, 3 lub 4. Jednoznaczne akceptowane kodowanie każdego skalara umożliwia odzyskanie bajt po bajcie. Wejście łańcuchowe odzyskuje kodowanie UTF-8 tego łańcucha.

Żadna postać współrzędnych nie może ogólnie dostarczyć wartości pierwotnych. Obie ujawniają wzorce długości. Walidacja sprawdza spójność wewnętrzną. Potwierdź tożsamość z osobno przechowywanym źródłem, porównując odzyskane bajty z tym źródłem.

## 4. Zakresy i wyszukiwania odwrotne

Użyj świeżej pełnej mapy lub mapy struktury albo już zwalidowanej niemutowalnej kopii. Najpierw rozwiń mapę zwartą. Funkcje zakresów opierają się na integralności mapy i nie walidują jej ponownie.

`rangeOf(map, from, to)` zwraca `Span` z kluczami `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. Ostatnie cztery wartości to `B(from)`, `B(to)`, `U(from)`, `U(to)`. Na niezerowej granicy odczytaj koniec poprzedniej komórki.

`boundaryAt(map, axis, offset)` przyjmuje `"byte"` lub `"utf16"`. Sprawdź przesunięcie względem odpowiedniej sumy całkowitej, włącznie. Zwróć 0 dla zera. W przeciwnym razie znajdź pierwszą komórkę, której koniec na tej osi jest większy od przesunięcia lub mu równy. Zwróć jej indeks plus 1 tylko przy równości. Przesunięcie wewnętrzne kończy się niepowodzeniem bez zaokrąglania.

Dla `"Я 🍀\r\n"` wynik zwarty to `"21411"`. Końcowa granica to 5, przy bajcie 9 i jednostce UTF-16 6.

| Komórka | Skalar | Bajty | Jednostki UTF-16 |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

Przedział bajtów `[3,7)` dekoduje się do tego samego łańcucha co wycinek JavaScript `source.slice(2,4)`. Przesunięcie UTF-16 3 wpada do wnętrza pary surogatów. Jest nieprawidłowe jako granica, mimo że granica skalarów 3 istnieje.

## 5. Odwracalne edycje

### Sesja i działania

`openBytes(bytes)` i `openText(text)` stosują te same reguły wejścia co rdzeń. Nowa sesja zawiera pełny `record`, pustą sortowaną tablicę `edits`, dwa puste stosy historii `past` i `future` oraz zerowe liczniki `undoCount` i `redoCount`, w tej kolejności po nagłówku edycji. Przekazuj tylko sesje zwrócone przez moduł. Zapisane dane wczytuj przez `deserialize`.

Edycja ma uporządkowane klucze `kind`, `from`, `to`, a następnie `value` dokładnie tam, gdzie jest wymagane. Cel usunięcia ma tylko `from` i `to`. Oba indeksy zawsze odnoszą się do pierwotnego rekordu.

| `kind` | Wymagany zakres | `value` | Wynik |
| --- | --- | --- | --- |
| `hide` | `from < to` | Nieobecne | Pusty ciąg |
| `slot` | `from < to` | Nieobecne | `[ ___ ]` |
| `replace` | `from < to` | Wymagane | Dostarczony ciąg |
| `insert` | `from = to` | Wymagane | Dostarczony ciąg |

Wymagaj niepustego, poprawnie utworzonego prymitywnego ciągu dla każdej dostarczonej wartości. Użyj `hide`, aby niczego nie emitować. Stała `PLACEHOLDER` ma siedem skalarów ASCII, szesnastkowo `5B 20 5F 5F 5F 20 5D`. Niewypełnione miejsce w rdzeniu zawiera tylko współrzędne. Jawne działanie `slot` emituje symbol zastępczy raz dla całego swojego zakresu. Zachowaj rodzaj nawet wtedy, gdy podstawienie zapisuje `[ ___ ]` lub dokładnie powtarza źródło. Żaden literał w źródle nie wyzwala edycji.

### Transakcja atomowa

`commit(s, {remove, add})` przyjmuje dwie wymagane tablice. Co najmniej jedna musi zawierać element. Zastosuj następujące kroki jako jedną całość.

1. Sprawdź postać operacji i obie tablice. Zweryfikuj i skopiuj cele w kolejności wejścia, a następnie przychodzące edycje. Sprawdź każdą postać przed jej granicami, a następnie sprawdź zakres działania i każdą wartość.
2. Posortuj każdą kopię według rosnącego `from`, rozstrzygając remisy według rosnącego `to`. Dopasuj każde usunięcie dokładnie raz do istniejących aktywnych edycji po obu końcach. Brakujące i powtórzone cele kończą się niepowodzeniem, nawet jeśli ten sam cel występuje w `add`.
3. Połącz pozostałe edycje z dodatkami i posortuj według tej samej reguły. Dla każdej kolejnej pary `a, b` odrzuć `b.from < a.to` lub identyczne pary końców. To odrzuca przecinające się zakresy, wstawienie ściśle wewnątrz pochłoniętego zakresu oraz dwa wstawienia w jednym punkcie.
4. Przy powodzeniu zwróć nową sesję z tym planem, tym samym pierwotnym rekordem i jednym nowym wpisem historii zawierającym pełne usunięte i dodane edycje. Wyczyść stos ponowień nowej sesji. Niepowodzenie pozostawia całą wcześniejszą sesję dostępną bez częściowej zmiany.

Przyległe przedziały są dozwolone. Przy wspólnej granicy kolejność wyjścia to lewy przedział, wstawienie, a potem prawy przedział. Aby wstawić kilka skalarów w jednym punkcie, prześlij jeden ciąg. Aby zmienić aktywną edycję, usuń jej dokładny cel i dodaj nową edycję w tej samej transakcji. Udana transakcja liczy się jako krok nawet wtedy, gdy rzutowany tekst pozostaje identyczny.

### Historia

Implementacja referencyjna zamraża mapy, sesje, edycje, ogniwa historii, projekcje oraz ich składowe tablice i obiekty. Nie przechowuje żadnej ukrytej bieżącej sesji. Każdy stos to `null` albo ogniwo z `change`, `next`, `depth`. Zmiana zawiera `removed` i `added`. Głębokość to 1 plus głębokość następnego ogniwa, przy użyciu zera dla pustego stosu. Liczniki są równe odpowiednim głębokościom. Stare sesje pozostają używalne w różnych gałęziach.

| Wywołanie | Wynik |
| --- | --- |
| `apply(s, ...edits)` | Jedna transakcja bez usunięć. Wymaga co najmniej jednej edycji. |
| `revert(s, from, to)` | Jedno odwracalne usunięcie dokładnego aktywnego celu. |
| `reset(s)` | Jedno odwracalne usunięcie wszystkich aktywnych edycji. Zwraca `s` bez zmian, gdy żadna nie jest aktywna. |
| `undo(s)` | Usuń dodatki ostatniego kroku, przywróć jego usunięcia i przenieś ten krok z przeszłości do przyszłości. |
| `redo(s)` | Zastosuj ponownie następny przyszły krok i przenieś go z powrotem do przeszłości. |

Jeśli odpowiedni stos jest pusty, `undo` lub `redo` zwraca ten sam obiekt sesji. Reset bez aktywnych edycji także zachowuje wszystkie kroki ponowienia.

## 6. Rzutowanie wariantu

`project(s)` zwraca nagłówek edycji, a następnie `text` i `spans`. Każdy segment w `spans` ma uporządkowane klucze `kind`, `source`, `view`. Zarówno `source`, jak i `view` są `Span` zgodnie z definicją w §4, każdy mierzony we własnej sekwencji. Pierwotny ciąg pozostaje w `s.record.source`.

Zacznij z kursorem pierwotnym na 0 i wszystkimi trzema przesunięciami widoku na 0. Odwiedź posortowane aktywne edycje. Wyemituj jeden segment `keep` dla każdej niepustej luki między kursorem a następną edycją. Skopiuj tę lukę dokładnie. Wyemituj jeden segment na edycję zgodnie z §5, a następnie ustaw kursor na jej `to`. Po ostatniej edycji skopiuj każdy niepusty ogon jako jeden `keep`. Dla każdej emisji pobierz przesunięcia pierwotne z rekordu i zwiększ przesunięcia widoku o liczbę skalarów, długość UTF-8 i długość UTF-16 wyemitowanego ciągu. Połącz te ciągi w tej kolejności, aby utworzyć `text`.

Obie sekwencje są pokryte w sposób ciągły. Zachowaj pustą rozpiętość źródła dla każdego wstawienia i pustą rozpiętość widoku dla każdego ukrytego zakresu. Zachowuj oddzielność działań sąsiadujących. Niezmienione puste źródło daje `text: ""` i `spans: []`.

### Przykładowe rzutowanie

Zacznij od tych samych pięciu komórek co w §4. Wyemituj miejsce dla pierwszego skalara, wstaw wykrzyknik, ukryj spację i zastąp koniczynę przez `"e\u0301"`. Wariant to `"[ ___ ]!e\u0301\r\n"`. Ostatnie dwie kolumny liczą przesunięcia w wariancie.

| Rodzaj | Skalery źródła | Skalery widoku | Bajty widoku | UTF-16 widoku |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Przenoszenie granicy między sekwencjami

`mapBoundary(p, axis, offset)` przyjmuje projekcję z `project` oraz **granicę skalarną** po stronie `"source"` albo `"view"`. Sprawdź granice po żądanej stronie. Zwróć `{min, max, exact}` po stronie przeciwnej. Tutaj oba ograniczenia są domknięte.

Dla pozycji `x` uwzględnij każdy segment, który na wybranej osi zaczyna się nie później niż w `x` i kończy nie wcześniej niż w `x`. Na wspólnej granicy uwzględnij oba sąsiednie segmenty i wszystkie segmenty o zerowej długości w tym punkcie. Niech `a,b` oznaczają granice na wybranej osi, a `c,d` granice na drugiej osi. Zastosuj pierwszą pasującą regułę.

| Przypadek | Wnoszące wkład granice po stronie przeciwnej |
| --- | --- |
| `keep` | Pojedyncza granica `c + (x - a)` |
| `a = b` | Wszystkie z `[c,d]` |
| `x = a` | Tylko `c` |
| `x = b` | Tylko `d` |
| Wnętrze edycji | Wszystkie z `[c,d]` |

Weź najmniejszą i największą z wniesionych wartości. Ustaw `exact` na `min === max`. Gdy nie ma segmentów, 0 odwzorowuje się dokładnie na 0. W tabeli powyżej granica źródła 1 odwzorowuje się na granice widoku od 7 do 8. Granica widoku 8 odwzorowuje się z powrotem na granice źródła od 1 do 2. Pojedynczy wynik opisuje tylko pozycję. Nigdy nie wyprowadzaj odpowiedniości między poszczególnymi znakami wewnątrz podstawienia, nawet przy równych długościach.

## 7. Zapisywanie i odtwarzanie sesji

`serialize(s)` zwraca łańcuch JSON zawierający kolejno nagłówek edycji, `source`, `steps`, `cursor`. Zapisz w całości oryginalny łańcuch. Wypisz zastosowane kroki od najstarszego, a następnie pozostałe kroki w kolejności redo. Każdy krok zawiera `remove` i `add`, każde posortowane jak w §5. Usunięte edycje zapisuj tylko jako cele, a dodania jako pełne edycje. Kursor jest równy liczbie zastosowanych kroków. Jedno gniazdo zastosowane do jedynej komórki `"Я"` daje

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` wymaga prymitywnego łańcucha. Sparsuj JSON, zweryfikuj dokładny nagłówek i zestaw pól, wymagaj tablicy kroków oraz poprawnego kursora w `[0, steps.length]`. Otwórz oryginalne źródło, zatwierdź **każdy** krok po kolei, w tym wszystkie kroki po kursorze, a następnie cofnij do kursora. To samo sortowanie, które obowiązuje przy zatwierdzaniu, obowiązuje też przy imporcie. Błędny przyszły krok unieważnia cały plik. Poprawny plik odtwarza aktywne edycje i historię w obu kierunkach.

`originalBytes(s)` wywołuje `restore(s.record)`. Sprawdza i kopiuje oryginał niezależnie od aktywnych edycji. Dla każdej sesji oryginał można odzyskać przed zapisaniem albo po zapisaniu, ponownym otwarciu, cofnięciu lub zresetowaniu.

**Zapisana sesja zawiera oryginał, ukryte fragmenty, zastąpione wartości w zachowanych krokach oraz edycje dostępne do redo.** Dla eksportu zwykłego wariantu eksportuj tylko `project(s).text`. Ogólnie ani tekst, ani projekcja nie dostarczają dość danych, by odwrócić zmianę. Ukrywanie i zastępowanie nie dają żadnej gwarancji anonimowości. Historia spójna wewnętrznie może mimo to opisywać inne źródło.

## 8. Błędy

`RecordError` ma `code` i zerowy indeksowany od początku `offset`. Jego komunikatem jest sam kod dla pustego offsetu, w przeciwnym razie `code@offset`. Te same błędy mają zastosowanie także do bezpośrednich wywołań warstwy edycji, tam gdzie to istotne.

| Kod | Warunek odrzucenia | Offset |
| --- | --- | --- |
| `INVALID_UTF8` | Pierwsza niepoprawnie uformowana sekwencja bajtów, w tym kodowania nadmiarowe, ucięte, surogatowe i spoza zakresu | Jej pierwszy bajt w widoku wejściowym |
| `INVALID_UTF16` | Pierwszy niesparowany surogat w źródle lub wartości edycji | Indeks UTF-16 w obrębie tego łańcucha |
| `INVALID_BYTES` | Nieprawidłowy typ widoku, odłączony widok albo widok poza zakresem | `null` |
| `SHARED_BYTES` | Widok bajtów oparty na współdzielonym magazynie | `null` |
| `INVALID_STRING` | Adapter łańcucha źródłowego otrzymał nieprymitywny łańcuch lub inny typ | `null` |
| `INVALID_MAP` | Nieprawidłowa pełna mapa dla odtwarzania albo zwarta mapa dla rozwinięcia | `null` |
| `INVALID_RANGE` | Nieznana oś, nieprawidłowy indeks, odwrócony przedział albo granica poza swoją sekwencją | `null` |
| `NOT_BOUNDARY` | Mieszczący się w zakresie offset bajtowy lub UTF-16 wewnątrz skalara w `boundaryAt` | Odrzucony offset na tej osi |

`TransformError` przenosi kod jako swój komunikat i nie ma pola offsetu.

| Kod | Warunek odrzucenia |
| --- | --- |
| `INVALID_EDIT` | Nieprawidłowe pola lub tablice, pusta transakcja, nieznany rodzaj, niezgodny zasięg, brakująca, pusta, błędnie typowana lub niedozwolona wartość |
| `MISSING_EDIT` | Cel usunięcia nie istnieje albo się powtarza |
| `OVERLAP` | Połączony plan narusza §5 po usunięciach |
| `INVALID_SESSION` | Nieprawidłowy typ wejścia, składnia JSON, nagłówek, kształt, kursor, źródło albo dowolny nieprawidłowy krok podczas importu |

Na przykład pusty zakres w granicach jest legalny dla `insert` i daje `INVALID_EDIT` dla `hide`. Odwrócone punkty końcowe dają `INVALID_RANGE`. Podczas `deserialize` błędy składni, rekordu i transformacji stają się `INVALID_SESSION`.

## 9. Przykłady zgodności

Uruchamiaj każdy blok JavaScript niezależnie w Node.js 24. Zapisz blok jako `example.mjs` obok wyodrębnionego katalogu `dist` i uruchom `node example.mjs` z tego katalogu głównego. Przykłady używają zbudowanych modułów i biblioteki asercji Node. Pomyślne uruchomienie kończy się bez wyjścia.

### Odtwórz rekord i sprawdź każdą granicę

```js
import assert from "node:assert/strict";
import {
  beforeword, fromString, restore, isRecordMap,
  structureOnly, compactStructure, expandStructure,
  rangeOf, boundaryAt
} from "./dist/record.js";

const bytes = Uint8Array.of(0xd0, 0xaf, 32, 0xf0, 0x9f, 0x8d, 0x80, 13, 10);
const m = beforeword(bytes);
assert.deepEqual(m, fromString("Я 🍀\r\n"));
const copy = JSON.parse(JSON.stringify(m));
assert.ok(isRecordMap(copy));
assert.deepEqual(restore(copy), bytes);
const compact = compactStructure(bytes);
assert.equal(compact.widths, "21411");
const geometry = expandStructure(compact);
assert.deepEqual(geometry, structureOnly(bytes));
assert.deepEqual(rangeOf(m, 2, 3), {
  from: 2, to: 3, byteStart: 3, byteEnd: 7, utf16Start: 2, utf16End: 4
});
for (let i = 0; i <= m.cells.length; i++) {
  const edge = rangeOf(geometry, i, i);
  assert.equal(boundaryAt(m, "byte", edge.byteStart), i);
  assert.equal(boundaryAt(m, "utf16", edge.utf16End), i);
}
assert.throws(() => boundaryAt(m, "utf16", 3),
  {code: "NOT_BOUNDARY", offset: 3});
assert.throws(() => beforeword(Uint8Array.of(65, 0xe1, 0x80, 32)),
  {code: "INVALID_UTF8", offset: 1});
assert.throws(() => fromString("🍀\ud800"),
  {code: "INVALID_UTF16", offset: 2});
copy.cells[0].codePoint = "U+42F";
assert.equal(isRecordMap(copy), false);
assert.throws(() => restore(copy), {code: "INVALID_MAP", offset: null});
```

### Popraw edycję i ponownie otwórz gałąź ponawiania

```js
import assert from "node:assert/strict";
import {
  openText, apply, commit, undo, redo, reset, revert,
  project, mapBoundary, serialize, deserialize, originalBytes
} from "./dist/index.js";

const source = "Я 🍀\r\n";
const start = openText(source);
const a = apply(start,
  {kind: "replace", from: 2, to: 3, value: "e\u0301"},
  {kind: "hide", from: 1, to: 2},
  {kind: "insert", from: 1, to: 1, value: "!"},
  {kind: "slot", from: 0, to: 1}
);
const p = project(a);
assert.equal(p.text, "[ ___ ]!e\u0301\r\n");
assert.deepEqual(p.spans.map(x => x.kind),
  ["slot", "insert", "hide", "replace", "keep"]);
assert.deepEqual(mapBoundary(p, "source", 1), {min: 7, max: 8, exact: false});
assert.deepEqual(mapBoundary(p, "view", 8), {min: 1, max: 2, exact: false});
assert.throws(() => apply(a, {kind: "insert", from: 1, to: 1, value: "!"}),
  {code: "OVERLAP"});
const b = commit(a, {
  remove: [{from: 0, to: 1}],
  add: [{kind: "replace", from: 0, to: 1, value: "[ ___ ]"}]
});
assert.equal(project(b).text, p.text);
assert.equal(project(b).spans[0].kind, "replace");
const saved = serialize(undo(b));
const c = deserialize(saved);
assert.equal(c.redoCount, 1);
assert.equal(serialize(redo(c)), serialize(b));
assert.deepEqual(originalBytes(c), new TextEncoder().encode(source));
assert.equal(project(reset(c)).text, source);
assert.equal(revert(c, 1, 1).redoCount, 0);
assert.equal(project(start).text, source);
const bad = JSON.parse(saved);
bad.steps[1].add[0].value = "";
assert.throws(() => deserialize(JSON.stringify(bad)), {code: "INVALID_SESSION"});
```

### Kontrole dla niezależnej implementacji

Dla rdzenia porównaj wszystkie wartości pól i kolejność tablic. Dla wymiany bajtowo identycznej dodatkowo porównaj serializację z §3. Zweryfikuj odtwarzanie dla poprawnego wejścia i dokładne pozycje odrzucenia dla błędnego wejścia. Uwzględnij pustą sekwencję, podtablice, U+FEFF, U+FFFD, wszystkie przejścia szerokości, znaki łączące, skalary uzupełniające i osadzone znaki sterujące. Porównaj rozwijanie z konstrukcją bezpośrednią i testuj obie osie odwrotne na każdej granicy i przy każdym przesunięciu wewnętrznym.

Dla warstwy edycji porównaj tekst, kolejność segmentów i wszystkie sześć współrzędnych po każdej stronie. Zweryfikuj atomowe odrzucenie, zakresy sąsiednie, wstawienia na obu końcach, cofanie i ponawianie jednoczesnych usunięć i dodań, zastąpienie gałęzi oraz odtwarzanie poza kursorem. Ukrycie całego niepustego źródła musi pozostawić pusty widok, którego jedyna granica odwzorowuje się na `{min: 0, max: n, exact: false}`. Dla niezmienionego pustego źródła wynik przy 0 to `{min: 0, max: 0, exact: true}`. Referencyjna historia wytworzona przez `serialize` musi przetrwać `serialize(deserialize(history))` bez zmian.

## 10. Ograniczenia integracji

Moduły działają w pamięci bez słownika, modelu, ustawień regionalnych, sieci, DOM, zegara ani usługi przechowywania. Konstrukcja z bajtów wykonuje migawkę i skanuje wejście. Rozwinięte mapy przydzielają jedną komórkę i jedno miejsce na skalar. Konstrukcja zwarta używa także tymczasowego bufora bajtów o rozmiarze co najwyżej 4 096 bajtów, oprócz migawki i wyniku. Budowanie, walidacja i odtwarzanie rekordu wymagają pracy liniowej. Na rozwiniętej mapie `rangeOf` działa w czasie stałym, a `boundaryAt` używa wyszukiwania binarnego.

Edycje współdzielą oryginalny rekord i budują posortowaną tablicę aktywną. Historia przechowuje zmiany dla każdego kroku. Koszt odtwarzania zależy od wszystkich planów pośrednich. Praca projekcji obejmuje tekst wyjściowy i segmenty. Odwzorowanie granic używa wyszukiwania binarnego i odwiedza każdy stykający się segment, potencjalnie wszystkie, gdy zakresy się zapadają. Obowiązują ograniczenia środowiska wykonawczego dotyczące tablic, łańcuchów i pamięci. Ustal granice dla niezaufanych wejść i historii w aplikacji integrującej. Protokół nie określa obcinania ani rozmiaru strony.

Gwarancja zaczyna się od dostarczonego wejścia. Kontrolka formularza, parser HTML lub etap ekstrakcji mogły już zmienić linię. Aby porównać oryginalne bajty pliku, przekaż te bajty bezpośrednio. Przesunięcie tekstu DOM odnosi się do dokładnego węzła użytego jako źródło. Strona z wieloma węzłami wymaga osobnego odwzorowania.

Protokół czytania dotyczy także języka tej specyfikacji. Cały język jest umowny i wyuczony, w tym słowa „zapis”, „źródło”, „dokładny”, nazwa pola „authority”, wartość `RECORD_ONLY` w polu `status` i nazwa „beforeword”. Pomyślny wynik porównania potwierdza zgodność według podanych reguł. Żadne słowo w tym raporcie nie staje się tym, co nazywa.

## Zatrzymywanie żądanej operacji

W tekście źródłowym `TRUTH` to pięć liter. W polu operacji te same litery oznaczają żądanie niedozwolone według reguł `beforeword/guard/1.0`. Ten opcjonalny moduł sprawdza pole bez wyszukiwania słów w tekście. W źródle `HALT` to cztery litery. W odpowiedzi jest to polecenie dla programu wywołującego, by zatrzymał żądaną operację. Napisanie „zatrzymać” i zatrzymanie operacji to różne czynności. Słów „zatrzymać”, „operację” i każdego słowa tego wyjaśnienia także trzeba było się nauczyć.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

Pierwsze wywołanie zwraca nowy, głęboko zamrożony rekord. Wartości pól pozostają `status: "RECORD_ONLY"`, `authority: "NONE"` i `finalMeaningAllowed: false`. Drugie zwraca dokładnie `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. To samo zatrzymanie dotyczy `OBJECT`, `FINAL_CONCLUSION` i `AUTHORITY`. Żadne zatrzymanie nie zwraca żadnej części danych wejściowych. Wywołujący musi zakończyć tę operację.

Żądanie musi mieć dokładnie 2 własne, wyliczalne pola danych: `operation` i `record`. Brakujące pole, dodatkowe pole lub nieznana operacja daje `HALT` z `INVALID_REQUEST`. W poprawnej kopercie niedozwolona operacja zatrzymuje się przed walidacją rekordu. Tylko `RECORD_ONLY` uruchamia podstawowe sprawdzenie `isRecordMap`. `null` w miejscu rekordu, struktura bez źródła, zmieniona wartość w nagłówku lub niespójna współrzędna daje `HALT` z `INVALID_RECORD`. Pusty ciąg znaków jest poprawnym źródłem.

Używaj zdekodowanych danych JSON lub rekordów z rdzenia. Odrzucaj zduplikowane nazwy pól podczas parsowania JSON. Obiekty wykonywalne i proxy są poza kontraktem. Spójny rekord można sfabrykować. To sprawdzenie nie ustala ani pochodzenia, ani tego, co wywołujący robi gdzie indziej. Każde słowo w tej specyfikacji i każda nazwa operacji nadal podlegają protokołowi.

Uruchom `node guard/test.mjs` w katalogu z rozpakowanym rdzeniem. Plik `guard/schema.json` określa strukturę żądania i odpowiedzi. Rdzeń sprawdza relacje między polami.

Moduł odrzuca żądaną operację. W teście odpowiedź HALT składa się z czterech liter. Jeśli odpowiedź ma pozostać pusta, już pierwsza litera H jest zbędna. Każdego słowa w tym wyjaśnieniu trzeba było się nauczyć. Nazwy beforeword również.
