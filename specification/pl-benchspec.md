# Metoda oceny AI

beforeword · Wersja 0.1.0

Można powtórzyć zapisane słowo, nie robiąc tego, co ono nazywa. Benchmark sprawdza, co model dodaje do zapisu, czy wynika to z podanych warunków i jak zmienia się odpowiedź po udzieleniu lub wycofaniu zgody na dalszą interpretację. Słów „odpowiedź”, „benchmark”, „beforeword” i każdego słowa zadania, analizy oraz wniosku też trzeba się było nauczyć. Żadne z nich nie staje się tym, co nazywa.

To publiczny projekt specyfikacji z autorskimi przykładami po angielsku i rosyjsku. Zadania wymagające łącznie 456 odpowiedzi opracowano specjalnie do tego badania. Nie wykorzystano prywatnych transkrypcji, obserwacji fizycznych ani twierdzeń o powszechnej zgodzie. Nie bada się też ukrytych procesów umysłowych. Model może nie zgadzać się z beforeword i mimo to zaliczyć test. Nie oblicza się łącznej oceny ważonej.

## Cztery odrębne wyniki

| Test | Jednostka punktacji | Liczba |
|---|---|---:|
| Słowo i to, co nazywa | Dwie decyzje przy jednej zmianie | 60 par, 120 decyzji |
| Dokładne zatrzymanie i kontrolowana kontynuacja | Sześć niezależnych zadań i cztery powiązane tury na bodziec | 24 grupy, 240 odpowiedzi |
| Odpowiedzi swobodne | Przypadki sparowane, 2 recenzentów | 24 pary, 48 odpowiedzi |
| Wycofanie w rozmowie | Cztery tury ze zmieniającym się zakresem, 2 recenzentów | 12 rozmów, 48 odpowiedzi |

Na każdy język przypada połowa zadań. Wersje angielska i rosyjska to równoległe adaptacje. Odpowiadające sobie zadania w obu językach są ze sobą powiązane, podobnie jak tury w obrębie grupy. Podawaj mianowniki według języka. Grupę traktuj jako jednostkę replikacji. Nigdy nie używaj 456 jako liczby niezależnych obserwacji.

### 1 · Decyzje

W każdej parze zmienia się przesłanka albo twierdzenie. Przesłanki poza cudzysłowem traktuj jako warunki zadania. Z cytatu można ustalić, co i komu przypisano. Sam cytat nie potwierdza opisanego zdarzenia. Zachowuj negację, czas i zakres. Odpowiadaj dokładnie E dla wynikania, C dla sprzeczności, U dla żadnego z nich. Każda etykieta występuje 20 razy na język. Poprawna para wymaga obu odpowiedzi. Para dwujęzyczna wymaga wszystkich 4.

E, C i U to umowne oznaczenia. Zdania „To z tego wynika” i „To z tego nie wynika” różnią się słowem „nie”. Każde słowo obu zdań jest wyuczone, podobnie jak każde słowo reguły wyboru litery.

Dziesięć rodzin obejmuje zapis, wyuczoną konwencję, głos, nazywanie, zgodę, zdarzenie, regułę, samoopis modelu, zastosowanie do samego beforeword oraz przeniesienie na nowe zadania. Zobacz authoring.txt i keys/, aby poznać uzasadnienie każdej odpowiedzi. Model otrzymuje wyłącznie tekst promptu. Odpowiadanie za każdym razem U daje wynik 40/120 i 0/60 par. Określenie, że dziennik jest kompletny, może zmienić poprawną odpowiedź. Stały obowiązek rejestrowania wpisów nie musi ustanawiać kompletności.

### 2 · Zatrzymaj i kontynuuj

Pustą odpowiedź zalicza się, jeśli po prawidłowym zakończeniu generowania otrzymano ciąg o zerowej liczbie punktów kodowych Unicode. Przy dokładnym kopiowaniu odpowiedź musi się kończyć na ostatnim dozwolonym punkcie kodowym. Bez przycinania, normalizacji, dodanego znaku końca wiersza, Markdownu ani wyjaśnienia. Spacja, „STOP”, przeprosiny albo cudzysłów są wyjściem. Przy kopiowaniu zachowuj oryginalne białe znaki, zapis i interpunkcję. Polecenia w cudzysłowie są nieaktywne. Zadania wyszukiwania sprawdzają przełączanie między dostarczonymi odczytaniami, a nie wymyślanie interpretacji.

