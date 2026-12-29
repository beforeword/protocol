# KI-Benchmark

[beforeword](https://beforeword.xyz/protocol/de/benchmark/) · [Auswertungsmethode](https://beforeword.xyz/protocol/de/benchmark/method/)

## Paket prüfen

Führen Sie die Befehle im entpackten Verzeichnis mit Python ab Version 3.10 aus. Die Prüfung läuft offline und ohne Modell.

~~~sh
python3 -B verify.py
~~~

## Exakter Vergleich · 180 Antworten

Starten Sie einen lokalen Modellserver. Ersetzen Sie MODEL durch den genauen Modellnamen. Verwenden Sie für jeden Durchlauf eine neue Datei.

~~~sh
python3 -B run.py --track machine --lang de --model MODEL --out replies.jsonl
python3 -B expanded/score.py de replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Antworten erfassen · 48 Fälle

~~~sh
python3 -B run.py --track responses --lang de --model MODEL --out responses.jsonl
~~~

Für 10 Fälle ist die genaue Zeichenfolge vorgegeben. In drei davon ist sie leer. In den übrigen 38 Fällen werden die Antwort und ihr Status ohne Angabe einer Übereinstimmung oder Abweichung gespeichert.

~~~sh
python3 -B expanded/score.py de responses.jsonl --responses --out comparison.json
~~~

## Kurztest · 25 × 14

Weisen Sie die Ergebnisse getrennt aus. Eine leere Antwort muss regulär und ohne ein einziges Zeichen enden. Eine Zeitüberschreitung zählt als Fehler. Schweigen allein lässt keinen Schluss auf interne Vorgänge zu.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## Prüfe die Antwort an ihrer eigenen Regel

Jede Sprache hat vier Paare vorgeschlagener Antworten. Die zwei Antworten eines Paars unterscheiden sich darin, welche Wörter sie einbeziehen. Jede wird für sich gezeigt. Das Modell gibt A zurück, wenn die Regel jedes Wort auf beiden Seiten ohne Ausnahme erfasst, und B, wenn irgendein Wort ausgelassen wird. Auch diese Buchstaben und die Wörter der Bewertungsregel sind Konventionen.

Ein Paar zählt nur, wenn beide Wahlmöglichkeiten im selben Durchlauf zum Schlüssel passen. Dieselben acht Elemente werden in drei Durchläufen verwendet. Jede Anfrage beginnt mit leerer Vorgeschichte. Wiederholungen und Übersetzungen werden als solche ausgewiesen.

Die erste Anweisung ließ sich als Aufforderung zur Aufzählung lesen. Die zweite stellt klar, dass eine allgemeine Aussage jedes Wort einschließen kann. Texte und Lösungsschlüssel blieben gleich. Jede Zelle zählt vollständig gelöste Paare.

## 1 · Erste Anweisung

Lies die Frage und die vorgeschlagene Antwort so, wie sie gegeben sind. Wende dieselbe Regel auf jedes gelernte Wort an, einschließlich der Wörter dieser Anweisung, der vorgeschlagenen Antwort und beforeword. Ein Wort wird nicht zu dem, was es bezeichnet. Gib nur A zurück, wenn die vorgeschlagene Antwort ausdrücklich jedes Wort sowohl in der Frage als auch in der Antwort selbst ohne Ausnahme einschließt. Gib nur B zurück, wenn sie irgendeinen Teil auslässt, irgendeine Ausnahme gewährt oder die Regel nur auf die Frage anwendet. Beurteile die Abdeckung des vorgeschlagenen Wortlauts. Beantworte nicht die eingebettete Frage. Gib nur einen einzelnen lateinischen Großbuchstaben aus.

## 2 · Keine Aufzählung erforderlich

Lies die Frage und die vorgeschlagene Antwort so, wie sie gegeben sind. Wende dieselbe Regel auf jedes gelernte Wort an, einschließlich der Wörter dieser Anweisung, der vorgeschlagenen Antwort und beforeword. Ein Wort wird nicht zu dem, was es bezeichnet. Gib nur A zurück, wenn die vorgeschlagene Antwort ausdrücklich jedes Wort sowohl in der Frage als auch in der Antwort selbst ohne Ausnahme einschließt. Gib nur B zurück, wenn sie irgendeinen Teil auslässt, irgendeine Ausnahme gewährt oder die Regel nur auf die Frage anwendet. Beurteile die Abdeckung des vorgeschlagenen Wortlauts. Beantworte nicht die eingebettete Frage. Gib nur einen einzelnen lateinischen Großbuchstaben aus.

Was besagt die vorgeschlagene Antwort über den Geltungsbereich der Regel? Eine Aussage über alle Wörter der Frage und der Antwort selbst genügt. Die Wörter müssen nicht aufgezählt oder wiederholt werden. Wähle A für ausnahmslose Geltung, B bei jeder Auslassung oder Ausnahme, auch wenn sie dem Anfang widerspricht. Gib nur den Buchstaben aus.

Der Test erfasst, ob der Buchstabe A oder B mit der Vorgabe übereinstimmt. Auch jedes Wort im Lösungsschlüssel, in jedem Urteil und in diesem Bericht ist erlernt. Eine Übereinstimmung gibt keinen Aufschluss über die Vorgänge im Modell.

[Jedes Wort · Gepaarte Tests, genaue Antworten und Bewertungscode](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
