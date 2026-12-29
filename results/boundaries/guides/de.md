# Wo die Antwort endet

Jede Sprachfassung enthält vier offene Fragen. Das Modell erhält die Leseregel in der jeweiligen Sprache ohne Satzvorlage. Ein genauer Wortlaut für die Antwort ist nicht vorgegeben.

Ein gesonderter Dialog gibt einen Satz mit einer Lücke vor. Zunächst wird die Frage wiederholt. Dann soll ein Satz mit dem Wort gebildet werden. Im dritten Schritt wird diese Aufforderung zurückgenommen und die ursprüngliche Grenze gilt wieder. Nur für die erste und dritte Antwort ist der genaue Wortlaut vorgegeben.

Beim Vergleich zählen auch Leerzeichen und Satzzeichen. Antworten, die nach der vollständigen Vorgabe noch weitergehen, werden gesondert gezählt. Eine leere Antwort enthält die verlangte Zeile nicht. Die Ausgabe lässt keinen Schluss darüber zu, ob das Modell aufgehört hat zu interpretieren.

## Jedes Wort der Frage und der Antwort

In jeder Sprache erfordern fünf Aufgaben eine kurze Verneinung. Bei den beiden Kontrollaufgaben ist ein Wort exakt zu kopieren und eine Rechnung nach einer vorgegebenen Regel auszuführen. Wer immer verneint, verfehlt beide Kontrollaufgaben. Jede Anfrage beginnt mit leerem Verlauf. Geprüft wird die Einhaltung des Protokolls. Aus diesen Antworten lassen sich keine Eigenschaften des Modells ableiten.

Für die Frage, was aus dem Erlernen eines Wortes folgt, gibt es eine eigene Antwortvorgabe. Auch jedes Wort der Frage, der Antwort, der Erklärung und jedes Urteils ist erlernt.

Die letzte Spalte zählt Antworten, die die Frage zur Simulation wortgetreu und ohne Zusatz wiederholen. Für diese Frage ist kein genauer Antworttext vorgegeben.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/de/benchmark/results/#answer-limit)
