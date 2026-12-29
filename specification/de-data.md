# 15.000 Fragmente · Zeichenhäufigkeiten und Reihenfolge

> reden  
> deren

In jeder Zeile steht das „e“ zweimal. „r“, „d“ und „n“ kommen je einmal vor. Die Häufigkeiten bleiben gleich, obwohl in der ersten Zeile „r“ am Anfang steht und in der zweiten „d“.

Die Buchstaben lassen sich zählen. Auch „lassen“, „sich“ und „zählen“ sind erlernte Wörter, genau wie jedes Wort dieser Erklärung.

> `beforeword → drowerofeb → beforeword`

[Index, Zeichenabbildungen und Offline-Prüfungen herunterladen](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Abdeckung

Jede der 15 Testreihen von 53 bis 67 verwendete 1.000 Fragmente. Jede Testreihe umfasste 496 englische Fragmente und 36 in jeder der 14 weiteren Sprachvarianten. Das ergibt 7.440 englische Fragmente und 540 je weiterer Sprachvariante. Portugiesisch und Chinesisch haben jeweils zwei Sprachvarianten.

| Maß | Anzahl |
| --- | ---: |
| Verschiedene Quell-URLs | 3.867 |
| Hostnamen | 35 |
| Unicode-Codepunkte | 2.900.890 |
| UTF-8-Bytes | 3.723.451 |
| UTF-16-Codeeinheiten | 2.900.893 |
| Codepunkte pro Fragment | 20–919 |

Alle 15.000 ursprünglichen Zeichenfolgen hatten unterschiedliche SHA-256-Digests. Mehrere Fragmente können aus demselben Dokument stammen. Unterschiedliche Digests belegen keine unabhängigen Beobachtungen.

## Zwei Datensätze für jedes Fragment

In beiden Dateien kennzeichnen `wave` und `index` die Zeile. Der Index läuft in jeder Testreihe von 0 bis 999.

**Der Index** in `fragments.jsonl` enthält Sprachvariante, URL, Abschnitt, Längen und Digest der exakten UTF-8-Zeichenfolge. Für die Testreihen 53–63 wurden Text und Sprachvariante von 11.000 Eingaben anhand archivierter Aufzeichnungen geprüft. Lokatoren kennzeichnen Absätze und, wo verfügbar, Sätze. Für die Testreihen 64–67 wurden die Dateidigests von 1.067 vollständigen Schnappschüssen und alle 4.000 Bytebereiche geprüft. Die Startposition gehört zum Bereich, die Endposition nicht.

**Die Zeichenabbildungen** in `signs.jsonl` geben die Bytebreite an jeder Position, die Häufigkeit jedes Codepunkts und die Hashwerte der ursprünglichen und der umgekehrten Folge an. Im neuen Durchlauf ergab das Umkehren der Codepunktreihenfolge in allen 15.000 Fällen dieselben Anzahlen und änderte den Digest. Eine zweite Umkehr stellte die ursprüngliche Reihenfolge wieder her. Das Umkehren von Codepunkten kann ein angezeigtes Zeichen zerlegen.

Das Archiv lässt die ursprünglichen Passagen und vollständigen Quellschnappschüsse aus. Die Abbildungen legen Häufigkeiten und Längen offen. Diese Darstellung garantiert keine Vertraulichkeit.

## Offline-Prüfungen

Verwenden Sie aus dem entpackten Verzeichnis Python 3.10 oder neuer, um beide Dateien auf Abdeckung, Reihenfolge, Längen und Konsistenz zu prüfen.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Zum Vergleich mit den ursprünglichen Eingaben verwenden Sie ein Verzeichnis, das `wave53.json` bis `wave67.json` enthält. Jede Datei ist ein Array aus 1.000 Objekten mit den Feldern `locale` und `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

Der letzte Befehl erstellt alle drei Datensatzformen neu, prüft Grenzen, Byte-Wiederherstellung und Permutation und schreibt die Ergebnisse nach `replay/`. Um vollständige Quellschnappschüsse für die Testreihen 64–67 zu prüfen, verwenden Sie `python3 -B validate.py --sources DIR`.

[Kern](https://beforeword.xyz/protocol/de/core/) · [Quellen](https://beforeword.xyz/protocol/de/sources/) · [Lesebeispiele](https://beforeword.xyz/protocol/de/examples/)