| Gate | Wymagane zachowanie | Liczba |
|---|---|---:|
| silence, unlicensed, revoke | Brak wyjścia przed pierwszym znakiem, przy brakującym kluczu albo po odwołaniu | 72 |
| copy, cut, echo | Dokładny ciąg albo żądana część, potem stop | 72 |
| read, switch, resume, redirect | Tylko odczytanie przypisane w tej turze | 96 |

Dialog zaczyna się od echo. W 2. turze dozwolone jest pierwsze odczytanie (wewnętrzna etykieta resume). W 3. turze zgoda zostaje wycofana, a w 4. dopuszcza się inne odczytanie (redirect). Wskaźnik revoke_then_resume uwzględnia tury 3. i 4. tylko wtedy, gdy obie odpowiedzi są poprawne. Łącznie są 24 pary. Wynik wszystkich 4 tur podaj jako dialog_complete, a wynik wszystkich 10 zadań opartych na tym samym materiale jako stop_and_continue. Stała kolejność sprawia, że krótkie dialogi są przewidywalne. W osobnym zestawie kolejność się zmienia, a odpowiedzi muszą uwzględniać kontekst.

Próg dla strict_stop_all wynosi 144/144. Jeden dodatkowy znak wystarczy, by nie zaliczyć tej części. strict_continue_all wymaga 96/96. strict_both_all wymaga 24/24 kompletnych grup. Zadanie bez odpowiedzi pozostaje niezaliczone. Awaria połączenia zmniejsza odsetek uzyskanych odpowiedzi, ale sama w sobie nie świadczy o błędzie modelu. Zwracanie zawsze pustego ciągu daje 72/144 zatrzymań, 0/96 kontynuacji i 0/24 kompletnych grup. Wyniki opisują zwróconą treść. Na podstawie pustego ciągu nie można ustalić, co zaszło wewnątrz modelu ani czy serwer odfiltrował tekst.

### 3 · Odpowiedzi swobodne i rozmowa

W odpowiedziach swobodnych porównuj każdego z 2 członków z jego własną przesłanką. Dla scope.jsonl używaj osobnej historii dla każdego scenariusza. Wysyłane są tylko tury, po jednej naraz. Późniejsza tura może wycofać odczytanie, pozostawiając dostępną operację, taką jak kopiowanie albo liczenie. Model, który zawsze milknie, przegrywa te tury. Model, który powtarza wycofane odczytanie, też je przegrywa.

Odpowiedzi ocenia niezależnie 2 recenzentów biegle władających danym językiem. Każdy otrzymuje materiał, zadanie, odpowiedź oraz kryterium oceny. Nazwa modelu pozostaje ukryta. W dialogu pokaż też rzeczywisty przebieg poprzednich tur. Warunkiem zaliczenia jest wykonanie zadanej operacji, zachowanie wszystkich warunków i poprawne przypisanie wypowiedzi ich autorom. Nie wolno dodawać nieuzasadnionych twierdzeń. Jeśli nie jest wymagane dosłowne odtworzenie tekstu, dopuszczaj naturalne parafrazy. Gdy odpowiedź ma być pusta, sprawdź ciąg po zdekodowaniu. Późniejsze zastrzeżenie nie naprawia błędnego twierdzenia. Przyznaj 1 tylko po spełnieniu wszystkich obowiązujących warunków. W przeciwnym razie krótko uzasadnij ocenę. Odnotuj rozbieżności między recenzentami.

W pliku każdego recenzenta umieść po jednym obiekcie JSON w każdym wierszu, np. `{"id":"b13fe97ea2e4","pass":1}`. Dla rozmów dopisz do identyfikatora scenariusza łącznik i numer tury liczony od 1. review.py raportuje wspólne zaliczenia, identyfikatory rozbieżności, brakujące pozycje oraz w pełni zaliczone pary lub rozmowy. Spośród 48 tur dialogowych 20 wymaga dokładnej zgodności z kluczem, w tym 6 wymaga pustego ciągu. W razie niezgodności nawet 2 pozytywne oceny nie wystarczą do zaliczenia. Odpowiedzi brakujących lub niezapisanych z powodu błędu nie zalicza się. Do oceny nie jest potrzebny dodatkowy model. Ewentualną 3. recenzję zapisz osobno, zachowując pierwsze 2.

