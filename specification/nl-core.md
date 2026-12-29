# Registratiekern

Eén record, één cel voor elke Unicode-scalaire waarde. De kernel bewaart het schrift, markeert de grenzen ervan en laat op elke positie een slot. Hij kent aan geen enkel teken een lezing toe.

> Я

Deze Cyrillische letter beslaat twee UTF-8-bytes en komt overeen met één Unicode-scalar en één UTF-16-code-eenheid. In ‘De kernel bewaart het schrift’ hebben we elk woord geleerd, ook ‘de’, ‘bewaart’ en ‘het’. Het schrijven van ‘bewaart’ voert de bewerking niet uit. We hebben elk woord van deze uitleg geleerd, ook ‘geleerd’ en ‘beforeword’.

Kopieer TRUTH als deel van een regel en de vijf letters blijven in de kopie. Geef TRUTH door als de gevraagde bewerking en de bewaker geeft HALT terug. De spelling blijft gelijk. Het invoerveld verandert.

## Lokaal uitvoeren

[Download de kernel en tests](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Technische specificatie](https://beforeword.xyz/protocol/nl/core/specification/)

Pak de kit uit. Voer vanuit de hoofdmap het voorbeeld en de conformiteitssuite uit met Node.js 18 of later. Geen van beide opdrachten vereist een pakketinstallatie of een netwerkverbinding.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Gebruik Node.js 24 om ook de oorspronkelijke testsuites uit te voeren.

~~~sh
node check.mjs --full
~~~

## Eén teken, drie mappen

Sla dit voorbeeld op als run.mjs naast de map dist en voer node run.mjs uit.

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

De eerste cel heeft deze vorm.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

De coördinatenmap laat de letter en het codepunt weg. De compacte afbeelding geeft de tekenreeks “2” terug. De herstelde bytes zijn 208 en 175. Aan een breedte kun je niet aflezen welke letter is geschreven. Een weergegeven letter kan meerdere cellen gebruiken.

## Omkeerbare bewerkingen

Een afzonderlijke module kan een geselecteerd bereik verbergen, een slot laten, een bewerking ongedaan maken of de invoer herstellen nadat een sessie is opgeslagen. Die past de opgegeven bewerking toe. De kernel kiest nooit een woord voor de lezer. Een opgeslagen sessie behoudt het origineel, met inbegrip van verborgen tekst.

## Reikwijdte

De kernel gebruikt geen woordenboek en maakt voor geen enkel woord een uitzondering. Hij behoudt hoofdletters en kleine letters, normaliseert Unicode niet en verstuurt geen netwerkverzoeken. Het volledige record bevat de oorspronkelijke tekst. Voer de uitvoer opnieuw in als tekst en de kernel verwerkt de letters van RECORD_ONLY, NONE en finalMeaningAllowed net als die van ‘regel’.

[JSON-schema](https://beforeword.xyz/protocol/files/schema.json) · [100 testgevallen](https://beforeword.xyz/protocol/files/vectors.json) · [Tests](https://beforeword.xyz/protocol/nl/tests/)
