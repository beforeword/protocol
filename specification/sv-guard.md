## Stoppa en begärd operation

I källtexten består `TRUTH` av fem bokstäver. I operationsfältet anger samma bokstäver en begäran som reglerna i `beforeword/guard/1.0` förbjuder. Den här valfria modulen kontrollerar fältet utan att söka efter ord i texten. I källan består `HALT` av fyra bokstäver. I svaret instruerar koden det anropande programmet att avbryta den begärda åtgärden. Att skriva ”avbryt” och att avbryta åtgärden är olika handlingar. Även ”avbryt”, ”åtgärden” och alla ord i förklaringen har vi lärt oss.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

Det första anropet returnerar en ny, djupt fryst post. Fältens värden förblir `status: "RECORD_ONLY"`, `authority: "NONE"` och `finalMeaningAllowed: false`. Det andra returnerar exakt `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. Samma stopp gäller för `OBJECT`, `FINAL_CONCLUSION` och `AUTHORITY`. Inget stopp returnerar någon del av indata. Anroparen måste avsluta den operationen.

Begäran måste ha exakt två egna, uppräkningsbara datafält, `operation` och `record`. Ett saknat fält, ett extra fält eller en okänd operation ger `HALT` med `INVALID_REQUEST`. I ett giltigt omslag stoppas en otillåten operation före postvalidering. Endast `RECORD_ONLY` kör kärnkontrollen `isRecordMap`. `null` i stället för posten, en struktur utan källan, ett ändrat värde i posthuvudet eller en inkonsekvent koordinat ger `HALT` med `INVALID_RECORD`. Den tomma strängen är en giltig källa.

Använd avkodade JSON-data eller poster från kärnan. Avvisa dubbla fältnamn vid parsning av JSON. Körbara objekt och proxier ligger utanför kontraktet. En konsekvent post kan fabriceras. Kontrollen fastställer varken proveniens eller vad en anropare gör på annat håll. Varje ord i denna specifikation och varje operationsnamn förblir underställt protokollet.

Kör `node guard/test.mjs` från den extraherade kärnkatalogen. Filen `guard/schema.json` anger formerna för begäran och svar. Kärnan kontrollerar relationerna mellan fälten.

Modulen avvisar den begärda åtgärden. Den som svarar HALT i testet skriver fyra bokstäver. Ska svaret vara tomt är redan den första bokstaven H en för mycket. Vi har lärt oss vartenda ord i den här förklaringen. Även namnet beforeword.
