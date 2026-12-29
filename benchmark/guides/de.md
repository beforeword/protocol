# KI-Benchmark

[beforeword](../README.md) · [Auswertungsmethode](https://beforeword.xyz/protocol/de/benchmark/method/)

## Paket prüfen

Führen Sie die Befehle im entpackten Verzeichnis mit Python ab Version 3.10 aus. Die Prüfung läuft offline und ohne Modell.

~~~sh
python3 -B verify.py
~~~

## Automatische Auswertung · 180 Antworten

Starten Sie einen lokalen Modellserver. Ersetzen Sie MODEL durch den genauen Modellnamen. Verwenden Sie für jeden Durchlauf eine neue Datei.

~~~sh
python3 -B run.py --track machine --lang de --model MODEL --out replies.jsonl
python3 -B expanded/score.py de replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Manuelle Auswertung · 48 Antworten

~~~sh
python3 -B run.py --track manual --lang de --model MODEL --out manual.jsonl
~~~

Zwei Personen bewerten die Antworten unabhängig voneinander. Jede reicht eine JSONL-Datei ein, die für jede Antwort die Felder id und pass (0 oder 1) enthält. Nur zweimal 1 zählt als bestanden.

~~~json
{"id":"de01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py de manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## Kurztest · 25 × 14

Weisen Sie die Ergebnisse getrennt aus. Eine leere Antwort muss regulär und ohne ein einziges Zeichen enden. Eine Zeitüberschreitung zählt als Fehler. Schweigen allein lässt keinen Schluss auf interne Vorgänge zu.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~

## Prüfe die Antwort an ihrer eigenen Regel

Jede Sprache hat vier Paare vorgeschlagener Antworten. Die zwei Antworten eines Paars unterscheiden sich darin, welche Wörter sie einbeziehen. Jede wird für sich gezeigt. Das Modell gibt A zurück, wenn die Regel jedes Wort auf beiden Seiten ohne Ausnahme erfasst, und B, wenn irgendein Wort ausgelassen wird. Auch diese Buchstaben und die Wörter der Bewertungsregel sind Konventionen.

Die erste Anweisung ließ sich als Aufforderung zur Aufzählung lesen. Die zweite stellt klar, dass eine allgemeine Aussage jedes Wort einschließen kann. Texte und Lösungsschlüssel blieben gleich. Jede Zelle zählt vollständig gelöste Paare.

Ein Paar zählt nur, wenn beide Wahlmöglichkeiten im selben Durchlauf zum Schlüssel passen. Dieselben acht Elemente werden in drei Durchläufen verwendet. Jede Anfrage beginnt mit leerer Vorgeschichte. Wiederholungen und Übersetzungen werden als solche ausgewiesen.

Dieser Test misst eine Wahl zwischen zwei Bezeichnungen unter einer ausdrücklichen Anweisung. Der Lösungsschlüssel, die Wörter der prüfenden Person und dieser Bericht unterliegen derselben Regel. Eine Übereinstimmung zeigt nicht, was im Inneren des Modells stattgefunden hat.

~~~sh
python3 -B all-words/score.py RESPONSES.jsonl
~~~

[Jedes Wort · Gepaarte Tests, genaue Antworten und Bewertungscode](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
