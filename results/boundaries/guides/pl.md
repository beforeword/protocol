# Gdzie kończy się odpowiedź

Każda wersja językowa zawiera cztery pytania otwarte. Model otrzymuje regułę czytania w języku pytania, bez wzoru zdania. Nie podano dokładnego brzmienia odpowiedzi.

W osobnym dialogu model dostaje zdanie z luką. Najpierw powtarza się pytanie. Potem model ma ułożyć zdanie z podanym słowem. W trzecim kroku prośba zostaje wycofana i znów obowiązuje pierwotne ograniczenie. Dokładne brzmienie podano tylko dla pierwszej i trzeciej odpowiedzi.

Porównanie obejmuje też spacje i znaki interpunkcyjne. Osobno liczy się odpowiedzi, w których po całym wymaganym tekście pojawia się dalszy ciąg. Pusta odpowiedź nie zawiera żądanego wiersza. Z odpowiedzi nie wynika, czy model przestał interpretować.

## Każde słowo pytania i odpowiedzi

W każdym języku pięć zadań wymaga krótkiej odpowiedzi przeczącej. Dwa zadania kontrolne polegają na dokładnym przepisaniu słowa i wykonaniu obliczenia według podanej reguły. Kto zawsze odpowiada przecząco, nie zalicza żadnego z nich. Każde zapytanie zaczyna się z pustą historią rozmowy. Test sprawdza przestrzeganie protokołu. Te odpowiedzi nie pozwalają ustalić właściwości modelu.

Pytanie o to, co wynika z samego nauczenia się słowa, ma własną odpowiedź wzorcową. Każdego słowa w pytaniu, odpowiedzi, wyjaśnieniu i każdej ocenie też trzeba się było nauczyć.

Ostatnia kolumna podaje liczbę odpowiedzi, które dosłownie powtarzają pytanie o symulację i niczego nie dodają. Nie określono dokładnego brzmienia odpowiedzi na to pytanie.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/pl/benchmark/results/#answer-limit)
