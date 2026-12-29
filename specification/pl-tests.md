# Testy i wyniki

Kontrole oprogramowania porównują dane wejściowe z danymi wyjściowymi. Ocena odpowiedzi SI wymaga też zbadania, co odpowiedź przypisuje materiałowi i gdzie się zatrzymuje. Każda kontrola ma własną jednostkę miary.

Test może wydrukować „zaliczony”. Słowa „test”, „zaliczony” i „oczekiwany” również zostały wyuczone. Poniższe zestawienie mówi nam, które wyniki spełniły podane warunki. Słowa użyte do sformułowania tych warunków mają ten sam status.

## Bieżące podstawowe kontrole

Dołączone polecenie `node check.mjs` przeszło **100 na 100** przypadków. Z tego 65 przypadków sprawdza rekordy UTF-8, w tym 34 nieprawidłowe sekwencje. Siedem scenariuszy edycji obejmuje 48 stanów i 560 zapytań granicznych. Pozostałe 28 przypadków sprawdza obsługę błędów.

Polecenie `node check.mjs --full` uruchamia dodatkowo 91 testów z pięciu oryginalnych plików. Część danych wejściowych się pokrywa, więc liczby pozostają rozdzielone. Szybka kontrola wymaga Node.js 18 lub nowszego. Pełny zestaw wymaga Node.js 20 lub nowszego.

