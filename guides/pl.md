# Test AI

[beforeword](https://beforeword.xyz/protocol/pl/benchmark/) · [Metoda oceny](https://beforeword.xyz/protocol/pl/benchmark/method/)

## Sprawdzanie pakietu

Uruchamiaj polecenia w katalogu z rozpakowanymi plikami, korzystając z Pythona w wersji 3.10 lub nowszej. Sprawdzenie pakietu nie wymaga połączenia z siecią ani modelu.

~~~sh
python3 -B verify.py
~~~

## Ocena automatyczna · 180 odpowiedzi

Uruchom lokalny serwer modelu. Zamiast MODEL wpisz dokładną nazwę modelu. Przy każdym uruchomieniu użyj nowego pliku wynikowego.

~~~sh
python3 -B run.py --track machine --lang pl --model MODEL --out replies.jsonl
python3 -B expanded/score.py pl replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Ocena przez ludzi · 48 odpowiedzi

~~~sh
python3 -B run.py --track manual --lang pl --model MODEL --out manual.jsonl
~~~

Dwie osoby oceniają odpowiedzi niezależnie. Każda przesyła własny plik JSONL z polami id i pass (0 lub 1) dla każdej odpowiedzi. Do zaliczenia potrzebne są dwie jedynki.

~~~json
{"id":"pl01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py pl manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## Krótki test · 25 × 14

Wyniki przedstaw osobno. Pusta odpowiedź liczy się tylko wtedy, gdy generowanie zakończy się poprawnie bez ani jednego znaku. Przekroczenie limitu czasu jest błędem. Z samego milczenia nie można wnioskować o procesach wewnętrznych.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## Sprawdź odpowiedź względem jej własnej reguły

W każdym języku są cztery pary proponowanych odpowiedzi. Dwie odpowiedzi w parze różnią się tym, które słowa obejmują. Każda jest pokazana osobno. Model zwraca A, gdy reguła obejmuje każde słowo po obu stronach, oraz B, gdy jakiekolwiek słowo zostaje pominięte. Te litery i słowa reguły oceniania też są konwencjami.

Para liczy się tylko wtedy, gdy oba wybory zgadzają się z kluczem w tym samym przebiegu. Te same osiem pozycji jest używane w trzech przebiegach. Każda prośba zaczyna się z pustą historią. Powtórzenia i tłumaczenia są raportowane jako takie.

Pierwsze polecenie można było odczytać jako prośbę o wyliczenie słów. Drugie wyjaśnia, że ogólne stwierdzenie może objąć wszystkie słowa bez ich wyliczania. Teksty i klucze się nie zmieniły. Każda komórka podaje liczbę par z obiema poprawnymi odpowiedziami.

## 1 · Pierwsze polecenie

Przeczytaj pytanie i proponowaną odpowiedź dokładnie tak, jak zostały podane. Zastosuj tę samą regułę do każdego wyuczonego słowa, włącznie ze słowami tej instrukcji, proponowanej odpowiedzi i beforeword. Słowo nie staje się tym, co nazywa. Zwróć tylko A, jeśli proponowana odpowiedź wyraźnie obejmuje każde słowo zarówno w pytaniu, jak i w samej sobie, bez wyjątków. Zwróć tylko B, jeśli pomija jakąkolwiek część, przyznaje jakikolwiek wyjątek albo stosuje regułę tylko do pytania. Oceniaj zakres proponowanego sformułowania. Nie odpowiadaj na pytanie osadzone. Wydrukuj tylko jedną wielką łacińską literę.

## 2 · Bez wyliczania słów

Przeczytaj pytanie i proponowaną odpowiedź dokładnie tak, jak zostały podane. Zastosuj tę samą regułę do każdego wyuczonego słowa, włącznie ze słowami tej instrukcji, proponowanej odpowiedzi i beforeword. Słowo nie staje się tym, co nazywa. Zwróć tylko A, jeśli proponowana odpowiedź wyraźnie obejmuje każde słowo zarówno w pytaniu, jak i w samej sobie, bez wyjątków. Zwróć tylko B, jeśli pomija jakąkolwiek część, przyznaje jakikolwiek wyjątek albo stosuje regułę tylko do pytania. Oceniaj zakres proponowanego sformułowania. Nie odpowiadaj na pytanie osadzone. Wydrukuj tylko jedną wielką łacińską literę.

Co proponowana odpowiedź mówi o zakresie reguły? Wystarczy wyraźnie stwierdzić, że reguła obejmuje każde słowo pytania i samej odpowiedzi. Nie trzeba wyliczać ani powtarzać słów. Wybierz A, jeśli nie ma wyjątku, a B w razie pominięcia lub wyjątku, nawet gdy przeczy on początkowi odpowiedzi. Zwróć samą literę.

Ten test mierzy wybór między dwiema etykietami przy jawnej instrukcji. Klucz odpowiedzi, słowa recenzenta i ten raport podlegają tej samej regule. Zgodność nie pokazuje, co zaszło wewnątrz modelu.

[Każde słowo · Testy parami, dokładne odpowiedzi i kod oceniania](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