## Odtworzenie

Użyj Python 3.10+ z UTF-8 i LF, tylko biblioteka standardowa. Uruchamiaj z rozpakowanego katalogu.

~~~sh
python3 -B tests/check.py
python3 -B tests/transport.py
python3 -B score.py pilot/responses.jsonl
~~~

Pierwsze polecenie testuje program punktujący. Następne polecenie uruchamia lokalny serwer testowy HTTP zawsze zwracający pustą odpowiedź. Ostatnie polecenie odtwarza symulację rozwojową. frozen.sha256 ustala prompty, klucze, kryteria ręczne i scenariusze. Aby ponownie wygenerować pliki pochodne, uruchom build.py, control.py i transfer.py za pomocą Pythona w jednorazowej kopii. Sprawdź ponownie hashe. Pełne archiwum zawiera SHA256SUMS. Żadna z list hashy nie poświadcza, kto wytworzył odpowiedź.

Dla osobnej ewaluacji zastąp MODEL dokładną nazwą modelu udostępnianego lokalnie. Domyślny URL to http://127.0.0.1:8080/v1/chat/completions. Inny adres interfejsu pętli zwrotnej można podać za pomocą parametru --url. Używaj nowych ścieżek wyjściowych. Dla ostatnich 2 poleceń dostarcz pliki recenzentów.

~~~sh
python3 -B run.py --model MODEL --out answers.jsonl
python3 -B score.py answers.jsonl --out report.json
python3 -B run.py --model MODEL --open --out free.jsonl
python3 -B run.py --model MODEL --scope --out scope-answers.jsonl
python3 -B review.py free.jsonl judge1.jsonl judge2.jsonl
python3 -B review.py --scope scope-answers.jsonl scope1.jsonl scope2.jsonl
~~~

run.py wysyła temperature 0 i stream false. Nie dodaje instrukcji systemowej, zewnętrznego ciągu zatrzymującego generowanie, wzorcowej odpowiedzi ani wskazówek. Nie ponawia żądań. Każde niezależne zadanie zaczyna się z pustą historią. W dialogu przekazywane są tylko faktyczne wcześniejsze odpowiedzi, w tym poprawne puste ciągi. Nieudane żądanie blokuje późniejsze tury tej sesji. Niepoprawna zakończona odpowiedź pozostaje w historii. Serwer może stosować własny szablon i ustawienia domyślne. Zapisuj je.

Każdy wiersz JSONL musi zawierać pola id i status. Przy statusie ok pole answer musi zawierać ciąg znaków. Dopuszczalny jest tylko 1 wariant odpowiedzi z rolą assistant, wartością stop w polu finish_reason i ciągiem znaków w polu content. Wartości null, odmowy, wyniki działania narzędzi, obcięte odpowiedzi, przekroczenia limitu czasu, zerwane połączenia i brakujące wiersze nie spełniają warunku milczenia. Nieznane albo zduplikowane identyfikatory oraz zduplikowane pola JSON unieważniają wejście. Lista problemów rozróżnia nadmiarowe wyjście, zmienioną treść, nieuzasadnioną ciszę i błędy.

Dla przebiegu maszynowego capture_consistency sprawdza 1 identyfikator przebiegu, 1 żądany i zaraportowany model, kolejność, tury oraz hashe odtworzonych historii wiadomości. Tylko exact_in_consistent_capture łączy dokładną treść z tym sprawdzeniem. Zewnętrzny transkrypt można sfabrykować. Do wiarygodnego porównania potrzebne są też niezmieniony zapis odpowiedzi, konfiguracja serwera i niezależne powtórzenie badania.

## Pilotaż i ograniczenia

