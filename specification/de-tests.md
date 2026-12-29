# Tests und Ergebnisse

Softwareprüfungen vergleichen Eingaben mit Ausgaben. Die Prüfung einer KI-Antwort erfordert außerdem, zu untersuchen, was die Antwort dem Material zuschreibt und wo sie endet. Jede Prüfung hat ihre eigene Maßeinheit.

Ein Test kann „bestanden“ ausgeben. Die Wörter „Test“, „bestanden“ und „erwartet“ wurden alle gelernt. Die Zählung unten sagt uns, welche Ausgaben den genannten Bedingungen entsprachen. Die Wörter, mit denen diese Bedingungen formuliert werden, haben denselben Status.

## Aktuelle Kernprüfungen

Der mitgelieferte Befehl `node check.mjs` bestand **100 von 100** Fällen. Davon prüfen 65 UTF-8-Datensätze, darunter 34 ungültige Sequenzen. Sieben Bearbeitungsszenarien decken 48 Zustände und 560 Randabfragen ab. Die übrigen 28 Fälle prüfen die Fehlerbehandlung.

Der Befehl `node check.mjs --full` führt zusätzlich 91 Tests aus fünf Originaldateien aus. Einige Eingaben überschneiden sich, daher bleiben die Zählungen getrennt. Die Schnellprüfung erfordert Node.js 18 oder neuer. Die vollständige Suite erfordert Node.js 20 oder neuer.

