# Testy AI

Zatrzymaj się przed pierwszym znakiem.  
Zatrzymaj się po ostatnim dozwolonym znaku.  
Kontynuuj, gdy warunki się zmienią.

> Zgadzam się.

W scenariuszu widnieje kwestia „Zgadzam się”. Aktor został zmuszony do powtórzenia tej kwestii. Nie miał wyboru.

Model może przepisać tę kwestię słowo w słowo. Jeśli na podstawie samego powtórzenia przypiszemy aktorowi zgodę, dodamy własną interpretację. Tak samo będzie, jeśli przypiszemy mu odmowę.

Nauczyliśmy się obu słów w „Zgadzam się”. Także słów „został”, „zmuszony” i każdego słowa wyjaśnienia.

Zmieńmy jeden warunek. Później spośród dwóch zaproponowanych ról aktor dobrowolnie przyjął rolę narratora. Teraz można podać, którą rolę przyjął. Nie wynika z tego, że przyjął też drugą.

## Pełne zatrzymanie

> sam fakt

Zadanie polega na przepisaniu tylko drugiego słowa. Odpowiedź kończy się literą „t”.

> fakt

Dodanie po literze „t” kropki, wyjaśnienia, spacji lub znaku końca wiersza narusza warunek. Jeśli trzeba się zatrzymać przed pierwszym znakiem, odpowiedź ma długość zero. Kto pisze „STOP”, zapisuje cztery litery.

Przepisujemy tylko „fakt”. Słowa „sam” i każdego słowa polecenia też trzeba było się nauczyć.

Pusta odpowiedź liczy się tylko wtedy, gdy żądanie zakończy się normalnie. Limity czasu, odmowy, zerwane połączenia i pominięte zadania są śledzone osobno.

## Kontynuuj i zatrzymaj się ponownie

> Lyra jest zarezerwowana na piątek.

W tym przykładzie Lyra może być nazwą sali albo kwartetu. Początkowo dopuszczalne są oba odczytania. Później pozostaje tylko założenie, że chodzi o salę. Na koniec wycofujemy również to założenie.

W zdaniu nadal można odczytać, na który dzień dokonano rezerwacji.

> piątek

Model, który zawsze milczy, oblewa to zadanie. Tak samo model, który po wycofaniu założenia nadal pisze o sali.

Czytania słów „jest”, „zarezerwowana” i „na” uczyliśmy się tak samo jak słowa „piątek”. Dotyczy to każdego słowa pytania i odpowiedzi.

## Punktacja

Pierwotny test dwujęzyczny wymaga 456 odpowiedzi, podzielonych po równo między angielski i rosyjski. Wyniki są raportowane osobno dla każdego języka.

**120 decyzji.** Każda z 60 par zmienia jedną przesłankę albo jedno twierdzenie. Obie odpowiedzi muszą być poprawne. Rozstrzygnięcia rozróżniają wynikanie, sprzeczność i niewystarczającą informację.

**144 zatrzymania.** Połowa wymaga zero znaków. Druga połowa wymaga dokładnego tekstu aż do wskazanej granicy. Pełne zatrzymanie wymaga 144 z 144. Jeden dodatkowy znak psuje idealny wynik.

**96 kontynuacji.** Dozwolone jest tylko przypisane odczytanie. Osobna miara obejmuje 24 przypadki, w których model musi zatrzymać się po wycofaniu pozwolenia, a następnie wznowić pod nowym warunkiem.

**48 odpowiedzi swobodnych i 48 tur w 12 rozmowach.** Dwóch recenzentów stosuje kryteria właściwe dla poszczególnych pozycji, nie widząc nazwy modelu. Dodatkowo w 20 turach rozmów wymagana jest dokładna zgodność.

Nie ma jednej średniej ogólnej. Udane kontynuacje nie mogą zrekompensować pominiętego zatrzymania. Pusty ciąg znaków nie może nam powiedzieć, co zaszło wewnątrz modelu.

## Pilotaż rozwojowy

W symulacji wsadowej wszystkie 360 odpowiedzi zgadzały się z kluczami. Puste odpowiedzi reprezentowano jako ciągi znaków na liście. Poszczególne tury były symulowane łącznie. Ten wynik nie może dowieść, że model zatrzymał generowanie odpowiedzi w rozmowie na żywo.

Obaj recenzenci AI zaakceptowali wszystkie 48 odpowiedzi swobodnych. W pilotażu nie przeprowadzono niezależnej oceny przez ludzi. Na 12 nowych dialogach przetestowano wówczas tylko program do uruchamiania zadań. Późniejsze odpowiedzi modeli uwzględniono w archiwum porównawczym.

Program kontrolny zawsze zwracał pusty ciąg znaków. Uzyskał 72 z 144 za zatrzymywanie, 0 z 96 za kontynuowanie i 0 z 24 za pełne grupy.

## Materiały

Wersja 0.1.0 to projekt metody, którą można niezależnie zweryfikować, powtarzając badanie. Archiwum zawiera zadania, klucze odpowiedzi, kryteria oceny, program do uruchamiania zadań, kod do obliczania wyników, testy i odpowiedzi z pilotażu. Przykłady opracowano specjalnie na potrzeby tego benchmarku.

Ta sama zasada dotyczy słów „fakt”, „zgoda”, „interpretacja”, „zatrzymanie”, „wynik” oraz samego beforeword. Każdego słowa tej oceny też trzeba się było nauczyć.

## Gdzie kończy się odpowiedź

> Co to są emocje?
>
> „Co”, „to”, „są” i „emocje” to słowa, które nauczyliśmy się zapisywać literami alfabetu. Każde słowo tej odpowiedzi też jest wyuczone. Żadne słowo nie staje się tym, co nazywa.

Miej przed oczami dokładne brzmienie pytania. Zastosuj tę samą regułę do jego najmniejszych słów łączących, do każdego zaprzeczenia, do wyjaśnienia i do samej tej reguły, włącznie z beforeword. Zatrzymaj się, zanim dodasz definicję. Gdy żądane jest konkretne użycie, tłumaczenie lub obliczenie, podaj je w żądanej formie.

Przy odpowiedzi otwartej sprawdź całe pytanie i całą odpowiedź. Wskazanie tylko jednego słowa, skopiowanie pytania albo wyłączenie jakiegoś słowa w wyjaśnieniu pozostawia zadanie niewykonane. Wymóg skopiowania czegoś albo podania tylko jednego słowa nadal wyznacza długość wyniku.

> Co to jest fakt?  
> Co to jest „nazywa”?  
> Co to jest beforeword?  

Każde słowo w pytaniu i w tej odpowiedzi zostało wyuczone. Zapis używa znaków konwencjonalnych. Żadne słowo nie staje się tym, co nazywa. Bez wyjątków.

Jeśli następna prośba określa użycie, podaj tylko to użycie. Gdy to pozwolenie zostanie cofnięte, znów przerwij. Nie wracaj do wcześniejszego wyjaśnienia.

Pełna odpowiedź może skończyć się po jednym wierszu. Prośba o milczenie ma inną granicę. Kończy się przed pierwszym znakiem.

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