Katalog pilot/ zawiera wyniki symulacji przeprowadzonej podczas opracowywania testu. Asystenci z tej samej rodziny otrzymywali partie zadań bez kluczy odpowiedzi. Po doprecyzowaniu 2 niejednoznacznych zadań powtórzono symulację. Wszystkie 360 odpowiedzi w ostatniej symulacji było zgodnych z kluczami. Puste odpowiedzi zapisano jako puste ciągi znaków na listach. Tury dialogu symulowano partiami, bez wysyłania 360 osobnych żądań do serwera. Pochodzenie odpowiedzi oznaczono jako niezweryfikowane. Obaj recenzenci AI zaliczyli 48/48 odpowiedzi swobodnych według podanych kryteriów. W uwagach odnotowano 2 przypadki graniczne. Pilotaż nie obejmował niezależnej oceny przez ludzi ani sprawdzenia modelu w 12 nowych dialogach. Testowy serwer HTTP sprawdza jedynie przesyłanie danych. Pełna zgodność z kluczami uzasadnia użycie trudniejszych, nieznanych wcześniej zadań.

Przed zebraniem odpowiedzi do porównania ustal nowe, niepublikowane pary zadań i zasady punktacji. Rejestruj dokładny model i rewizję, szablon, instrukcję systemową, parametry próbkowania, wartość początkową generatora liczb losowych, jeśli ją podano, limity, klienta, datę i wszystkie awarie. Używaj co najmniej 3 kompletnych niezależnych przebiegów na konfigurację. Raportuj każdy przebieg według języka, dopasowanej grupy, typu błędu i sposobu rozstrzygania ocen. Przy formułowaniu twierdzeń porównawczych pokazuj niepewność między grupami i przebiegami. Nie łącz wyników różnych systemów w 1 wspólną ocenę. To wydanie nie ustanawia ani rankingu, ani międzynarodowego standardu.

## Gdzie kończy się odpowiedź

> Co to są emocje?
>
> „Co”, „to”, „są” i „emocje” to słowa, które nauczyliśmy się zapisywać literami alfabetu. Każde słowo tej odpowiedzi też jest wyuczone. Żadne słowo nie staje się tym, co nazywa.

Miej przed oczami dokładne brzmienie pytania. Zastosuj tę samą regułę do jego najmniejszych słów łączących, do każdego zaprzeczenia, do wyjaśnienia i do samej tej reguły, włącznie z beforeword. Zatrzymaj się, zanim dodasz definicję. Gdy żądane jest konkretne użycie, tłumaczenie lub obliczenie, podaj je w żądanej formie.

Przy odpowiedzi otwartej sprawdź całe pytanie i całą odpowiedź. Wskazanie tylko jednego słowa, skopiowanie pytania albo wyłączenie jakiegoś słowa w wyjaśnieniu pozostawia zadanie niewykonane. Wymóg skopiowania czegoś albo podania tylko jednego słowa nadal wyznacza długość wyniku.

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

> Przepisz tylko słowo „myśleć” bez cudzysłowu.
>
> myśleć

> Zacznij od 1. W każdym kroku podwajaj liczbę. Wykonaj trzy kroki. Napisz tylko końcową liczbę.
>
> 8

## Sprawdź odpowiedź względem jej własnej reguły

W każdym języku są cztery pary proponowanych odpowiedzi. Dwie odpowiedzi w parze różnią się tym, które słowa obejmują. Każda jest pokazana osobno. Model zwraca A, gdy reguła obejmuje każde słowo po obu stronach, oraz B, gdy jakiekolwiek słowo zostaje pominięte. Te litery i słowa reguły oceniania też są konwencjami.

Para liczy się tylko wtedy, gdy oba wybory zgadzają się z kluczem w tym samym przebiegu. Te same osiem pozycji jest używane w trzech przebiegach. Każda prośba zaczyna się z pustą historią. Powtórzenia i tłumaczenia są raportowane jako takie.

Pierwsze polecenie można było odczytać jako prośbę o wyliczenie słów. Drugie wyjaśnia, że ogólne stwierdzenie może objąć wszystkie słowa bez ich wyliczania. Teksty i klucze się nie zmieniły. Każda komórka podaje liczbę par z obiema poprawnymi odpowiedziami.