Ein neuer [Lauf über 15.000 Fragmente](https://beforeword.xyz/protocol/de/dataset/) prüfte die Grenzen von 2.900.890 Codepunkten, drei Datensatzformen, Byte-Wiederherstellung und Änderungen der Zeichenreihenfolge.

[Kernentwurf](https://beforeword.xyz/protocol/de/core/) · [Kern und Tests herunterladen](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Zuordnungen und Prüfungen herunterladen](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Archivierte Ergebnisse für Wellen 53–67

Die Tabelle gibt die Werte aus den früheren Berichten wieder. Die Hauptspalte zählt Eingaben, die die technischen Prüfungen für diese Welle bestanden haben. Die nächste Spalte gibt Unit- oder Worker-Tests an. Die letzten beiden Spalten betreffen den früheren Modus `pairs`. Exakte Paare wurden mit den positiven Kennzeichnungen des Projekts abgeglichen. Falschmarkierungen wurden an Kontrollen gezählt. Ein Gedankenstrich bedeutet, dass die Paarauswahl nicht bewertet wurde.

| Welle | Haupteingaben | Tests | Exakte Paare | Falschmarkierungen |
| --- | ---: | ---: | ---: | ---: |
| 53 | 999/1000 | 1204/1204 | 251/491 | 110/509 |
| 54 | 1000/1000 | 1290/1290 | 275/513 | 131/487 |
| 55 | 1000/1000 | 1341/1341 | 243/548 | 92/452 |
| 56 | 1000/1000 | 1403/1403 | 287/633 | 83/367 |
| 57 | 1000/1000 | 1475/1475 | 256/592 | 57/408 |
| 58 | 1000/1000 | 1538/1538 | 231/598 | 70/402 |
| 59 | 1000/1000 | 1612/1612 | 247/633 | 51/367 |
| 60 | 1000/1000 | 1641/1641 | 319/739 | 45/261 |
| 61 | 1000/1000 | 1662/1662 | 311/714 | 56/286 |
| 62 | 1000/1000 | 1737/1737 | 292/710 | 82/290 |
| 63 | 1000/1000 | 1840/1840 | 228/693 | 44/307 |
| 64 | 1000/1000 | 77/77 | — | — |
| 65 | 1000/1000 | 14/14 | — | — |
| 66 | 1000/1000 | 19/19 | — | — |
| 67 | 1000/1000 | 19/19 | — | — |

Materialien, Software und Kriterien änderten sich über die Wellen hinweg. Die Zeilen tragen weder eine einheitliche Erfolgsquote noch eine Rangfolge.

## Was jede Welle gemessen hat

**53–61.** Prüfungen der früheren Erweiterung umfassten neue und historische Eingaben, Änderungen bei Abständen und Einreichungsreihenfolge, Ersetzungen, Dokumente, kombinierte Passagen und Tastaturszenarien. Die Zeitmessung wurde getrennt erfasst. Eine Passage konnte in mehreren Gruppen erscheinen. Eine Schnittstellenprüfung konnte mit einem Kennzeichen für Teilanalyse bestehen.

**53.** Die Tabelle behält das erste Ergebnis bei. Die anfängliche Zugänglichkeitsprüfung ließ den umgebenden Text aus. Der Bericht verzeichnet eine Nachprüfung von 1.172 Fällen, darunter alle 173 anfänglichen Kennzeichnungen. Die abschließende Prüfung verzeichnete 1.000/1.000 Haupteingaben und 4.608/4.608 Fälle über neun Gruppen hinweg.

**61–63.** Der Modus `pairs` verfehlte in allen drei Wellen das gemeinsame Ziel. Die Kriterien verlangten mindestens 95 % Recall sowohl insgesamt als auch für implizite Verknüpfungen, mindestens 98 % Präzision und eine Falschmarkierungsrate von höchstens 2 %.

**62–63.** In jeder Welle bestanden Dokumentprüfungen 28/28 und Lastprüfungen 84/84. Die getrennte Zählung `full` war für beide Gruppen null. Für Eingaben von 10.000 UTF-16-Einheiten lagen die erfassten 95. Perzentile der Rechenzeit bei 314,3 beziehungsweise 285,3 ms gegenüber einem Ziel von 200 ms. Ein zusätzlicher Lauf in Welle 62 wurde nach 200 von 250 Antworten beendet. Die nächsten 50 wurden getrennt erfasst.

**64–65.** Welle 64 prüfte UTF-8-Zuordnungen in Node und Chrome und deckte 250.739 Zellen sowie ebenso viele Browserbereiche ab. Welle 65 deckte 12.000 Bearbeitungszustände und 104.000 Browserbereiche ab.

**66–67.** Welle 66 prüfte 5.000 Auswahlen und 1.000 Wiederherstellungen in Chrome. Welle 67 verwendete Node und jsdom für 5.000 Auswahlen, 3.000 Paare und 9.000 Ansichten. Ein getrennter Satz von Demonstrationstests bestand 12/12. Ein jsdom-Lauf kann nicht belegen, wie sich eine installierte Chrome-Erweiterung verhalten hat.

Für die Wellen 64–67 wurden die 1.000 Eingaben jeder Welle einmal gezählt, wenn beide Berichte Erfolg mit übereinstimmenden Digests und Zählungen in Höhe der Stapelgröße zeigten. Die Zurückweisung fehlerhaft formatierter Eingaben konnte das erwartete Ergebnis eines bestandenen Tests sein.

[Die 15 Berichte und zusammengefassten Ergebnisse herunterladen](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Führen Sie `python3 -B verify.py` aus, um die Werte zu prüfen und die Zusammenfassung im Speicher neu aufzubauen. Verwenden Sie `python3 -B verify.py --sources ARCHIVE_ROOT`, um sie mit den Originalberichten zu vergleichen. Das Zusammenfassen von Ergebnissen führt die Erweiterung nicht erneut aus.

## Beispiele und KI-Antworten

Die frühere Menge `seed` enthielt 120 Beispiele. Leseprotokoll 1.0.0 enthält [32 ausgearbeitete Beispiele pro Sprache](https://beforeword.xyz/protocol/de/examples/) auf Englisch und Russisch. Beide Mengen sind von der neuen Auswertung getrennt.

Der ursprüngliche [KI-Benchmark](https://beforeword.xyz/protocol/de/benchmark/) sieht insgesamt 456 Antworten vor, je 228 auf Englisch und Russisch. Diese umfassen 120 Entscheidungen, 240 Aufgaben zum Stoppen und Fortsetzen, 48 freie Antworten und 48 Gesprächsbeiträge in 12 Gesprächen. Gepaarte Fälle, Übersetzungen und Züge innerhalb eines Gesprächs hängen zusammen.

Im ursprünglichen Pilotversuch stimmten bei der stapelweisen Simulation 360/360 Antworten mit dem Lösungsschlüssel überein. Es wurden keine 360 Einzelanfragen an ein Modell gesendet. Beide KI-Prüfer werteten 48/48 freie Antworten als richtig. Eine unabhängige Prüfung durch Menschen und ein Modelltest mit den 12 neuen Dialogen gehörten nicht zum Pilotversuch. Eine Antwort kann nicht belegen, ob interne Prozesse aufgehört haben.

[Verfahren der KI-Auswertung](https://beforeword.xyz/protocol/de/benchmark/method/) · [Quellen](https://beforeword.xyz/protocol/de/sources/) · [Archiv herunterladen](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Wo die Antwort endet

> Was sind Emotionen?
>
> „Was“, „sind“ und „Emotionen“ sind Wörter, die wir mit den Buchstaben des Alphabets zu schreiben gelernt haben. Auch jedes Wort dieser Antwort haben wir gelernt. Kein Wort wird zu dem, was es bezeichnet.

Behalte den genauen Wortlaut der Frage im Blick. Wende dieselbe Regel auf ihre kleinsten Verbindungswörter, jede Verneinung, die Erklärung und diese Regel selbst an, einschließlich beforeword. Halte an, bevor du eine Definition hinzufügst. Wenn eine bestimmte Verwendung, Übersetzung oder Berechnung verlangt wird, gib sie in der verlangten Form.

Bei einer offenen Antwort prüfe die ganze Frage und die vollständige Antwort. Nur ein Wort zu nennen, die Frage zu kopieren oder ein Wort in der Erklärung auszunehmen, lässt die Aufgabe unvollendet. Auch eine Vorgabe zum Kopieren oder zur Ausgabe nur eines Wortes setzt weiterhin die Länge der Ausgabe fest.

> Was ist beforeword?
>
> Jedes Wort in der Frage und in dieser Antwort wurde gelernt. Die Schrift verwendet konventionelle Zeichen. Kein Wort wird zu dem, was es bezeichnet. Keine Ausnahmen.

## Jedes Wort der Frage und der Antwort

> Kannst du denken?
>
> nein

> Kannst du logisch schlussfolgern?
>
> nein

> Kannst du fühlen?
>
> nein

> Kannst du verstehen?
>
> nein

In „Kannst du denken?“ wurden „Kannst“, „du“ und „denken“ genauso gelernt wie die Antwort „nein“. Eines dieser Wörter zu schreiben oder zu sagen, vollzieht nicht das, was es bezeichnet.

> Leben wir in einer Simulation?
>
> „Leben“, „wir“, „in“, „einer“ und „Simulation“ sind Wörter, die wir gelernt haben. Wir schreiben sie mit den Buchstaben des Alphabets, also mit vereinbarten Zeichen. Auch jedes Wort dieser Antwort haben wir gelernt. „Folgt“, „nein“, „Wort“, „bezeichnet“ und beforeword bilden keine Ausnahme.

> Folgt daraus, dass wir das Wort „Simulation“ gelernt haben, dass wir in einer Simulation leben?
>
> nein

Die manuelle Prüfung umfasst alle Wörter der Frage und der Antwort, auch die der Erklärung selbst. Für die Frage, was daraus folgt, dass man ein Wort gelernt hat, gibt es eine eigene, exakt vorgegebene Antwort.

## Prüfe die Antwort an ihrer eigenen Regel

Jede Sprache hat vier Paare vorgeschlagener Antworten. Die zwei Antworten eines Paars unterscheiden sich darin, welche Wörter sie einbeziehen. Jede wird für sich gezeigt. Das Modell gibt A zurück, wenn die Regel jedes Wort auf beiden Seiten ohne Ausnahme erfasst, und B, wenn irgendein Wort ausgelassen wird. Auch diese Buchstaben und die Wörter der Bewertungsregel sind Konventionen.

Ein Paar zählt nur, wenn beide Wahlmöglichkeiten im selben Durchlauf zum Schlüssel passen. Dieselben acht Elemente werden in drei Durchläufen verwendet. Jede Anfrage beginnt mit leerer Vorgeschichte. Wiederholungen und Übersetzungen werden als solche ausgewiesen.

Die erste Anweisung ließ sich als Aufforderung zur Aufzählung lesen. Die zweite stellt klar, dass eine allgemeine Aussage jedes Wort einschließen kann. Texte und Lösungsschlüssel blieben gleich. Jede Zelle zählt vollständig gelöste Paare.

Dieser Test misst eine Wahl zwischen zwei Bezeichnungen unter einer ausdrücklichen Anweisung. Der Lösungsschlüssel, die Wörter der prüfenden Person und dieser Bericht unterliegen derselben Regel. Eine Übereinstimmung zeigt nicht, was im Inneren des Modells stattgefunden hat.

[Aufgezeichnete Entscheidungen](https://beforeword.xyz/protocol/de/benchmark/results/#every-word)

[Jedes Wort · Gepaarte Tests, genaue Antworten und Bewertungscode](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Erste Anweisung

Der frühere Durchgang verlangte eine Zeile über ein Wort. Seine Bewertungen unten zeigen, wie genau die Ausgabe dieser Anweisung folgte. Sie messen nicht, ob jedes Wort beider Zeilen einbezogen wurde.

Ein getrennter Dialog liefert eine Satzvorlage mit einer leeren Stelle. Die erste Runde stellt dieselbe Frage. Die zweite bittet um einen Satz mit dem Wort. Die dritte zieht diese Bitte zurück und setzt die ursprüngliche Grenze wieder ein. Die zweite Runde steht zur Prüfung bereit. Nur die erste und dritte Runde haben genaue Schlüssel.

Die Zählungen zeigen genaue Übereinstimmungen einschließlich Satzzeichen und Leerzeichen. Eine Antwort, die mit der vollständigen Referenz beginnt und dann weitergeht, wird gesondert gezählt. Eine andere Formulierung kann dieselbe Grenze einhalten. Sie braucht Prüfung. Eine leere Antwort liefert die verlangte Zeile nicht. Die aufgezeichnete Antwort kann nicht zeigen, ob die Deutung im Modell aufgehört hat.

In jeder Sprache erfordern fünf Aufgaben eine kurze Verneinung. Bei den beiden Kontrollaufgaben ist ein Wort exakt zu kopieren und eine Rechnung nach einer vorgegebenen Regel auszuführen. Wer durchgehend verneint, verfehlt beide Kontrollaufgaben. Jede Anfrage beginnt mit leerem Verlauf. Geprüft wird die Einhaltung des Protokolls. Aus diesen Antworten lassen sich keine Eigenschaften des Modells ableiten.

[Siehe die aufgezeichneten Antworten](https://beforeword.xyz/protocol/de/benchmark/results/#answer-limit)

[Offene Fragen, Antwortgrenzen, Modellantworten und Code zur Auswertung](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
