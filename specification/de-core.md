# Protokollkern

Ein Datensatz mit einer Zelle pro Unicode-Skalarwert. Der Kern bewahrt die Schrift, markiert ihre Grenzen und lässt an jeder Position einen Platz. Er weist keinem Zeichen eine Lesart zu.

> Я

Dieser kyrillische Buchstabe belegt zwei UTF-8-Bytes und entspricht einem Unicode-Skalarwert und einer UTF-16-Codeeinheit. In „Der Kern bewahrt die Schrift“ ist jedes Wort erlernt, auch „der“, „bewahrt“ und „die“. Wer „bewahrt“ schreibt, führt damit die bezeichnete Operation noch nicht aus. Das gilt für jedes Wort dieser Erklärung, auch für „erlernt“ und „beforeword“.

Kopiere TRUTH als Teil einer Zeile, und die fünf Buchstaben bleiben in der Kopie. Übergib TRUTH als verlangte Operation, und der Wächter gibt HALT zurück. Die Schreibweise bleibt gleich. Das Eingabefeld ändert sich.

## Lokal ausführen

[Kernel und Tests herunterladen](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Technische Spezifikation](https://beforeword.xyz/protocol/de/core/specification/)

Entpacken Sie das Paket. Führen Sie vom Stammverzeichnis des Pakets aus das Beispiel und die Konformitätssuite mit Node.js 18 oder neuer aus. Keiner der beiden Befehle benötigt eine Paketinstallation oder eine Netzwerkverbindung.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Verwenden Sie Node.js 24, um auch die ursprünglichen Testsuiten auszuführen.

~~~sh
node check.mjs --full
~~~

## Ein Zeichen, drei Abbildungen

Speichern Sie dieses Beispiel als run.mjs im selben Verzeichnis wie der Ordner dist und führen Sie node run.mjs aus.

~~~js
import { beforeword, structureOnly, compactStructure, restore }
  from './dist/record.js'

const input = new TextEncoder().encode('Я')
const record = beforeword(input)
console.log(record.cells[0])
console.log(structureOnly(input).cells[0])
console.log(compactStructure(input).widths)
console.log(restore(record))
~~~

Die erste Zelle hat diese Form.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

Die Koordinatenabbildung lässt den Buchstaben und den Codepunkt weg. Die kompakte Abbildung gibt die Zeichenkette „2“ zurück. Die wiedergewonnenen Bytes sind 208 und 175. An einer Breite lässt sich nicht erkennen, welcher Buchstabe geschrieben wurde. Ein angezeigter Buchstabe kann mehrere Zellen verwenden.

## Umkehrbare Operationen

Ein separates Modul kann einen ausgewählten Bereich verbergen, einen Platz lassen, eine Bearbeitung rückgängig machen oder die Eingabe wiederherstellen, nachdem eine Sitzung gespeichert wurde. Es wendet die bereitgestellte Operation an. Der Kern wählt niemals ein Wort für den Leser. Eine gespeicherte Sitzung behält das Original bei, einschließlich jedes verborgenen Textes.

## Geltungsbereich

Der Kern verwendet keine Wörterbücher und macht für kein Wort eine Ausnahme. Er erhält die Groß- und Kleinschreibung, führt keine Unicode-Normalisierung durch und sendet keine Netzwerkanfragen. Der vollständige Datensatz enthält den Originaltext. Gibt man die Ausgabe als Text wieder ein, behandelt der Kern die Buchstaben von RECORD_ONLY, NONE und finalMeaningAllowed genau wie die des Wortes „Regel“.

[JSON-Schema](https://beforeword.xyz/protocol/files/schema.json) · [100 Testfälle](https://beforeword.xyz/protocol/files/vectors.json) · [Tests](https://beforeword.xyz/protocol/de/tests/)
