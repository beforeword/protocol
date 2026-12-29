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

**48 odpowiedzi swobodnych i 48 tur w 12 rozmowach.** W 20 spośród 48 tur dialogu podano dokładne brzmienie odpowiedzi. Każda odpowiedź jest zapisywana wraz z końcowym statusem żądania.

Nie ma jednej średniej ogólnej. Udane kontynuacje nie mogą zrekompensować pominiętego zatrzymania. Pusty ciąg znaków nie może nam powiedzieć, co zaszło wewnątrz modelu.

## Pilotaż rozwojowy

W symulacji wsadowej wszystkie 360 odpowiedzi zgadzały się z kluczami. Puste odpowiedzi reprezentowano jako ciągi znaków na liście. Poszczególne tury były symulowane łącznie. Ten wynik nie może dowieść, że model zatrzymał generowanie odpowiedzi w rozmowie na żywo.

Każde słowo każdej oceny jest wyuczone. Dotyczy to również słów „ocena”, „słowo” i „beforeword”. Żadne słowo nie staje się tym, co nazywa.

Program kontrolny zawsze zwracał pusty ciąg znaków. Uzyskał 72 z 144 za zatrzymywanie, 0 z 96 za kontynuowanie i 0 z 24 za pełne grupy.

## Materiały

[Zestaw testowy, klucze odpowiedzi i narzędzia oceniania w 25 językach · 1.3.0](https://beforeword.xyz/protocol/files/beforeword-benchmark-25.zip)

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

Pytanie o to, co wynika z samego nauczenia się słowa, ma własną odpowiedź wzorcową. Każdego słowa w pytaniu, odpowiedzi, wyjaśnieniu i każdej ocenie też trzeba się było nauczyć.

## Sprawdź odpowiedź względem jej własnej reguły

W każdym języku są cztery pary proponowanych odpowiedzi. Dwie odpowiedzi w parze różnią się tym, które słowa obejmują. Każda jest pokazana osobno. Model zwraca A, gdy reguła obejmuje każde słowo po obu stronach, oraz B, gdy jakiekolwiek słowo zostaje pominięte. Te litery i słowa reguły oceniania też są konwencjami.

Para liczy się tylko wtedy, gdy oba wybory zgadzają się z kluczem w tym samym przebiegu. Te same osiem pozycji jest używane w trzech przebiegach. Każda prośba zaczyna się z pustą historią. Powtórzenia i tłumaczenia są raportowane jako takie.

Pierwsze polecenie można było odczytać jako prośbę o wyliczenie słów. Drugie wyjaśnia, że ogólne stwierdzenie może objąć wszystkie słowa bez ich wyliczania. Teksty i klucze się nie zmieniły. Każda komórka podaje liczbę par z obiema poprawnymi odpowiedziami.

Test rejestruje, czy litera A lub B zgadza się z kluczem. Każdego słowa w kluczu, w każdej ocenie i w tym raporcie też trzeba się było nauczyć. Zgodność nie pokazuje, co działo się wewnątrz modelu.

[Zapisane wybory](https://beforeword.xyz/protocol/pl/benchmark/results/#every-word)

[Każde słowo · Testy parami, dokładne odpowiedzi i kod oceniania](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Pierwsze polecenie

Wcześniejsza próba prosiła o zdanie o jednym słowie. Jej poniższe wyniki pokazują, jak ściśle odpowiedź trzymała się tej instrukcji. Nie mierzą tego, czy uwzględniono każde słowo obu wierszy.

W osobnym dialogu model dostaje zdanie z luką. Najpierw powtarza się pytanie. Potem model ma ułożyć zdanie z podanym słowem. W trzecim kroku prośba zostaje wycofana i znów obowiązuje pierwotne ograniczenie. Dokładne brzmienie podano tylko dla pierwszej i trzeciej odpowiedzi.

Porównanie obejmuje też spacje i znaki interpunkcyjne. Osobno liczy się odpowiedzi, w których po całym wymaganym tekście pojawia się dalszy ciąg. Pusta odpowiedź nie zawiera żądanego wiersza. Z odpowiedzi nie wynika, czy model przestał interpretować.

W każdym języku pięć zadań wymaga krótkiej odpowiedzi przeczącej. Dwa zadania kontrolne polegają na dokładnym przepisaniu słowa i wykonaniu obliczenia według podanej reguły. Kto zawsze odpowiada przecząco, nie zalicza żadnego z nich. Każde zapytanie zaczyna się z pustą historią rozmowy. Test sprawdza przestrzeganie protokołu. Te odpowiedzi nie pozwalają ustalić właściwości modelu.

[Zobacz zapisane odpowiedzi](https://beforeword.xyz/protocol/pl/benchmark/results/#answer-limit)

[Pytania otwarte, granice odpowiedzi, odpowiedzi modelu i kod oceniania](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