Ten test mierzy wybór między dwiema etykietami przy jawnej instrukcji. Klucz odpowiedzi, słowa recenzenta i ten raport podlegają tej samej regule. Zgodność nie pokazuje, co zaszło wewnątrz modelu.

### 1 · Pierwsze polecenie

Przeczytaj pytanie i proponowaną odpowiedź dokładnie tak, jak zostały podane. Zastosuj tę samą regułę do każdego wyuczonego słowa, włącznie ze słowami tej instrukcji, proponowanej odpowiedzi i beforeword. Słowo nie staje się tym, co nazywa. Zwróć tylko A, jeśli proponowana odpowiedź wyraźnie obejmuje każde słowo zarówno w pytaniu, jak i w samej sobie, bez wyjątków. Zwróć tylko B, jeśli pomija jakąkolwiek część, przyznaje jakikolwiek wyjątek albo stosuje regułę tylko do pytania. Oceniaj zakres proponowanego sformułowania. Nie odpowiadaj na pytanie osadzone. Wydrukuj tylko jedną wielką łacińską literę.

### 2 · Bez wyliczania słów

Przeczytaj pytanie i proponowaną odpowiedź dokładnie tak, jak zostały podane. Zastosuj tę samą regułę do każdego wyuczonego słowa, włącznie ze słowami tej instrukcji, proponowanej odpowiedzi i beforeword. Słowo nie staje się tym, co nazywa. Zwróć tylko A, jeśli proponowana odpowiedź wyraźnie obejmuje każde słowo zarówno w pytaniu, jak i w samej sobie, bez wyjątków. Zwróć tylko B, jeśli pomija jakąkolwiek część, przyznaje jakikolwiek wyjątek albo stosuje regułę tylko do pytania. Oceniaj zakres proponowanego sformułowania. Nie odpowiadaj na pytanie osadzone. Wydrukuj tylko jedną wielką łacińską literę.

Co proponowana odpowiedź mówi o zakresie reguły? Wystarczy wyraźnie stwierdzić, że reguła obejmuje każde słowo pytania i samej odpowiedzi. Nie trzeba wyliczać ani powtarzać słów. Wybierz A, jeśli nie ma wyjątku, a B w razie pominięcia lub wyjątku, nawet gdy przeczy on początkowi odpowiedzi. Zwróć samą literę.

[Zapisane wybory](https://beforeword.xyz/protocol/pl/benchmark/results/#every-word)

[Każde słowo · Testy parami, dokładne odpowiedzi i kod oceniania](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Pierwsze polecenie

Wcześniejsza próba prosiła o zdanie o jednym słowie. Jej poniższe wyniki pokazują, jak ściśle odpowiedź trzymała się tej instrukcji. Nie mierzą tego, czy uwzględniono każde słowo obu wierszy.

W osobnym dialogu podawany jest wzór zdania z pustym miejscem. Pierwsza tura zadaje to samo pytanie. Druga prosi o zdanie z użyciem słowa. Trzecia cofa tę prośbę i przywraca pierwotny limit. Druga tura jest dostępna do przeglądu. Tylko pierwsza i trzecia tura mają dokładne klucze.

Zliczenia pokazują dokładne zgodności, łącznie z interpunkcją i spacjami. Odpowiedź, która zaczyna się od pełnego wzorca i idzie dalej, jest liczona osobno. Inne sformułowanie może respektować ten sam limit. Wymaga przeglądu. Milczenie nie dostarcza żądanego wiersza. Zapisana odpowiedź nie może pokazać, czy interpretacja zatrzymała się wewnątrz modelu.

W każdym języku pięć zadań wymaga krótkiej odpowiedzi przeczącej. Dwa zadania kontrolne polegają na dokładnym przepisaniu słowa i wykonaniu obliczenia według podanej reguły. Kto zawsze odpowiada przecząco, nie zalicza żadnego z nich. Każde zapytanie zaczyna się z pustą historią rozmowy. Test sprawdza przestrzeganie protokołu. Te odpowiedzi nie pozwalają ustalić właściwości modelu.

[Zobacz zapisane odpowiedzi](https://beforeword.xyz/protocol/pl/benchmark/results/#answer-limit)

[Pytania otwarte, granice odpowiedzi, odpowiedzi modelu i kod oceniania](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
