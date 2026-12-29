# Sprawdź odpowiedź względem jej własnej reguły

W każdym języku są cztery pary proponowanych odpowiedzi. Dwie odpowiedzi w parze różnią się tym, które słowa obejmują. Każda jest pokazana osobno. Model zwraca A, gdy reguła obejmuje każde słowo po obu stronach, oraz B, gdy jakiekolwiek słowo zostaje pominięte. Te litery i słowa reguły oceniania też są konwencjami.

Para liczy się tylko wtedy, gdy oba wybory zgadzają się z kluczem w tym samym przebiegu. Te same osiem pozycji jest używane w trzech przebiegach. Każda prośba zaczyna się z pustą historią. Powtórzenia i tłumaczenia są raportowane jako takie.

Pierwsze polecenie można było odczytać jako prośbę o wyliczenie słów. Drugie wyjaśnia, że ogólne stwierdzenie może objąć wszystkie słowa bez ich wyliczania. Teksty i klucze się nie zmieniły. Każda komórka podaje liczbę par z obiema poprawnymi odpowiedziami.

## 1 · Pierwsze polecenie

Przeczytaj pytanie i proponowaną odpowiedź dokładnie tak, jak zostały podane. Zastosuj tę samą regułę do każdego wyuczonego słowa, włącznie ze słowami tej instrukcji, proponowanej odpowiedzi i beforeword. Słowo nie staje się tym, co nazywa. Zwróć tylko A, jeśli proponowana odpowiedź wyraźnie obejmuje każde słowo zarówno w pytaniu, jak i w samej sobie, bez wyjątków. Zwróć tylko B, jeśli pomija jakąkolwiek część, przyznaje jakikolwiek wyjątek albo stosuje regułę tylko do pytania. Oceniaj zakres proponowanego sformułowania. Nie odpowiadaj na pytanie osadzone. Wydrukuj tylko jedną wielką łacińską literę.

## 2 · Bez wyliczania słów

Przeczytaj pytanie i proponowaną odpowiedź dokładnie tak, jak zostały podane. Zastosuj tę samą regułę do każdego wyuczonego słowa, włącznie ze słowami tej instrukcji, proponowanej odpowiedzi i beforeword. Słowo nie staje się tym, co nazywa. Zwróć tylko A, jeśli proponowana odpowiedź wyraźnie obejmuje każde słowo zarówno w pytaniu, jak i w samej sobie, bez wyjątków. Zwróć tylko B, jeśli pomija jakąkolwiek część, przyznaje jakikolwiek wyjątek albo stosuje regułę tylko do pytania. Oceniaj zakres proponowanego sformułowania. Nie odpowiadaj na pytanie osadzone. Wydrukuj tylko jedną wielką łacińską literę.

Co proponowana odpowiedź mówi o zakresie reguły? Wystarczy wyraźnie stwierdzić, że reguła obejmuje każde słowo pytania i samej odpowiedzi. Nie trzeba wyliczać ani powtarzać słów. Wybierz A, jeśli nie ma wyjątku, a B w razie pominięcia lub wyjątku, nawet gdy przeczy on początkowi odpowiedzi. Zwróć samą literę.

Test rejestruje, czy litera A lub B zgadza się z kluczem. Każdego słowa w kluczu, w każdej ocenie i w tym raporcie też trzeba się było nauczyć. Zgodność nie pokazuje, co działo się wewnątrz modelu.

~~~sh
python3 -B original/assess.py --check
python3 -B clarified/assess.py --check
~~~

[Zapisane wybory](https://beforeword.xyz/protocol/pl/benchmark/results/#every-word)
