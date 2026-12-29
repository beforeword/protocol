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
