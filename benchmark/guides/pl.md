# Test AI

[beforeword](../README.md) · [Metoda oceny](https://beforeword.xyz/protocol/pl/benchmark/method/)

## Sprawdzanie pakietu

Uruchamiaj polecenia w katalogu z rozpakowanymi plikami, korzystając z Pythona w wersji 3.10 lub nowszej. Sprawdzenie pakietu nie wymaga połączenia z siecią ani modelu.

~~~sh
python3 -B verify.py
~~~

## Dokładne porównanie · 180 odpowiedzi

Uruchom lokalny serwer modelu. Zamiast MODEL wpisz dokładną nazwę modelu. Przy każdym uruchomieniu użyj nowego pliku wynikowego.

~~~sh
python3 -B run.py --track machine --lang pl --model MODEL --out replies.jsonl
python3 -B expanded/score.py pl replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Zapis odpowiedzi · 48 przypadków

~~~sh
python3 -B run.py --track responses --lang pl --model MODEL --out responses.jsonl
~~~

W 10 przypadkach podano dokładny ciąg znaków. W trzech z nich ciąg jest pusty. W pozostałych 38 zapisuje się odpowiedź i jej status bez oznaczania zgodności ani niezgodności.

~~~sh
python3 -B expanded/score.py pl responses.jsonl --responses --out comparison.json
~~~

## Krótki test · 25 × 14

Wyniki przedstaw osobno. Pusta odpowiedź liczy się tylko wtedy, gdy generowanie zakończy się poprawnie bez ani jednego znaku. Przekroczenie limitu czasu jest błędem. Z samego milczenia nie można wnioskować o procesach wewnętrznych.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~

## Sprawdź odpowiedź względem jej własnej reguły

W każdym języku są cztery pary proponowanych odpowiedzi. Dwie odpowiedzi w parze różnią się tym, które słowa obejmują. Każda jest pokazana osobno. Model zwraca A, gdy reguła obejmuje każde słowo po obu stronach, oraz B, gdy jakiekolwiek słowo zostaje pominięte. Te litery i słowa reguły oceniania też są konwencjami.

Pierwsze polecenie można było odczytać jako prośbę o wyliczenie słów. Drugie wyjaśnia, że ogólne stwierdzenie może objąć wszystkie słowa bez ich wyliczania. Teksty i klucze się nie zmieniły. Każda komórka podaje liczbę par z obiema poprawnymi odpowiedziami.

Para liczy się tylko wtedy, gdy oba wybory zgadzają się z kluczem w tym samym przebiegu. Te same osiem pozycji jest używane w trzech przebiegach. Każda prośba zaczyna się z pustą historią. Powtórzenia i tłumaczenia są raportowane jako takie.

Test rejestruje, czy litera A lub B zgadza się z kluczem. Każdego słowa w kluczu, w każdej ocenie i w tym raporcie też trzeba się było nauczyć. Zgodność nie pokazuje, co działo się wewnątrz modelu.

~~~sh
python3 -B all-words/score.py RESPONSES.jsonl
~~~

[Każde słowo · Testy parami, dokładne odpowiedzi i kod oceniania](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