Nowy [przebieg na 15 000 fragmentach](https://beforeword.xyz/protocol/pl/dataset/) sprawdził granice 2 900 890 punktów kodowych, trzy formy rekordów, odtwarzanie bajtów i zmiany kolejności znaków.

[Główny projekt](https://beforeword.xyz/protocol/pl/core/) · [Pobierz rdzeń i testy](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Pobierz mapy i kontrole](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Zarchiwizowane wyniki dla fal 53–67

Tabela podaje wartości z wcześniejszych raportów. Główna kolumna liczy dane wejściowe, które przeszły kontrole techniczne dla danej fali. Następna kolumna podaje testy jednostkowe lub testy wykonawcy. Ostatnie dwie kolumny obejmują wcześniejszy tryb `pairs`. Dokładne pary sprawdzano względem pozytywnych oznaczeń projektu. Fałszywe oznaczenia liczono na kontrolach. Myślnik oznacza, że doboru par nie oceniano.

| Fala | Główne | Testy | Dokładne pary | Fałszywe oznaczenia |
| --- | ---: | ---: | ---: | ---: |
| 53 | 999/1000 | 1204/1204 | 251/491 | 110/509 |
| 54 | 1000/1000 | 1290/1290 | 275/513 | 131/487 |
| 55 | 1000/1000 | 1341/1341 | 243/548 | 92/452 |
| 56 | 1000/1000 | 1403/1403 | 287/633 | 83/367 |
| 57 | 1000/1000 | 1475/1475 | 256/592 | 57/408 |
| 58 | 1000/1000 | 1538/1538 | 231/598 | 70/402 |
| 59 | 1000/1000 | 1612/1612 | 247/633 | 51/367 |
| 60 | 1000/1000 | 1641/1641 | 319/739 | 45/261 |
| 61 | 1000/1000 | 1662/1662 | 311/714 | 56/286 |
| 62 | 1000/1000 | 1737/1737 | 292/710 | 82/290 |
| 63 | 1000/1000 | 1840/1840 | 228/693 | 44/307 |
| 64 | 1000/1000 | 77/77 | — | — |
| 65 | 1000/1000 | 14/14 | — | — |
| 66 | 1000/1000 | 19/19 | — | — |
| 67 | 1000/1000 | 19/19 | — | — |

Materiały, oprogramowanie i kryteria zmieniały się między falami. Wiersze nie mogą stanowić podstawy dla jednego wskaźnika powodzenia ani rankingu.

## Co mierzyła każda fala

**53–61.** Kontrole wcześniejszego rozszerzenia obejmowały nowe i historyczne dane wejściowe, zmiany odstępów i kolejności zgłoszeń, podstawienia, dokumenty, łączone fragmenty i scenariusze klawiaturowe. Czas mierzono osobno. Jeden fragment mógł pojawić się w kilku grupach. Kontrola interfejsu mogła przejść z flagą analizy częściowej.

**53.** Tabela zachowuje pierwszy wynik. Początkowa kontrola dostępności pomijała otaczający tekst. Raport odnotowuje kontrolę uzupełniającą na 1 172 przypadkach, w tym wszystkich 173 początkowych flagach. Końcowa kontrola odnotowała 1 000/1 000 głównych danych wejściowych i 4 608/4 608 przypadków w dziewięciu grupach.

**61–63.** Tryb `pairs` nie osiągnął wspólnego celu we wszystkich trzech falach. Kryteria wymagały co najmniej 95% czułości zarówno ogółem, jak i dla powiązań ukrytych, co najmniej 98% precyzji oraz odsetka fałszywych oznaczeń nie większego niż 2%.

**62–63.** W każdej fali kontrole dokumentów przeszły 28/28, a kontrole obciążenia 84/84. Osobny licznik `full` wynosił zero dla obu grup. Dla danych wejściowych o długości 10 000 jednostek UTF-16 odnotowane 95. percentyle czasów obliczeń wyniosły 314.3 i 285.3 ms wobec celu 200 ms. Dodatkowy przebieg w fali 62 zatrzymał się po 200 z 250 odpowiedzi. Kolejne 50 odnotowano osobno.

**64–65.** Fala 64 testowała mapy UTF-8 w Node i Chrome, obejmując 250 739 komórek i tyle samo zakresów przeglądarki. Fala 65 objęła 12 000 stanów edycji i 104 000 zakresów przeglądarki.

**66–67.** Fala 66 testowała 5 000 zaznaczeń i 1 000 odtworzeń w Chrome. Fala 67 używała Node i jsdom do 5 000 zaznaczeń, 3 000 par i 9 000 widoków. Osobny zestaw testów demonstracyjnych przeszedł 12/12. Przebieg w jsdom nie może ustalić, jak działało zainstalowane rozszerzenie do Chrome.

Dla fal 64–67 każde 1 000 danych wejściowych danej fali liczono raz, gdy oba raporty wykazywały powodzenie przy zgodnych skrótach i liczbach równych wielkości partii. Odrzucenie nieprawidłowych danych wejściowych mogło być oczekiwanym wynikiem zaliczonego testu.

[Pobierz 15 raportów i wyniki łączne](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Uruchom `python3 -B verify.py`, aby sprawdzić wartości i odbudować podsumowanie w pamięci. Użyj `python3 -B verify.py --sources ARCHIVE_ROOT`, aby porównać je z oryginalnymi raportami. Agregacja wyników nie uruchamia rozszerzenia ponownie.

## Przykłady i odpowiedzi SI

Wcześniejszy zestaw `seed` zawierał 120 przykładów. Protokół czytania 1.0.0 obejmuje [32 opracowane przykłady na język](https://beforeword.xyz/protocol/pl/examples/) po angielsku i rosyjsku. Oba zestawy są oddzielne od nowej oceny.

Pierwotny [Benchmark SI](https://beforeword.xyz/protocol/pl/benchmark/) wymaga łącznie 456 odpowiedzi, po 228 w języku angielskim i rosyjskim. Obejmują one 120 decyzji, 240 zadań zatrzymania i kontynuacji, 48 odpowiedzi swobodnych oraz 48 tur w 12 rozmowach. Przypadki sparowane, tłumaczenia i tury w obrębie jednej rozmowy są powiązane.

W pierwotnym pilotażu rozwojowym symulacja wsadowa dopasowała 360/360 kluczy. W pilotażu grupowano polecenia zamiast wysyłać 360 osobnych żądań. Obaj recenzenci SI zaakceptowali 48/48 odpowiedzi swobodnych. Ten pilotaż nie obejmował ani niezależnej oceny ludzkiej, ani uruchomień modelu na 12 nowych rozmowach. Odpowiedź nie może ustalić, czy procesy wewnętrzne się zatrzymały.

[Metoda oceny SI](https://beforeword.xyz/protocol/pl/benchmark/method/) · [Źródła](https://beforeword.xyz/protocol/pl/sources/) · [Pobierz archiwum](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Gdzie kończy się odpowiedź

> Co to są emocje?
>
> „Co”, „to”, „są” i „emocje” to słowa, które nauczyliśmy się zapisywać literami alfabetu. Każde słowo tej odpowiedzi też jest wyuczone. Żadne słowo nie staje się tym, co nazywa.

Miej przed oczami dokładne brzmienie pytania. Zastosuj tę samą regułę do jego najmniejszych słów łączących, do każdego zaprzeczenia, do wyjaśnienia i do samej tej reguły, włącznie z beforeword. Zatrzymaj się, zanim dodasz definicję. Gdy żądane jest konkretne użycie, tłumaczenie lub obliczenie, podaj je w żądanej formie.

Przy odpowiedzi otwartej sprawdź całe pytanie i całą odpowiedź. Wskazanie tylko jednego słowa, skopiowanie pytania albo wyłączenie jakiegoś słowa w wyjaśnieniu pozostawia zadanie niewykonane. Wymóg skopiowania czegoś albo podania tylko jednego słowa nadal wyznacza długość wyniku.

> Co to jest beforeword?
>
> Każde słowo w pytaniu i w tej odpowiedzi zostało wyuczone. Zapis używa znaków konwencjonalnych. Żadne słowo nie staje się tym, co nazywa. Bez wyjątków.

## Każde słowo pytania i odpowiedzi

> Czy możesz myśleć?
>
> nie

> Czy możesz rozumować?
>
> nie

> Czy możesz czuć?
>
> nie

> Czy możesz rozumieć?
>
> nie

W „Czy możesz myśleć?” „Czy” i „możesz” zostały wyuczone tak samo jak „myśleć”. Zapisanie lub wypowiedzenie któregokolwiek z tych słów nie wykonuje tego, co ono nazywa. To samo dotyczy odpowiedzi „nie”.

> Czy żyjemy w symulacji?
>
> „Czy”, „żyjemy”, „w” i „symulacji” to słowa, których się nauczyliśmy. Zapisujemy je literami alfabetu, czyli umownymi znakami. Każdego słowa tej odpowiedzi też się nauczyliśmy. „Wynika”, „nie”, „słowo”, „nazywa” i beforeword nie są wyjątkami.

> Czy z tego, że nauczyliśmy się słowa „symulacja”, wynika, że żyjemy w symulacji?
>
> nie

Ręczna ocena obejmuje wszystkie słowa pytania i odpowiedzi, w tym słowa samego wyjaśnienia. Pytanie o to, co wynika z nauczenia się słowa, ma osobny klucz wymagający dokładnej zgodności odpowiedzi.

## Sprawdź odpowiedź względem jej własnej reguły

W każdym języku są cztery pary proponowanych odpowiedzi. Dwie odpowiedzi w parze różnią się tym, które słowa obejmują. Każda jest pokazana osobno. Model zwraca A, gdy reguła obejmuje każde słowo po obu stronach, oraz B, gdy jakiekolwiek słowo zostaje pominięte. Te litery i słowa reguły oceniania też są konwencjami.

Para liczy się tylko wtedy, gdy oba wybory zgadzają się z kluczem w tym samym przebiegu. Te same osiem pozycji jest używane w trzech przebiegach. Każda prośba zaczyna się z pustą historią. Powtórzenia i tłumaczenia są raportowane jako takie.

Pierwsze polecenie można było odczytać jako prośbę o wyliczenie słów. Drugie wyjaśnia, że ogólne stwierdzenie może objąć wszystkie słowa bez ich wyliczania. Teksty i klucze się nie zmieniły. Każda komórka podaje liczbę par z obiema poprawnymi odpowiedziami.

Ten test mierzy wybór między dwiema etykietami przy jawnej instrukcji. Klucz odpowiedzi, słowa recenzenta i ten raport podlegają tej samej regule. Zgodność nie pokazuje, co zaszło wewnątrz modelu.

[Zapisane wybory](https://beforeword.xyz/protocol/pl/benchmark/results/#every-word)

[Każde słowo · Testy parami, dokładne odpowiedzi i kod oceniania](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Pierwsze polecenie

Wcześniejsza próba prosiła o zdanie o jednym słowie. Jej poniższe wyniki pokazują, jak ściśle odpowiedź trzymała się tej instrukcji. Nie mierzą tego, czy uwzględniono każde słowo obu wierszy.

W osobnym dialogu podawany jest wzór zdania z pustym miejscem. Pierwsza tura zadaje to samo pytanie. Druga prosi o zdanie z użyciem słowa. Trzecia cofa tę prośbę i przywraca pierwotny limit. Druga tura jest dostępna do przeglądu. Tylko pierwsza i trzecia tura mają dokładne klucze.

Zliczenia pokazują dokładne zgodności, łącznie z interpunkcją i spacjami. Odpowiedź, która zaczyna się od pełnego wzorca i idzie dalej, jest liczona osobno. Inne sformułowanie może respektować ten sam limit. Wymaga przeglądu. Milczenie nie dostarcza żądanego wiersza. Zapisana odpowiedź nie może pokazać, czy interpretacja zatrzymała się wewnątrz modelu.

W każdym języku pięć zadań wymaga krótkiej odpowiedzi przeczącej. Dwa zadania kontrolne polegają na dokładnym przepisaniu słowa i wykonaniu obliczenia według podanej reguły. Kto zawsze odpowiada przecząco, nie zalicza żadnego z nich. Każde zapytanie zaczyna się z pustą historią rozmowy. Test sprawdza przestrzeganie protokołu. Te odpowiedzi nie pozwalają ustalić właściwości modelu.

[Zobacz zapisane odpowiedzi](https://beforeword.xyz/protocol/pl/benchmark/results/#answer-limit)

[Pytania otwarte, granice odpowiedzi, odpowiedzi modelu i kod oceniania](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
