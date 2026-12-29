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
