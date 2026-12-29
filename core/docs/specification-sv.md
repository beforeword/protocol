# beforeword · Postkartor och reversibla ändringar

Implementationsspecifikation · 29 december 2026 · Release candidate `1.0.0-rc.1`

I [Läsprotokollet](https://beforeword.xyz/protocol/sv/) skiljer sig raderna ”Kirill.” och ”Kirill!” på en position. Varje avslutande skiljetecken upptar en byte. En karta över enbart längder ger samma resultat för båda raderna. En fullständig registrering bevarar skillnaden. Redigeringslagret kan behålla den första raden och visa den andra om anroparen tillhandahåller den ändringen. Ingen av operationerna tillför rösten hos den person som uttalade namnet.

## 1. Omfattning och versioner

| Identifierare | Gäller för | JavaScript-ingångspunkt |
| --- | --- | --- |
| `beforeword/1.0` | Post, koordinater och kompakta koordinater | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Session, projicerad variant och sparad historik | `dist/index.js` · `TRANSFORM` |

Produktversionen är 2.0. De två strängarna ovan identifierar dataformat. Matcha varje sträng exakt, inklusive versalisering. Referenspaketets version är separat. Behåll båda ES-modulerna tillsammans. Den andra importerar den första och återexporterar dess publika API. En implementation av enbart postkartor kan använda den första modulen oberoende.

Kontraktet omfattar sekvensen som tillhandahålls modulen. Alla positioner behandlas lika, inklusive skiljetecken, ordet ”beforeword” och fältnamnen nedan. Kärnan väljer inget avsnitt, tilldelar ingen läsning och föreslår inget värde för en plats. Endast uttryckliga redigeringar ger en variant. Protokollet kräver varken en ändring eller väljer en regel för att läsa en rad som `1 + 1 = 10`.

Följande regler specificerar observerbara resultat. En annan implementation kan använda andra datastrukturer. Detaljer om JavaScript-värden, undantag och objektidentitet specificerar referens-API:t.

## 2. Indata och notation

### Strikt avkodning

En post är en ändlig sekvens av byte i strikt UTF-8. Tom indata är giltig. Bytefunktionerna accepterar en `Uint8Array` med icke-delad underliggande lagring. De kopierar endast den tillhandahållna vyn. Byte 0 är dess första byte, även för en subarray. Att senare ändra indata kan inte ändra ett resultat.

Läs från vänster till höger i lagringsordning. Vid varje startbyte, acceptera exakt en rad i denna tabell. Poster anges hexadecimalt, intervall är inklusive, och ett streck betyder ingen ytterligare byte. Detta är sekvenserna i RFC 3629 §4.

| Första | Andra | Tredje | Fjärde |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC eller EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

För en enskild byte används dess värde. För en flerbytessekvens med längd 2, 3 eller 4, ta de låga 5, 4 respektive 3 bitarna i den första bytenheten. Lägg till de låga 6 bitarna från varje fortsättningsbyte i ordning. Om ingen rad matchar, även vid en trunkerad svans, ska det misslyckas vid startbyten för den sekvensen. Returnera inget partiellt resultat.

Strängadaptrarna accepterar en primitiv JavaScript-sträng. Läs varje högsurrogat `D800–DBFF` tillsammans med exakt en efterföljande lågsurrogat `DC00–DFFF`. För kodenheterna `h` och `l` är skalären `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Avvisa varje oparad surrogat vid dess eget UTF-16-index. Alla andra enheter står ensamma. Skicka en sträng direkt till adaptern när denna kontroll är viktig. En preliminär konvertering med `TextEncoder` kan redan ha ersatt en oparad surrogat.

Bevara U+FEFF även i början, en bokstavlig U+FFFD, U+0000, kontrolltecken, otilldelade skalärer och icke-tecken. Bevara versalisering, mellanrum och radslut. Gör ingen normalisering, trimning, felersättning, typografisk konvertering, språkidentifiering eller segmentering i ord eller grafem. CR och LF upptar separata positioner. Sekvenserna `"é"` och `"e\u0301"` har en respektive två celler. Citerade escape-sekvenser i exempel betecknar avkodade strängvärden.

### Tre koordinatsystem

En **cell** representerar ett Unicode-skalärvärde i logisk sekvensordning, oberoende av layout eller skrivriktning. En glyf kan omfatta flera celler. För `n` celler finns det `n + 1` gränser numrerade 0 till och med `n`. Ett intervall `[from,to)` inkluderar sin vänstra ändpunkt och exkluderar sin högra ändpunkt. Kräv `0 ≤ from ≤ to ≤ n`. Det tomma intervallet `[n,n)` är giltigt, även när `n = 0`.

En cell har två gränser, en före och en efter. Vi har lärt oss att läsa `n + 1` enligt en överenskommelse. Vi har också lärt oss ”en”, ”före”, ”efter” och alla ord som förklarar skrivsättet.

Alla index, offsetar och antal är heltal från 0 till 9 007 199 254 740 991, med förbehåll för den tillämpliga sekvensgränsen. Avvisa negativ nolla, bråk, icke-finita tal och implicita konverteringar. Byteoffsetar räknar UTF-8-byte. UTF-16-offsetar räknar kodenheter.

| Skalär, hexadecimal | UTF-8-bredd | UTF-16-bredd |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF eller E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Låt `B(i)` och `U(i)` räkna byte och UTF-16-enheter före gräns `i`. Båda börjar på noll. För varje skalär vid index `i`, addera motsvarande bredder för att få `B(i+1)` och `U(i+1)`. Dess fyra offsetar i ordning är `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. Dess **plats** är objektet `{from: i, to: i+1}`. Platsen har inget innehållsfält. Alla redigeringar kommer att använda dessa ursprungliga skalärgränser, även efter att varianten har ändrat längd.

## 3. Datakontrakt

### Gemensam huvuddel

Varje karta, session, projektion och sparad historik börjar med fem fält. Fälten ligger direkt i objektet. Det finns ingen kapslad huvuddel. Det första fältet beror på lagret.

| Fält i utdataordning | Obligatoriskt JSON-värde |
| --- | --- |
| `protocol` | `"beforeword/1.0"` för kartor eller `"beforeword/transform/1.0"` för redigeringslagret |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Oavsett indata har fältet `finalMeaningAllowed` värdet `false`. Enligt den regeln fastställs ingen slutgiltig läsning. Värdet förklarar inte texten falsk. Fältens namn och värden fastställer varken vem som skrev texten, om någon samtyckte eller om ett påstående är sant. I sessionen behåller posten sitt eget huvud med fälten från kärnan. Även ”enligt”, ”regeln”, ”inte” och ”falsk” är inlärda ord.

Varje uppräknat objekt har exakt sina angivna fält. Arrayer är täta och ordnade. Använd vanliga data med egna uppräkningsbara dataegenskaper. Håll proxier, getters och exekverbara objekt utanför API:t. För referensbyte ska nycklar avges i den givna ordningen med ECMAScript `JSON.stringify` utan replacer, extra blanksteg eller ytterligare escapes. Koda resultatet i UTF-8 utan inledande BOM-omslag eller avslutande nyrad. Detta lämnar eventuell U+FEFF inuti källan intakt. Utökade exempel använder blanksteg för läsbarhet.

Läsare kontrollerar avkodade värden och kan godta en annan ordning på objektmedlemmar. JSON-stavningar som `"Я"` och `"\u042F"` avkodas till samma värde. Där unika nycklar måste upprätthållas, kontrollera dem före parsning. JavaScript `JSON.parse` behåller den sista förekomsten.

### Tre kartor

| Konstruktor | Resultat | Fält efter huvuddelen |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

Den fullständiga kartan innehåller den exakt avkodade `source`. Varje array har längden `n`. Varje cell bär det nollbaserade `id`, enkelskalärsträngen `value`, dess `codePoint`-etikett och de fyra offsetvärdena. Skriv etiketten som `U+` följt av versala hexadecimala siffror, vänsterutfyllda med nollor till minst fyra siffror. Att sammanfoga varje `value` i ordning måste ge hela källan.

För byte `D0 AF` är den fullständiga kartan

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

Strukturkartan utelämnar `source`. Dess celler innehåller exakt `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` i den ordningen. Koordinater och slotar överensstämmer med den fullständiga kartan.

Den kompakta kartan lagrar en ASCII-siffra från `1` till och med `4` per skalär, i ordning, som en enda sträng `widths` utan avskiljare. Varje siffra anger UTF-8-bredden. Återskapa strukturkartan med prefixsummorna i §2. UTF-16-ökningen är 2 för siffran `4` och annars 1. Generera en slot för varje siffra. Tom indata ger `widths: ""`, eller två tomma arrayer i endera utökad karta, med `source: ""` i den fullständiga kartan.

### Validering och byteåtervinning

Använd `isRecordMap(x)`, `isStructureMap(x)` eller `isCompactMap(x)` på avkodade data. Var och en returnerar ett booleskt värde för just den formen. Validera huvuddelen, tillåtna nycklar och typer. I en kompakt karta ska varje siffra inspekteras. I utökade kartor ska båda arraylängderna, varje index, varje slot och varje sammanhängande gräns från noll verifieras. I en strukturkarta krävs bytebredder från 1 till 4 och den matchande UTF-16-bredden. I en fullständig karta ska källan genomlöpas oberoende, varje skalär, etikett och bredd jämföras, och den sista cellen måste förbruka hela källan. Enbart en formkontroll missar inkonsekvenser mellan fält.

`expandStructure` validerar först den kompakta kartan. `restore(record)` omvaliderar den fullständiga kartan innan en ny `Uint8Array` med längden `B(n)` allokeras. Koda varje cellvärde i ordning med den kortaste UTF-8-sekvensen i §2. För ett flerbytevärde, lägg successiva låga sexbitarsgrupper i fortsättningsbyte från höger till vänster med prefixet `10`. Prefixera de återstående bitarna med `110`, `1110` eller `11110` för bredderna 2, 3 eller 4. Den unika godtagna kodningen av varje skalär gör byte-för-byte-återvinning möjlig. En strängindata återvinner UTF-8-kodningen av den strängen.

Ingen av koordinatformerna kan i allmänhet tillhandahålla originalvärdena. Båda blottlägger längdmönster. Validering kontrollerar intern konsistens. Bekräfta identitet med en separat hållen källa genom att jämföra de återvunna byten med den källan.

## 4. Intervall och inversa uppslagningar

Använd en ny fullständig karta eller strukturkarta, eller en redan validerad oföränderlig kopia. Expandera först en kompakt karta. Intervallfunktioner förlitar sig på kartans integritet och omvaliderar den inte.

`rangeOf(map, from, to)` returnerar en `Span` med nycklarna `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. De sista fyra värdena är `B(from)`, `B(to)`, `U(from)`, `U(to)`. Vid en gräns som inte är noll läses den föregående cellens slut.

`boundaryAt(map, axis, offset)` tar `"byte"` eller `"utf16"`. Kontrollera offsetvärdet mot motsvarande total, inklusive. Returnera 0 vid noll. Annars hitta den första cell vars slut på den axeln är större än eller lika med offsetvärdet. Returnera dess index plus ett endast vid likhet. Ett inre offsetvärde underkänns utan avrundning.

För `"Я 🍀\r\n"` är det kompakta resultatet `"21411"`. Den sista gränsen är 5, vid byte 9 och UTF-16-enhet 6.

| Cell | Skalär | Byte | UTF-16-enheter |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

Byteintervallet `[3,7)` avkodas till samma sträng som JavaScript-slicen `source.slice(2,4)`. UTF-16-offset 3 faller inuti surrogatparet. Det är ogiltigt som gräns trots att skalärgräns 3 finns.

## 5. Reversibla redigeringar

### Session och åtgärder

`openBytes(bytes)` och `openText(text)` tillämpar samma indataregler som kärnan. En ny session innehåller hela `record`, en tom sorterad array `edits`, två tomma historikstackar `past` och `future`, samt nollräkningarna `undoCount` och `redoCount`, i den ordningen efter redigeringshuvudet. Skicka bara vidare sessioner som returneras av modulen. Läs in sparade data via `deserialize`.

En redigering har de ordnade nycklarna `kind`, `from`, `to`, följt av `value` exakt där det krävs. Ett borttagningsmål har bara `from` och `to`. Båda indexen adresserar alltid den ursprungliga posten.

| `kind` | Krävd utsträckning | `value` | Utdata |
| --- | --- | --- | --- |
| `hide` | `from < to` | Saknas | Tom sträng |
| `slot` | `from < to` | Saknas | `[ ___ ]` |
| `replace` | `from < to` | Krävs | Tillhandahållen sträng |
| `insert` | `from = to` | Krävs | Tillhandahållen sträng |

Kräv en icke-tom, välformad primitiv sträng för varje tillhandahållet värde. Använd `hide` för att inte avge något. Konstanten `PLACEHOLDER` är sju ASCII-skalärer, i hex `5B 20 5F 5F 5F 20 5D`. Kärnans ofyllda plats bär bara koordinater. Den explicita åtgärden `slot` avger platshållaren en gång för hela sitt intervall. Bevara typen även om en ersättning stavas `[ ___ ]` eller upprepar källan exakt. Ingen literal i källan utlöser en redigering.

### Atomär transaktion

`commit(s, {remove, add})` tar två obligatoriska arrayer. Minst en måste innehålla ett objekt. Tillämpa följande steg som en enda enhet.

1. Kontrollera operationens form och båda arrayerna. Validera och kopiera målen i inmatningsordning, därefter de inkommande redigeringarna. Kontrollera varje form före dess gränser, kontrollera sedan åtgärdens utsträckning och eventuellt värde.
2. Sortera varje kopia efter stigande `from`, med stigande `to` som skiljeregel. Matcha varje borttagning exakt en gång mot de befintliga aktiva redigeringarna med båda ändpunkterna. Saknade och upprepade mål underkänns, även om samma mål förekommer i `add`.
3. Kombinera de återstående redigeringarna med tilläggen och sortera enligt samma regel. För varje på varandra följande par `a, b`, underkänn `b.from < a.to` eller identiska ändpunktspar. Detta underkänner skärande intervall, en infogning strikt inuti ett konsumerat intervall och två infogningar i samma punkt.
4. Vid framgång returneras en ny session med den planen, samma ursprungliga post och en ny historikpost som innehåller de fullständiga borttagna och tillagda redigeringarna. Töm den nya sessionens omstack. Ett fel lämnar hela den tidigare sessionen tillgänglig utan partiell ändring.

Intilliggande intervall är tillåtna. Vid en gemensam gräns är ordningen i utdata det vänstra intervallet, infogningen och sedan det högra intervallet. För att infoga flera skalärer i en punkt, skicka en sträng. För att ändra en aktiv redigering, ta bort dess exakta mål och lägg till den nya redigeringen i samma transaktion. En lyckad transaktion räknas som ett steg även när den projicerade texten förblir identisk.

### Historik

Referensimplementationen fryser mappar, sessioner, redigeringar, historiklänkar, projektioner och deras ingående arrayer och objekt. Den behåller ingen dold aktuell session. Varje stack är `null` eller en länk med `change`, `next`, `depth`. En ändring innehåller `removed` och `added`. Djupet är ett plus nästa länks djup, med noll för en tom stack. Räkningarna är lika med respektive djup. Gamla sessioner förblir användbara över grenar.

| Anrop | Resultat |
| --- | --- |
| `apply(s, ...edits)` | En transaktion utan borttagningar. Kräver minst en redigering. |
| `revert(s, from, to)` | En ångringsbar borttagning av det exakta aktiva målet. |
| `reset(s)` | En ångringsbar borttagning av alla aktiva redigeringar. Returnerar `s` oförändrad när inga är aktiva. |
| `undo(s)` | Ta bort det senaste stegets tillägg, återställ dess borttagningar och flytta det steget från dåtid till framtid. |
| `redo(s)` | Tillämpa nästa framtida steg på nytt och flytta tillbaka det till dåtid. |

Om motsvarande stack är tom returnerar `undo` eller `redo` samma sessionsobjekt. En återställning utan aktiva redigeringar bevarar också eventuella omsteg.

## 6. Projicera en variant

`project(s)` returnerar redigeringshuvudet följt av `text` och `spans`. Varje segment i `spans` har ordnade nycklar `kind`, `source`, `view`. Både `source` och `view` är ett `Span` enligt specifikationen i §4, vart och ett mätt på sin egen sekvens. Den ursprungliga strängen ligger kvar i `s.record.source`.

Börja med den ursprungliga markören vid 0 och alla tre vyförskjutningar vid 0. Gå igenom de sorterade aktiva redigeringarna. Avge ett `keep`-segment för varje icke-tomt mellanrum mellan markören och nästa redigering. Kopiera det mellanrummet exakt. Avge ett segment per redigering enligt §5 och sätt sedan markören till dess `to`. Efter den sista redigeringen kopieras eventuell icke-tom svans som ett enda `keep`. För varje avgivning tas ursprungsförskjutningarna från posten och vyförskjutningarna flyttas fram med skalärantalet, UTF-8-längden och UTF-16-längden för den avgivna strängen. Sammanfoga dessa strängar i ordning för att skapa `text`.

Båda sekvenserna täcks sammanhängande. Bevara det tomma källintervallet för varje infogning och det tomma vyintervallet för varje dolt intervall. Håll intilliggande åtgärder åtskilda. En oförändrad tom källa ger `text: ""` och `spans: []`.

### Genomarbetad projektion

Börja med samma fem celler som i §4. Avge en plats för den första skalären, infoga ett utropstecken, dölj blanksteget och ersätt klövern med `"e\u0301"`. Varianten är `"[ ___ ]!e\u0301\r\n"`. De två sista kolumnerna räknar förskjutningar i varianten.

| Typ | Källskalärer | Vyskalärer | Vybyte | Vy-UTF-16 |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Flytta en gräns mellan sekvenser

`mapBoundary(p, axis, offset)` tar en projektion från `project` och en **skalärgräns** på `"source"` eller `"view"`. Kontrollera gränser på den begärda sidan. Returnera `{min, max, exact}` på den motsatta sidan. Här är båda gränserna inklusive.

För en fråga `x`, gå igenom varje segment vars efterfrågade intervall börjar vid eller före `x` och slutar vid eller efter `x`. Inkludera båda grannarna vid en gemensam gräns och alla kollapsade segment där. Låt `a,b` vara de efterfrågade ändpunkterna och `c,d` de motsatta ändpunkterna. Använd den första tillämpliga regeln.

| Fall | Bidragande gränser på den motsatta sidan |
| --- | --- |
| `keep` | Den enda gränsen `c + (x - a)` |
| `a = b` | Alla i `[c,d]` |
| `x = a` | Endast `c` |
| `x = b` | Endast `d` |
| Inre av en redigering | Alla i `[c,d]` |

Ta det minsta och största bidragna värdet. Sätt `exact` till `min === max`. Utan segment avbildas 0 till 0 exakt. I tabellen ovan avbildas källgräns 1 till vygränserna 7 till 8. Vygräns 8 avbildas tillbaka till källgränserna 1 till 2. Ett enskilt resultat beskriver bara en position. Dra aldrig slutsatser om motsvarighet mellan enskilda tecken inuti en ersättning, inte ens vid lika längder.

## 7. Spara och återställa en session

`serialize(s)` returnerar en JSON-sträng som innehåller redigeringshuvudet, `source`, `steps`, `cursor` i den ordningen. Skriv den ursprungliga strängen i sin helhet. Lista tillämpade steg med det äldsta först, därefter återstående steg i ordning för gör om. Varje steg innehåller `remove` och `add`, vardera sorterade som i §5. Skriv borttagna redigeringar endast som mål och tillägg som fullständiga redigeringar. Markören är lika med antalet tillämpade steg. En plats tillämpad på den enda cellen i `"Я"` ger

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` kräver en primitiv sträng. Tolka JSON, verifiera det exakta huvudet och fältuppsättningen, kräv en matris med steg och en giltig markör i `[0, steps.length]`. Öppna den ursprungliga källan, verkställ **varje** steg i följd, inklusive alla steg efter markören, och ångra sedan tillbaka till markören. Samma sortering som gäller vid verkställande gäller också vid import. Ett ogiltigt framtida steg gör hela filen ogiltig. En giltig fil återskapar de aktiva redigeringarna och historiken i båda riktningarna.

`originalBytes(s)` anropar `restore(s.record)`. Den kontrollerar och kopierar originalet oavsett de aktiva redigeringarna. För varje session kan originalet återställas före eller efter sparande, återöppning, ångra eller återställning.

**En sparad session innehåller originalet, dolda passager, ersatta värden i bevarade steg och redigeringar som är tillgängliga för gör om.** För en enkel variant exportera endast `project(s).text`. I allmänhet ger varken texten eller projektionen tillräckliga data för att återställa en ändring baklänges. Döljning och ersättning ger ingen garanti för anonymitet. En internt konsekvent historik kan ändå beskriva en annan källa.

## 8. Fel

En `RecordError` har en `code` och en nollbaserad `offset`. Dess meddelande är enbart koden för en null-förskjutning, annars `code@offset`. Samma fel gäller för direkta anrop till redigeringslagret där det är relevant.

| Kod | Avvisningsvillkor | Förskjutning |
| --- | --- | --- |
| `INVALID_UTF8` | Första felbildade bytesekvensen, inklusive överlång, trunkerad, surrogat- och utanför-intervallet-kodning | Dess första byte i indatavyn |
| `INVALID_UTF16` | Första oparade surrogaten i källa eller redigeringsvärde | UTF-16-index inom den strängen |
| `INVALID_BYTES` | Fel vytyp, frånkopplad eller vy utanför gränserna | `null` |
| `SHARED_BYTES` | Bytevy med delad lagring som underlag | `null` |
| `INVALID_STRING` | Källsträngsadaptern tog emot en icke-primitiv sträng eller en annan typ | `null` |
| `INVALID_MAP` | Ogiltig fullständig avbildning för återställning eller kompakt avbildning för expansion | `null` |
| `INVALID_RANGE` | Okänd axel, ogiltigt index, omvänt intervall eller gräns utanför sin sekvens | `null` |
| `NOT_BOUNDARY` | Byte- eller UTF-16-förskjutning inom intervallet inne i en skalär i `boundaryAt` | Avvisad förskjutning på den axeln |

En `TransformError` bär koden som sitt meddelande och har inget förskjutningsfält.

| Kod | Avvisningsvillkor |
| --- | --- |
| `INVALID_EDIT` | Fel fält eller matriser, tom transaktion, okänd sort, inkompatibel utsträckning, saknat, tomt, feltypat eller förbjudet värde |
| `MISSING_EDIT` | Borttagningsmål saknas eller upprepas |
| `OVERLAP` | Den kombinerade planen bryter mot §5 efter borttagningar |
| `INVALID_SESSION` | Fel indatatyp, JSON-syntax, huvud, form, markör, källa eller något ogiltigt steg under import |

Till exempel är ett tomt intervall inom gränserna tillåtet för `insert` och ger `INVALID_EDIT` för `hide`. Omvända ändpunkter ger `INVALID_RANGE`. Under `deserialize` blir syntax-, post- och transformationsfel till `INVALID_SESSION`.

## 9. Exempel på överensstämmelse

Kör varje JavaScript-block oberoende med Node.js 24. Spara blocket som `example.mjs` bredvid den extraherade katalogen `dist` och kör `node example.mjs` från den roten. Exemplen använder de byggda modulerna och Nodes assertionsbibliotek. En lyckad körning avslutas utan utdata.

### Bygg upp en post igen och kontrollera varje gräns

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

### Revidera en redigering och öppna om grenen för gör om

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

### Kontroller för en oberoende implementation

För kärnan ska alla fältvärden och arrayordningen jämföras. För byteidentiskt utbyte ska serialiseringen i §3 dessutom jämföras. Verifiera återställning för giltig indata och exakta avvisningspositioner för felaktig indata. Ta med den tomma sekvensen, delarrayer, U+FEFF, U+FFFD, alla breddövergångar, kombinerande tecken, supplementära skalärer och inbäddade styrtecken. Jämför expansion med direkt konstruktion och testa båda inversa axlarna vid varje gräns och varje inre offset.

För redigeringslagret ska text, segmentordning och alla sex koordinater på varje sida jämföras. Verifiera atomisk avvisning, angränsande intervall, infogningar i båda ändar, ångra och gör om av samtidiga borttagningar och tillägg, grenersättning och uppspelning bortom markören. Att dölja hela den icke-tomma källan måste lämna en tom vy vars enda gräns avbildas till `{min: 0, max: n, exact: false}`. För en oförändrad tom källa är resultatet vid 0 `{min: 0, max: 0, exact: true}`. En referenshistorik som producerats av `serialize` måste överleva `serialize(deserialize(history))` oförändrad.

## 10. Integrationsgränser

Modulerna arbetar i minnet utan ordbok, modell, språkversion, nätverk, DOM, klocka eller lagringstjänst. Bytekonstruktion tar en ögonblicksbild och skannar indata. Expanderade avbildningar allokerar en cell och en plats per skalär. Kompakt konstruktion använder också en temporär bytebuffert på högst 4 096 byte utöver ögonblicksbilden och resultatet. Att bygga, validera och återställa en post kräver linjärt arbete. På en expanderad avbildning använder `rangeOf` konstant tid och `boundaryAt` använder binärsökning.

Redigeringar delar den ursprungliga posten och bygger en sorterad aktiv array. Historiken lagrar ändringar per steg. Kostnaden för uppspelning beror på alla mellanliggande planer. Projektionsarbetet omfattar utdata-texten och segmenten. Gränsavbildning använder binärsökning och besöker varje berörande segment, potentiellt dem alla när intervall kollapsar. Körtidsgränser för arrayer, strängar och minne gäller. Sätt gränser för opålitliga indata och historiker i den integrerande applikationen. Protokollet anger ingen trunkering eller sidstorlek.

Garantin börjar vid den tillhandahållna indatan. En formulärkontroll, HTML-tolk eller extraheringssteg kan redan ha ändrat en rad. För att jämföra ursprungliga filbyte ska dessa byte skickas direkt. En DOM-textoffset gäller för den exakta nod som används för källan. En sida med flera noder behöver en separat avbildning.

Läsprotokollet gäller också språket i denna specifikation. Hela språket är en inlärd konvention, inklusive ”post”, ”källa”, ”exakt”, ”auktoritet”, värdet `RECORD_ONLY` i fältet `status` och namnet ”beforeword”. En lyckad jämförelse rapporterar samstämmighet enligt de angivna reglerna. Inget ord i den rapporten blir det som det betecknar.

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
