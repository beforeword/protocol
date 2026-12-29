# Kärnan för teckenregistrering

En post, en cell för varje Unicode-skalärvärde. Kärnan bevarar skriften, markerar dess gränser och lämnar en plats vid varje position. Den tilldelar inget tecken någon tolkning.

> Я

Denna kyrilliska bokstav tar två byte i UTF-8 och motsvarar ett skalärvärde i Unicode och en kodenhet i UTF-16. I ”Kärnan bevarar skriften” har vi lärt oss varje ord, även ”bevarar”. Att skriva ”bevarar” utför inte åtgärden. Detsamma gäller alla ord i den här förklaringen, även ”lärt” och ”beforeword”.

Kopiera TRUTH som del av en rad så förblir de fem bokstäverna i kopian. Skicka TRUTH som den begärda operationen och spärren returnerar HALT. Stavningen förblir densamma. Inmatningsfältet ändras.

## Kör lokalt

[Ladda ner kärnan och testerna](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Teknisk specifikation](https://beforeword.xyz/protocol/sv/core/specification/)

Packa upp paketet. Kör exemplet och konformitetssviten från rotkatalogen med Node.js 18 eller senare. Inget av kommandona kräver paketinstallation eller nätverksanslutning.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Använd Node.js 24 för att också köra de ursprungliga testsviterna.

~~~sh
node check.mjs --full
~~~

## Ett tecken, tre avbildningar

Spara detta exempel som run.mjs bredvid mappen dist och kör node run.mjs.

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

Den första cellen har denna form.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

Koordinatkartan utelämnar bokstaven och kodpunkten. Den kompakta kartan returnerar strängen ”2”. De återställda bytena är 208 och 175. En bredd kan inte tala om för dig vilken bokstav som skrevs. En visad bokstav kan använda flera celler.

## Reversibla operationer

En separat modul kan dölja ett valt intervall, lämna en plats, ångra en redigering eller återställa indata efter att en session har sparats. Den tillämpar den angivna operationen. Kärnan väljer aldrig något ord åt läsaren. En sparad session behåller originalet, inklusive eventuell dold text.

## Omfattning

Kärnan använder inga ordböcker och gör inga undantag för enskilda ord. Den bevarar stora och små bokstäver utan Unicode-normalisering eller nätverksanrop. Den fullständiga posten innehåller originaltexten. Om resultatet matas in igen som text behandlas bokstäverna i RECORD_ONLY, NONE och finalMeaningAllowed precis som bokstäverna i ”regel”.

[JSON-schema](https://beforeword.xyz/protocol/files/schema.json) · [100 testfall](https://beforeword.xyz/protocol/files/vectors.json) · [Tester](https://beforeword.xyz/protocol/sv/tests/)
