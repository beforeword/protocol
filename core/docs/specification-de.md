# beforeword · Datensatzabbildungen und reversible Bearbeitungen

Implementierungsspezifikation · 29. Dezember 2026 · Release Candidate `1.0.0-rc.1`

Im [Leseprotokoll](https://beforeword.xyz/protocol/de/) unterscheiden sich die Zeilen „Kirill.“ und „Kirill!“ an einer Position. Die beiden Satzzeichen am Zeilenende belegen jeweils ein Byte. Eine reine Längenabbildung ergibt für beide Zeilen dasselbe Ergebnis. Ein vollständiger Datensatz bewahrt den Unterschied. Die Bearbeitungsschicht kann die erste Zeile beibehalten und die zweite anzeigen, wenn der Aufrufer diese Änderung liefert. Keine der beiden Operationen liefert die Stimme der Person, die den Namen gerufen hat.

## 1. Geltungsbereich und Versionen

| Bezeichner | Gilt für | JavaScript-Einstiegspunkt |
| --- | --- | --- |
| `beforeword/1.0` | Datensatz, Koordinaten und kompakte Koordinaten | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Sitzung, projizierte Variante und gespeicherter Verlauf | `dist/index.js` · `TRANSFORM` |

Die Produktversion ist 2.0. Die beiden Zeichenfolgen oben kennzeichnen Datenformate. Gleichen Sie jede Zeichenfolge exakt ab, einschließlich Groß- und Kleinschreibung. Die Version des Referenzpakets ist davon getrennt. Halten Sie beide ES-Module zusammen. Das zweite importiert das erste und exportiert seine öffentliche API erneut. Eine Implementierung allein von Datensatzabbildungen kann das erste Modul unabhängig verwenden.

Der Vertrag umfasst die an das Modul gelieferte Sequenz. Alle Positionen werden gleich behandelt, einschließlich Satzzeichen, des Wortes „beforeword“ und der Feldnamen unten. Der Kern wählt keine Passage, weist keine Lesart zu und schlägt keinen Wert für einen Slot vor. Nur ausdrückliche Bearbeitungen erzeugen eine Variante. Das Protokoll verlangt weder eine Änderung noch wählt es eine Regel für das Lesen einer Zeile wie `1 + 1 = 10`.

Die folgenden Regeln legen beobachtbare Ergebnisse fest. Eine andere Implementierung kann andere Datenstrukturen verwenden. Einzelheiten zu JavaScript-Werten, Ausnahmen und Objektidentität legen die Referenz-API fest.

## 2. Eingabe und Notation

### Strikte Dekodierung

Ein Datensatz ist eine endliche Folge von Bytes in strikt UTF-8. Leere Eingabe ist gültig. Die Byte-Funktionen akzeptieren ein `Uint8Array` über nicht gemeinsam genutztem Speicher. Sie kopieren nur die gelieferte Sicht. Byte 0 ist sein erstes Byte, auch bei einem Subarray. Eine spätere Änderung der Eingabe kann ein Ergebnis nicht verändern.

Lesen Sie in Speicherreihenfolge von links nach rechts. An jedem Startbyte muss genau eine Zeile dieser Tabelle zutreffen. Die Einträge sind hexadezimal, Bereiche sind einschließlich ihrer Grenzen, und ein Gedankenstrich bedeutet kein weiteres Byte. Dies sind die Sequenzen in RFC 3629 §4.

| Erstes | Zweites | Drittes | Viertes |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC oder EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

Verwenden Sie bei einem einzelnen Byte seinen Wert. Nehmen Sie bei einer Mehrbyte-Sequenz der Länge 2, 3 oder 4 jeweils die unteren 5, 4 oder 3 Bits des ersten Bytes. Hängen Sie die unteren 6 Bits jedes Fortsetzungsbytes der Reihe nach an. Wenn keine Zeile passt, auch bei einem abgeschnittenen Ende, schlagen Sie am Startbyte dieser Sequenz fehl. Geben Sie kein Teilergebnis zurück.

Die String-Adapter akzeptieren einen primitiven JavaScript-String. Lesen Sie jedes High-Surrogate `D800–DBFF` mit genau einem folgenden Low-Surrogate `DC00–DFFF`. Für Code-Einheiten `h` und `l` ist der Skalarwert `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Weisen Sie jedes ungepaarte Surrogate an seinem eigenen UTF-16-Index zurück. Alle anderen Einheiten stehen für sich allein. Übergeben Sie einen String direkt an den Adapter, wenn diese Prüfung wichtig ist. Eine vorläufige Umwandlung mit `TextEncoder` kann ein ungepaartes Surrogate bereits ersetzt haben.

Bewahren Sie U+FEFF auch am Anfang, ein wörtliches U+FFFD, U+0000, Steuerzeichen, nicht zugewiesene Skalarwerte und Nichtzeichen. Bewahren Sie Groß- und Kleinschreibung, Abstände und Zeilenenden. Nehmen Sie keine Normalisierung, kein Trimmen, keinen Fehlerersatz, keine typografische Umwandlung, keine Sprachidentifikation und keine Segmentierung in Wörter oder Grapheme vor. CR und LF belegen getrennte Positionen. Die Sequenzen `"é"` und `"e\u0301"` haben jeweils eine beziehungsweise zwei Zellen. In Beispielen in Anführungszeichen gesetzte Escape-Sequenzen bezeichnen dekodierte String-Werte.

### Drei Koordinatensysteme

Eine **Zelle** repräsentiert genau einen Unicode-Skalarwert in logischer Sequenzreihenfolge, unabhängig von Layout oder Schreibrichtung. Eine Glyphe kann mehrere Zellen umfassen. Für `n` Zellen gibt es `n + 1` Grenzen mit den Nummern 0 bis `n`. Ein Intervall `[from,to)` schließt seinen linken Endpunkt ein und seinen rechten aus. Es muss `0 ≤ from ≤ to ≤ n` gelten. Das leere Intervall `[n,n)` ist gültig, auch wenn `n = 0`.

Eine Zelle hat zwei Grenzen, eine davor und eine danach. Wie man `n + 1` liest, beruht auf einer erlernten Konvention. Auch „eine“, „davor“, „danach“ und jedes weitere Wort der Erklärung haben wir gelernt.

Alle Indizes, Offsets und Anzahlen sind ganze Zahlen von 0 bis 9,007,199,254,740,991, vorbehaltlich der jeweils geltenden Sequenzgrenze. Weisen Sie negatives Null, Brüche, nichtendliche Zahlen und implizite Umwandlungen zurück. Byte-Offsets zählen UTF-8-Bytes. UTF-16-Offsets zählen Code-Einheiten.

| Skalarwert, hexadezimal | UTF-8-Breite | UTF-16-Breite |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF oder E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Seien `B(i)` und `U(i)` die Anzahl der Bytes beziehungsweise UTF-16-Einheiten vor Grenze `i`. Beide beginnen bei null. Addieren Sie für jeden Skalarwert am Index `i` die entsprechenden Breiten, um `B(i+1)` und `U(i+1)` zu erhalten. Seine vier Offsets in Reihenfolge sind `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. Sein **Slot** ist das Objekt `{from: i, to: i+1}`. Der Slot hat kein Inhaltsfeld. Alle Bearbeitungen verwenden diese ursprünglichen Skalargrenzen, auch nachdem die Variante ihre Länge geändert hat.

## 3. Datenvertrag

### Gemeinsamer Kopf

Jede Map, Sitzung, Projektion und gespeicherte Historie beginnt mit fünf Feldern. Die Felder erscheinen direkt im Objekt. Es gibt keinen verschachtelten Kopf. Das erste Feld hängt von der Ebene ab.

| Feld in Ausgabereihenfolge | Erforderlicher JSON-Wert |
| --- | --- |
| `protocol` | `"beforeword/1.0"` für Maps oder `"beforeword/transform/1.0"` für die Bearbeitungsebene |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Bei jeder Eingabe hat das Feld `finalMeaningAllowed` den Wert `false`. Nach dieser Regel wird keine endgültige Lesart festgelegt. Der Wert erklärt den Text nicht für falsch. Feldnamen und Werte belegen weder Urheberschaft noch Zustimmung noch die Wahrheit einer Aussage. Der Datensatz behält innerhalb der Sitzung seinen eigenen Kopf mit den Feldern des Kerns. Auch „nach“, „Regel“, „nicht“ und „falsch“ sind erlernte Wörter.

Jedes aufgeführte Objekt hat genau die angegebenen Felder. Arrays sind dicht und geordnet. Verwenden Sie gewöhnliche Daten mit eigenen aufzählbaren Dateneigenschaften. Halten Sie Proxys, Getter und ausführbare Objekte aus der API heraus. Für Referenzbytes geben Sie Schlüssel in der angegebenen Reihenfolge mit ECMAScript `JSON.stringify` ohne Replacer, zusätzlichen Leerraum oder zusätzliche Escapes aus. Kodieren Sie das Ergebnis in UTF-8 ohne führendes BOM der Hülle und ohne abschließenden Zeilenumbruch. Dadurch bleibt jedes U+FEFF innerhalb der Quelle unverändert erhalten. Erweiterte Beispiele verwenden Leerraum zur besseren Lesbarkeit.

Leser prüfen dekodierte Werte und können eine andere Reihenfolge der Objektmitglieder akzeptieren. JSON-Schreibweisen wie `"Я"` und `"\u042F"` dekodieren zum selben Wert. Wo eindeutige Schlüssel erzwungen werden müssen, prüfen Sie sie vor dem Parsen. JavaScript `JSON.parse` behält das letzte Vorkommen.

### Drei Maps

| Konstruktor | Ergebnis | Felder nach dem Kopf |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

Die vollständige Map enthält das exakt dekodierte `source`. Jedes Array hat die Länge `n`. Jede Zelle trägt das nullbasierte `id`, die Einzel-Skalar-Zeichenkette `value`, ihr `codePoint`-Label und die vier Offsets. Schreiben Sie das Label als `U+`, gefolgt von hexadezimalen Ziffern in Großbuchstaben, links mit Nullen auf mindestens vier Stellen aufgefüllt. Die Verkettung jedes `value` in Reihenfolge muss die gesamte Quelle ergeben.

Für Bytes `D0 AF` ist die vollständige Map

```json
{
  "protocol": "beforeword/1.0",
  "status": "RECORD_ONLY",
  "authority": "NONE",
  "finalMeaningAllowed": false,
  "encoding": "UTF-8",
  "source": "Я",
  "cells": [
    {
      "id": 0, "value": "Я", "codePoint": "U+042F",
      "byteStart": 0, "byteEnd": 2, "utf16Start": 0, "utf16End": 1
    }
  ],
  "slots": [{"from": 0, "to": 1}]
}
```

Die Struktur-Map lässt `source` weg. Ihre Zellen enthalten genau `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` in dieser Reihenfolge. Koordinaten und Slots stimmen mit der vollständigen Map überein.

Die kompakte Map speichert pro Skalar in Reihenfolge eine ASCII-Ziffer von `1` bis `4` als eine einzelne Zeichenkette `widths` ohne Trennzeichen. Jede Ziffer gibt die UTF-8-Breite an. Rekonstruieren Sie die Struktur-Map mithilfe der Präfixsummen in §2. Der UTF-16-Zuwachs ist 2 für Ziffer `4` und sonst 1. Erzeugen Sie einen Slot für jede Ziffer. Leere Eingabe ergibt `widths: ""` oder zwei leere Arrays in jeder erweiterten Map, mit `source: ""` in der vollständigen Map.

### Validierung und Byte-Wiederherstellung

Verwenden Sie `isRecordMap(x)`, `isStructureMap(x)` oder `isCompactMap(x)` auf dekodierten Daten. Jedes liefert einen booleschen Wert für genau diese Form. Validieren Sie den Kopf, zulässige Schlüssel und Typen. Prüfen Sie in einer kompakten Map jede Ziffer. Verifizieren Sie in erweiterten Maps beide Array-Längen, jeden Index, jeden Slot und jede aufeinanderfolgende Grenze ab null. Verlangen Sie in einer Struktur-Map Bytebreiten von 1 bis 4 und die passende UTF-16-Breite. Durchlaufen Sie in einer vollständigen Map die Quelle unabhängig, vergleichen Sie jeden Skalar, jedes Label und jede Breite und verlangen Sie, dass die letzte Zelle die Quelle vollständig ausschöpft. Eine reine Formprüfung übersieht feldübergreifende Inkonsistenzen.

`expandStructure` validiert zuerst die kompakte Map. `restore(record)` validiert die vollständige Map erneut, bevor ein frisches `Uint8Array` der Länge `B(n)` allokiert wird. Kodieren Sie jeden Zellenwert der Reihe nach mit der kürzesten UTF-8-Sequenz aus §2. Für einen Mehrbytewert setzen Sie aufeinanderfolgende niedrige Sechser-Bitgruppen von rechts nach links mit Präfix `10` in Fortsetzungsbytes. Stellen Sie den verbleibenden Bits für Breiten 2, 3 oder 4 das Präfix `110`, `1110` oder `11110` voran. Die eindeutig akzeptierte Kodierung jedes Skalars macht eine Byte-für-Byte-Wiederherstellung möglich. Eine Zeichenketteneingabe stellt die UTF-8-Kodierung dieser Zeichenkette wieder her.

Keine der beiden Koordinatenformen kann im Allgemeinen die ursprünglichen Werte liefern. Beide legen Längenmuster offen. Die Validierung prüft die innere Konsistenz. Bestätigen Sie die Identität mit einer getrennt gehaltenen Quelle, indem Sie die wiederhergestellten Bytes mit dieser Quelle vergleichen.

## 4. Bereiche und inverse Nachschlagefunktionen

Verwenden Sie eine frische vollständige oder Struktur-Map oder eine bereits validierte unveränderliche Kopie. Erweitern Sie eine kompakte Map zuerst. Bereichsfunktionen verlassen sich auf die Integrität der Map und validieren sie nicht erneut.

`rangeOf(map, from, to)` gibt ein `Span` mit den Schlüsseln `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` zurück. Die letzten vier Werte sind `B(from)`, `B(to)`, `U(from)`, `U(to)`. An einer Grenze ungleich null lesen Sie das Ende der vorhergehenden Zelle.

`boundaryAt(map, axis, offset)` akzeptiert `"byte"` oder `"utf16"`. Prüfen Sie den Offset gegen die entsprechende Gesamtsumme, einschließlich des Endwerts. Geben Sie bei null 0 zurück. Suchen Sie andernfalls die erste Zelle, deren Ende auf dieser Achse größer oder gleich dem Offset ist. Geben Sie ihren Index plus eins nur bei Gleichheit zurück. Ein innerer Offset schlägt ohne Rundung fehl.

Für `"Я 🍀\r\n"` ist das kompakte Ergebnis `"21411"`. Die letzte Grenze ist 5, bei Byte 9 und UTF-16-Einheit 6.

| Zelle | Skalar | Bytes | UTF-16-Einheiten |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

Das Byteintervall `[3,7)` dekodiert zu derselben Zeichenkette wie der JavaScript-Slice `source.slice(2,4)`. Der UTF-16-Offset 3 fällt innerhalb des Surrogatpaars. Er ist als Grenze ungültig, obwohl die Skalargrenze 3 existiert.

## 5. Reversible Bearbeitungen

### Sitzung und Aktionen

`openBytes(bytes)` und `openText(text)` verwenden dieselben Eingaberegeln wie der Kern. Eine neue Sitzung enthält den vollständigen `record`, ein leeres sortiertes Array `edits`, zwei leere Verlaufsstapel `past` und `future` sowie die Zählwerte null `undoCount` und `redoCount`, in dieser Reihenfolge nach dem Bearbeitungs-Header. Übergeben Sie nur Sitzungen, die vom Modul zurückgegeben wurden. Laden Sie gespeicherte Daten über `deserialize`.

Eine Bearbeitung hat die geordneten Schlüssel `kind`, `from`, `to`, gefolgt von `value` genau dort, wo erforderlich. Ein Entfernungsziel hat nur `from` und `to`. Beide Indizes adressieren immer den ursprünglichen Datensatz.

| `kind` | Erforderliche Ausdehnung | `value` | Ausgabe |
| --- | --- | --- | --- |
| `hide` | `from < to` | Nicht vorhanden | Leere Zeichenkette |
| `slot` | `from < to` | Nicht vorhanden | `[ ___ ]` |
| `replace` | `from < to` | Erforderlich | Bereitgestellte Zeichenkette |
| `insert` | `from = to` | Erforderlich | Bereitgestellte Zeichenkette |

Verlangen Sie für jeden bereitgestellten Wert eine nichtleere, wohlgeformte primitive Zeichenkette. Verwenden Sie `hide`, um nichts auszugeben. Die Konstante `PLACEHOLDER` besteht aus sieben ASCII-Skalaren, hexadezimal `5B 20 5F 5F 5F 20 5D`. Der unausgefüllte Platz des Kerns trägt nur Koordinaten. Die explizite Aktion `slot` gibt den Platzhalter einmal für ihren gesamten Bereich aus. Behalten Sie die Art bei, auch wenn eine Ersetzung `[ ___ ]` buchstabiert oder die Quelle exakt wiederholt. Kein Literal in der Quelle löst eine Bearbeitung aus.

### Atomare Transaktion

`commit(s, {remove, add})` nimmt zwei erforderliche Arrays. Mindestens eines muss ein Element enthalten. Wenden Sie die folgenden Schritte als eine Einheit an.

1. Prüfen Sie die Form der Operation und beider Arrays. Validieren und kopieren Sie zuerst die Ziele in Eingabereihenfolge, dann die eingehenden Bearbeitungen. Prüfen Sie jede Form vor ihren Grenzen, dann die Ausdehnung der Aktion und jeden etwaigen Wert.
2. Sortieren Sie jede Kopie nach aufsteigendem `from`, bei Gleichstand nach aufsteigendem `to`. Ordnen Sie jede Entfernung genau einmal den vorhandenen aktiven Bearbeitungen über beide Endpunkte zu. Fehlende und wiederholte Ziele schlagen fehl, auch wenn dasselbe Ziel in `add` vorkommt.
3. Kombinieren Sie die verbleibenden Bearbeitungen mit den Ergänzungen und sortieren Sie nach derselben Regel. Für jedes aufeinanderfolgende Paar `a, b` weisen Sie `b.from < a.to` oder identische Endpunktpaare zurück. Dies weist sich schneidende Bereiche, eine Einfügung strikt innerhalb eines konsumierten Bereichs und zwei Einfügungen an einem Punkt zurück.
4. Bei Erfolg geben Sie eine neue Sitzung mit diesem Plan, demselben ursprünglichen Datensatz und einem neuen Verlaufseintrag zurück, der die vollständig entfernten und hinzugefügten Bearbeitungen enthält. Leeren Sie den Redo-Stapel der neuen Sitzung. Ein Fehlschlag lässt die gesamte frühere Sitzung ohne Teiländerung verfügbar.

Benachbarte Intervalle sind zulässig. An einer gemeinsamen Grenze ist die Ausgabereihenfolge das linke Intervall, die Einfügung und dann das rechte Intervall. Um mehrere Skalare an einem Punkt einzufügen, übermitteln Sie eine Zeichenkette. Um eine aktive Bearbeitung zu ändern, entfernen Sie ihr exaktes Ziel und fügen Sie die neue Bearbeitung in derselben Transaktion hinzu. Eine erfolgreiche Transaktion zählt als Schritt, auch wenn der projizierte Text identisch bleibt.

### Verlauf

Die Referenzimplementierung friert Maps, Sitzungen, Bearbeitungen, Verlaufsverknüpfungen, Projektionen und ihre Komponentenarrays und -objekte ein. Sie hält keine verborgene aktuelle Sitzung vor. Jeder Stapel ist `null` oder eine Verknüpfung mit `change`, `next`, `depth`. Eine Änderung enthält `removed` und `added`. Die Tiefe ist eins plus der Tiefe der nächsten Verknüpfung, wobei für einen leeren Stapel null verwendet wird. Die Zählwerte entsprechen den jeweiligen Tiefen. Alte Sitzungen bleiben über Verzweigungen hinweg verwendbar.

| Aufruf | Ergebnis |
| --- | --- |
| `apply(s, ...edits)` | Eine Transaktion ohne Entfernungen. Erfordert mindestens eine Bearbeitung. |
| `revert(s, from, to)` | Eine rückgängig zu machende Entfernung des exakten aktiven Ziels. |
| `reset(s)` | Eine rückgängig zu machende Entfernung aller aktiven Bearbeitungen. Gibt `s` unverändert zurück, wenn keine aktiv sind. |
| `undo(s)` | Entfernen Sie die Ergänzungen des letzten Schritts, stellen Sie seine Entfernungen wieder her und verschieben Sie diesen Schritt aus der Vergangenheit in die Zukunft. |
| `redo(s)` | Wenden Sie den nächsten zukünftigen Schritt erneut an und verschieben Sie ihn zurück in die Vergangenheit. |

Bei einem leeren relevanten Stapel gibt `undo` oder `redo` dasselbe Sitzungsobjekt zurück. Ein Zurücksetzen ohne aktive Bearbeitungen bewahrt auch etwaige Redo-Schritte.

## 6. Projektion einer Variante

`project(s)` gibt den Bearbeitungs-Header zurück, gefolgt von `text` und `spans`. Jedes Segment in `spans` hat die geordneten Schlüssel `kind`, `source`, `view`. Sowohl `source` als auch `view` ist ein `Span` wie in §4 angegeben, jeweils auf seiner eigenen Sequenz gemessen. Die ursprüngliche Zeichenkette bleibt in `s.record.source`.

Beginnen Sie mit dem ursprünglichen Cursor bei 0 und allen drei Ansichtsversätzen bei 0. Durchlaufen Sie die sortierten aktiven Bearbeitungen. Geben Sie ein `keep`-Segment für jede nichtleere Lücke zwischen dem Cursor und der nächsten Bearbeitung aus. Kopieren Sie diese Lücke exakt. Geben Sie pro Bearbeitung ein Segment gemäß §5 aus und setzen Sie dann den Cursor auf ihr `to`. Nach der letzten Bearbeitung kopieren Sie einen etwaigen nichtleeren Rest als ein `keep`. Nehmen Sie für jede Ausgabe die ursprünglichen Versätze aus dem Datensatz und erhöhen Sie die Ansichtsversätze um die Skalaranzahl, die UTF-8-Länge und die UTF-16-Länge der ausgegebenen Zeichenkette. Verketten Sie diese Zeichenketten in dieser Reihenfolge, um `text` zu erzeugen.

Beide Sequenzen werden lückenlos abgedeckt. Bewahren Sie die leere Quellspanne für jede Einfügung und die leere Ansichtsspanne für jeden verborgenen Bereich. Halten Sie benachbarte Aktionen getrennt. Eine unveränderte leere Quelle ergibt `text: ""` und `spans: []`.

### Ausgearbeitete Projektion

Beginnen Sie mit denselben fünf Zellen wie in §4. Geben Sie einen Slot für den ersten Skalar aus, fügen Sie ein Ausrufezeichen ein, verbergen Sie das Leerzeichen und ersetzen Sie das Kleeblatt durch `"e\u0301"`. Die Variante ist `"[ ___ ]!e\u0301\r\n"`. Die letzten beiden Spalten zählen Versätze in der Variante.

| Art | Quellskalare | Ansichts-Skalare | Ansichts-Bytes | Ansichts-UTF-16 |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Verschieben einer Grenze zwischen Sequenzen

`mapBoundary(p, axis, offset)` nimmt eine Projektion aus `project` und eine **Skalargrenze** auf `"source"` oder `"view"`. Prüfen Sie die Grenzen auf der angeforderten Seite. Geben Sie `{min, max, exact}` auf der gegenüberliegenden Seite zurück. Hier sind beide Grenzen einschließlich.

Für eine Abfrage `x` durchlaufen Sie jedes Segment, dessen abgefragte Spanne bei oder vor `x` beginnt und bei oder nach `x` endet. Schließen Sie an einer gemeinsamen Grenze beide Nachbarn und alle dort kollabierten Segmente ein. Sei `a,b` die abgefragten Endpunkte und `c,d` die gegenüberliegenden Endpunkte. Verwenden Sie die erste zutreffende Regel.

| Fall | Beitragende Grenzen auf der gegenüberliegenden Seite |
| --- | --- |
| `keep` | Die einzelne Grenze `c + (x - a)` |
| `a = b` | Alle aus `[c,d]` |
| `x = a` | Nur `c` |
| `x = b` | Nur `d` |
| Inneres einer Bearbeitung | Alle aus `[c,d]` |

Nehmen Sie den kleinsten und den größten beigetragenen Wert. Setzen Sie `exact` auf `min === max`. Ohne Segmente wird 0 exakt auf 0 abgebildet. In der obigen Tabelle wird Quellgrenze 1 auf Ansichtsgrenzen 7 bis 8 abgebildet. Ansichtsgrenze 8 wird zurück auf Quellgrenzen 1 bis 2 abgebildet. Ein einzelnes Ergebnis beschreibt nur eine Position. Leiten Sie niemals eine Entsprechung zwischen einzelnen Zeichen innerhalb einer Ersetzung ab, auch nicht bei gleichen Längen.

## 7. Speichern und Wiederherstellen einer Sitzung

`serialize(s)` gibt eine JSON-Zeichenkette zurück, die der Reihe nach den Bearbeitungskopf, `source`, `steps`, `cursor` enthält. Schreiben Sie die ursprüngliche Zeichenkette vollständig aus. Führen Sie angewandte Schritte in der Reihenfolge vom ältesten zum neuesten auf, danach verbleibende Schritte in der Redo-Reihenfolge. Jeder Schritt enthält `remove` und `add`, jeweils wie in §5 sortiert. Schreiben Sie entfernte Bearbeitungen nur als Ziele und Hinzufügungen als vollständige Bearbeitungen. Der Cursor entspricht der Anzahl der angewandten Schritte. Ein Slot, angewandt auf die einzige Zelle von `"Я"`, ergibt

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` erfordert eine primitive Zeichenkette. Parsen Sie das JSON, prüfen Sie den exakten Kopf und die exakte Feldmenge, verlangen Sie ein Array von Schritten und einen gültigen Cursor in `[0, steps.length]`. Öffnen Sie die ursprüngliche Quelle, übernehmen Sie **jeden** Schritt der Reihe nach, einschließlich aller Schritte nach dem Cursor, und machen Sie dann bis zum Cursor rückgängig. Dieselbe Sortierung, die beim Übernehmen gilt, gilt auch beim Import. Ein ungültiger zukünftiger Schritt macht die gesamte Datei ungültig. Eine gültige Datei rekonstruiert die aktiven Bearbeitungen und beide Verlaufsrichtungen.

`originalBytes(s)` ruft `restore(s.record)` auf. Es prüft und kopiert das Original unabhängig von den aktiven Bearbeitungen. Für jede Sitzung kann das Original vor oder nach dem Speichern, erneuten Öffnen, Rückgängigmachen oder Zurücksetzen wiederhergestellt werden.

**Eine gespeicherte Sitzung enthält das Original, verborgene Passagen, ersetzte Werte in beibehaltenen Schritten und für Redo verfügbare Bearbeitungen.** Für einen einfachen Variantenexport exportieren Sie nur `project(s).text`. Im Allgemeinen liefern weder der Text noch die Projektion genügend Daten, um eine Änderung rückgängig zu machen. Verbergen und Ersetzen bieten keine Anonymitätsgarantie. Ein intern konsistenter Verlauf kann dennoch eine andere Quelle beschreiben.

## 8. Fehler

Ein `RecordError` hat ein `code` und ein nullbasiertes `offset`. Seine Meldung ist bei einem Null-Offset nur der Code, sonst `code@offset`. Dieselben Fehler gelten, soweit einschlägig, auch für direkte Aufrufe der Bearbeitungsschicht.

| Code | Zurückweisungsbedingung | Offset |
| --- | --- | --- |
| `INVALID_UTF8` | Erste fehlerhafte Bytefolge, einschließlich überlanger, abgeschnittener, Surrogat- und Bereichsüberschreitungs-Kodierungen | Ihr erstes Byte in der Eingabeansicht |
| `INVALID_UTF16` | Erstes ungepaartes Surrogat in Quelle oder Bearbeitungswert | UTF-16-Index innerhalb dieser Zeichenkette |
| `INVALID_BYTES` | Falscher Ansichtstyp, abgetrennte oder außerhalb der Grenzen liegende Ansicht | `null` |
| `SHARED_BYTES` | Byteansicht mit gemeinsam genutztem Speicher als Grundlage | `null` |
| `INVALID_STRING` | Adapter für Quellzeichenkette erhielt eine nichtprimitive Zeichenkette oder einen anderen Typ | `null` |
| `INVALID_MAP` | Ungültige vollständige Abbildung für Wiederherstellung oder kompakte Abbildung für Erweiterung | `null` |
| `INVALID_RANGE` | Unbekannte Achse, ungültiger Index, umgekehrtes Intervall oder Grenze außerhalb ihrer Sequenz | `null` |
| `NOT_BOUNDARY` | Innerhalb des Bereichs liegender Byte- oder UTF-16-Offset innerhalb eines Skalars in `boundaryAt` | Zurückgewiesener Offset auf dieser Achse |

Ein `TransformError` trägt den Code als Meldung und hat kein Offset-Feld.

| Code | Zurückweisungsbedingung |
| --- | --- |
| `INVALID_EDIT` | Falsche Felder oder Arrays, leere Transaktion, unbekannte Art, inkompatible Ausdehnung, fehlender, leerer, falsch typisierter oder verbotener Wert |
| `MISSING_EDIT` | Entfernungsziel fehlt oder ist wiederholt |
| `OVERLAP` | Der kombinierte Plan verletzt §5 nach den Entfernungen |
| `INVALID_SESSION` | Falscher Eingabetyp, JSON-Syntax, Kopf, Form, Cursor, Quelle oder irgendein ungültiger Schritt beim Import |

Zum Beispiel ist ein leerer Bereich innerhalb der Grenzen für `insert` zulässig und ergibt `INVALID_EDIT` für `hide`. Umgekehrte Endpunkte ergeben `INVALID_RANGE`. Während `deserialize` werden Syntax-, Datensatz- und Transformationsfehler zu `INVALID_SESSION`.

## 9. Konformitätsbeispiele

Führen Sie jeden JavaScript-Block unabhängig mit Node.js 24 aus. Speichern Sie den Block als `example.mjs` neben dem extrahierten Verzeichnis `dist` und führen Sie `node example.mjs` von diesem Stammverzeichnis aus. Die Beispiele verwenden die gebauten Module und die Assertionsbibliothek von Node. Ein erfolgreicher Lauf endet ohne Ausgabe.

### Einen Datensatz neu aufbauen und jede Grenze prüfen

```js
import assert from "node:assert/strict";
import {
  beforeword, fromString, restore, isRecordMap,
  structureOnly, compactStructure, expandStructure,
  rangeOf, boundaryAt
} from "./dist/record.js";

const bytes = Uint8Array.of(0xd0, 0xaf, 32, 0xf0, 0x9f, 0x8d, 0x80, 13, 10);
const m = beforeword(bytes);
assert.deepEqual(m, fromString("Я 🍀\r\n"));
const copy = JSON.parse(JSON.stringify(m));
assert.ok(isRecordMap(copy));
assert.deepEqual(restore(copy), bytes);
const compact = compactStructure(bytes);
assert.equal(compact.widths, "21411");
const geometry = expandStructure(compact);
assert.deepEqual(geometry, structureOnly(bytes));
assert.deepEqual(rangeOf(m, 2, 3), {
  from: 2, to: 3, byteStart: 3, byteEnd: 7, utf16Start: 2, utf16End: 4
});
for (let i = 0; i <= m.cells.length; i++) {
  const edge = rangeOf(geometry, i, i);
  assert.equal(boundaryAt(m, "byte", edge.byteStart), i);
  assert.equal(boundaryAt(m, "utf16", edge.utf16End), i);
}
assert.throws(() => boundaryAt(m, "utf16", 3),
  {code: "NOT_BOUNDARY", offset: 3});
assert.throws(() => beforeword(Uint8Array.of(65, 0xe1, 0x80, 32)),
  {code: "INVALID_UTF8", offset: 1});
assert.throws(() => fromString("🍀\ud800"),
  {code: "INVALID_UTF16", offset: 2});
copy.cells[0].codePoint = "U+42F";
assert.equal(isRecordMap(copy), false);
assert.throws(() => restore(copy), {code: "INVALID_MAP", offset: null});
```

### Eine Bearbeitung überarbeiten und den Redo-Zweig erneut öffnen

```js
import assert from "node:assert/strict";
import {
  openText, apply, commit, undo, redo, reset, revert,
  project, mapBoundary, serialize, deserialize, originalBytes
} from "./dist/index.js";

const source = "Я 🍀\r\n";
const start = openText(source);
const a = apply(start,
  {kind: "replace", from: 2, to: 3, value: "e\u0301"},
  {kind: "hide", from: 1, to: 2},
  {kind: "insert", from: 1, to: 1, value: "!"},
  {kind: "slot", from: 0, to: 1}
);
const p = project(a);
assert.equal(p.text, "[ ___ ]!e\u0301\r\n");
assert.deepEqual(p.spans.map(x => x.kind),
  ["slot", "insert", "hide", "replace", "keep"]);
assert.deepEqual(mapBoundary(p, "source", 1), {min: 7, max: 8, exact: false});
assert.deepEqual(mapBoundary(p, "view", 8), {min: 1, max: 2, exact: false});
assert.throws(() => apply(a, {kind: "insert", from: 1, to: 1, value: "!"}),
  {code: "OVERLAP"});
const b = commit(a, {
  remove: [{from: 0, to: 1}],
  add: [{kind: "replace", from: 0, to: 1, value: "[ ___ ]"}]
});
assert.equal(project(b).text, p.text);
assert.equal(project(b).spans[0].kind, "replace");
const saved = serialize(undo(b));
const c = deserialize(saved);
assert.equal(c.redoCount, 1);
assert.equal(serialize(redo(c)), serialize(b));
assert.deepEqual(originalBytes(c), new TextEncoder().encode(source));
assert.equal(project(reset(c)).text, source);
assert.equal(revert(c, 1, 1).redoCount, 0);
assert.equal(project(start).text, source);
const bad = JSON.parse(saved);
bad.steps[1].add[0].value = "";
assert.throws(() => deserialize(JSON.stringify(bad)), {code: "INVALID_SESSION"});
```

### Prüfungen für eine unabhängige Implementierung

Vergleichen Sie für den Kern alle Feldwerte und die Reihenfolge der Arrays. Vergleichen Sie für byteidentischen Austausch zusätzlich die Serialisierung in §3. Verifizieren Sie die Wiederherstellung für gültige Eingaben und die exakten Zurückweisungspositionen für fehlerhafte Eingaben. Schließen Sie die leere Sequenz, Teilarrays, U+FEFF, U+FFFD, alle Breitenübergänge, kombinierende Zeichen, ergänzende Skalare und eingebettete Steuerzeichen ein. Vergleichen Sie die Expansion mit direkter Konstruktion und testen Sie beide inversen Achsen an jeder Grenze und jedem inneren Offset.

Vergleichen Sie für die Bearbeitungsschicht Text, Segmentreihenfolge und alle sechs Koordinaten auf jeder Seite. Verifizieren Sie atomare Zurückweisung, benachbarte Bereiche, Einfügungen an beiden Enden, Undo und Redo gleichzeitiger Entfernungen und Ergänzungen, Zweigersetzung und Wiedergabe jenseits des Cursors. Das Ausblenden der gesamten nichtleeren Quelle muss eine leere Ansicht hinterlassen, deren einzige Grenze auf `{min: 0, max: n, exact: false}` abbildet. Für eine unveränderte leere Quelle ist das Ergebnis bei 0 `{min: 0, max: 0, exact: true}`. Eine Referenzhistorie, die von `serialize` erzeugt wurde, muss `serialize(deserialize(history))` unverändert überstehen.

## 10. Integrationsgrenzen

Die Module arbeiten im Speicher ohne Wörterbuch, Modell, Gebietsschema, Netzwerk, DOM, Uhr oder Speicherdienst. Die Bytekonstruktion erstellt eine Momentaufnahme und durchsucht die Eingabe. Expandierte Abbildungen belegen eine Zelle und einen Slot pro Skalar. Die kompakte Konstruktion verwendet zusätzlich zur Momentaufnahme und zum Ergebnis auch einen temporären Bytepuffer von höchstens 4,096 Bytes. Das Erstellen, Validieren und Wiederherstellen eines Datensatzes erfordern linearen Aufwand. Auf einer expandierten Abbildung verwendet `rangeOf` konstante Zeit und `boundaryAt` binäre Suche.

Bearbeitungen teilen den ursprünglichen Datensatz und bauen ein sortiertes aktives Array auf. Die Historie speichert Änderungen pro Schritt. Die Kosten der Wiedergabe hängen von allen Zwischenplänen ab. Der Projektionsaufwand umfasst den Ausgabetext und die Segmente. Die Grenzabbildung verwendet binäre Suche und besucht jedes berührte Segment, potenziell alle, wenn Bereiche kollabieren. Laufzeitgrenzen für Arrays, Strings und Speicher gelten. Setzen Sie in der integrierenden Anwendung Grenzen für nicht vertrauenswürdige Eingaben und Historien. Das Protokoll spezifiziert weder Abschneidung noch Seitengröße.

Die Garantie beginnt bei der bereitgestellten Eingabe. Ein Formularsteuerelement, HTML-Parser oder Extraktionsschritt kann eine Zeile bereits verändert haben. Um ursprüngliche Dateibytes zu vergleichen, übergeben Sie diese Bytes direkt. Ein DOM-Textoffset gilt für den exakten Knoten, der für die Quelle verwendet wurde. Eine Seite mit mehreren Knoten benötigt eine separate Abbildung.

Das Leseprotokoll gilt auch für die Sprache dieser Spezifikation. Jede Sprache ist eine erlernte Konvention, einschließlich „Datensatz“, „Quelle“, „exakt“, „Autorität“, des Werts `RECORD_ONLY` im Feld `status` und des Namens „beforeword“. Ein erfolgreicher Vergleich meldet Übereinstimmung nach den angegebenen Regeln. Kein Wort in diesem Bericht wird zu dem, was es benennt.

## Anhalten einer angeforderten Operation

Im Ausgangstext besteht `TRUTH` aus fünf Buchstaben. Im Feld für die Operation bezeichnen dieselben Buchstaben nach den Regeln von `beforeword/guard/1.0` eine unzulässige Anfrage. Dieses optionale Modul prüft das Feld, ohne im Text nach Wörtern zu suchen. Im Ausgangstext besteht `HALT` aus vier Buchstaben. In der Antwort fordert es das aufrufende Programm auf, die angeforderte Operation abzubrechen. „Abbrechen“ zu schreiben und die Operation abzubrechen sind zwei verschiedene Handlungen. Auch „abbrechen“, „Operation“, „fordert“ und alle weiteren Wörter dieser Erklärung sind erlernt.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

Der erste Aufruf gibt einen neuen Eintrag mit unveränderlichen Feldern und ebenfalls unveränderlichen verschachtelten Objekten zurück. Die Feldwerte bleiben `status: "RECORD_ONLY"`, `authority: "NONE"` und `finalMeaningAllowed: false`. Der zweite gibt genau `{"status":"HALT","reason":"DISALLOWED_OPERATION"}` zurück. Dasselbe gilt für `OBJECT`, `FINAL_CONCLUSION` und `AUTHORITY`. Bei einem Abbruch wird kein Teil der Eingabe zurückgegeben. Der Aufrufer muss diese Operation beenden.

Die Anfrage muss genau zwei eigene, aufzählbare Datenfelder haben, `operation` und `record`. Ein fehlendes Feld, ein zusätzliches Feld oder eine unbekannte Operation ergibt `HALT` mit `INVALID_REQUEST`. In einer gültigen Hülle wird eine unzulässige Operation vor der Prüfung des Eintrags gestoppt. Nur `RECORD_ONLY` führt die Kernprüfung `isRecordMap` aus. `null` anstelle des Eintrags, eine Struktur ohne die Quelle, ein geänderter Wert im Kopf des Datensatzes oder eine inkonsistente Koordinate ergibt `HALT` mit `INVALID_RECORD`. Die leere Zeichenkette ist eine gültige Quelle.

Verwenden Sie dekodierte JSON-Daten oder Einträge aus dem Kern. Weisen Sie doppelte Feldnamen beim JSON-Parsen zurück. Ausführbare Objekte und Proxys fallen nicht unter den Vertrag. Ein konsistenter Eintrag kann künstlich hergestellt werden. Die Prüfung stellt weder die Provenienz fest noch, was ein Aufrufer andernorts tut. Jedes Wort in dieser Spezifikation und jeder Operationsname bleiben dem Protokoll unterworfen.

Führen Sie `node guard/test.mjs` aus dem extrahierten Kernel-Verzeichnis aus. Die Datei `guard/schema.json` legt die Struktur von Anfrage und Antwort fest. Der Kern prüft die Beziehungen zwischen den Feldern.

Das Modul lehnt die angeforderte Operation ab. Wer im Test mit HALT antwortet, schreibt vier Buchstaben. Soll die Antwort leer bleiben, ist schon das H zu viel. Jedes Wort dieser Erklärung haben wir gelernt. Auch den Namen beforeword.
