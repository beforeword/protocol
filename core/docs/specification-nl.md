# beforeword · Recordmaps en omkeerbare bewerkingen

Implementatiespecificatie · 29 december 2026 · Release candidate `1.0.0-rc.1`

In het [Leesprotocol](https://beforeword.xyz/protocol/nl/) verschillen de regels “Kirill.” en “Kirill!” op 1 positie. Elk afsluitend leesteken neemt 1 byte in. Een kaart van alleen lengtes geeft voor beide regels hetzelfde resultaat. Een volledig record bewaart het verschil. De bewerkingslaag kan de eerste regel behouden en de tweede tonen als de aanroeper die wijziging aanlevert. Geen van beide handelingen levert de stem van de persoon die de naam uitsprak.

## 1. Reikwijdte en versies

| Identifier | Van toepassing op | JavaScript-ingangspunt |
| --- | --- | --- |
| `beforeword/1.0` | Record, coördinaten en compacte coördinaten | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Sessie, geprojecteerde variant en opgeslagen geschiedenis | `dist/index.js` · `TRANSFORM` |

De productversie is 2.0. De 2 tekenreeksen hierboven identificeren gegevensindelingen. Laat elke tekenreeks exact overeenkomen, inclusief hoofdlettergebruik. De versie van het referentiepakket staat daar los van. Houd beide ES-modules bij elkaar. De tweede importeert de eerste en exporteert diens publieke API opnieuw. Een implementatie van alleen recordkaarten kan de eerste module zelfstandig gebruiken.

Het contract dekt de reeks die aan de module wordt geleverd. Alle posities krijgen dezelfde behandeling, inclusief leestekens, het woord “beforeword” en de veldnamen hieronder. De kern kiest geen passage, kent geen lezing toe en stelt geen waarde voor een slot voor. Alleen expliciete bewerkingen leveren een variant op. Het protocol vereist noch een wijziging, noch kiest het een regel voor het lezen van een regel zoals `1 + 1 = 10`.

De volgende regels specificeren waarneembare resultaten. Een andere implementatie mag andere gegevensstructuren gebruiken. Details over JavaScript-waarden, uitzonderingen en objectidentiteit specificeren de referentie-API.

## 2. Invoer en notatie

### Strikte decodering

Een record is een eindige reeks bytes in strikte UTF-8. Lege invoer is geldig. De bytefuncties accepteren een `Uint8Array` met niet-gedeelde opslag als ondergrond. Ze kopiëren alleen de aangeleverde view. Byte 0 is de eerste byte daarvan, ook voor een subarray. Latere wijziging van de invoer kan een resultaat niet veranderen.

Lees van links naar rechts in opslagvolgorde. Accepteer bij elke beginbyte exact 1 rij uit deze tabel. Ingangen zijn hexadecimaal, bereiken zijn inclusief en een streepje betekent geen verdere byte. Dit zijn de reeksen in RFC 3629 §4.

| Eerste | Tweede | Derde | Vierde |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC of EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

Gebruik voor 1 enkele byte de waarde ervan. Neem voor een multibytereeks met lengte 2, 3 of 4 respectievelijk de lage 5, 4 of 3 bits van de eerste byte. Voeg daarna de lage 6 bits van elke vervolgbyte in volgorde toe. Als geen rij overeenkomt, ook bij een afgeknot einde, faal dan op de beginbyte van die reeks. Geef geen gedeeltelijk resultaat terug.

De tekenreeksadapters accepteren een primitieve JavaScript-tekenreeks. Lees elke hoge surrogaatcode-eenheid `D800–DBFF` met exact 1 volgende lage surrogaatcode-eenheid `DC00–DFFF`. Voor code-eenheden `h` en `l` is de scalair `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Verwerp elke niet-gepaarde surrogaatcode-eenheid op de eigen UTF-16-index. Alle andere eenheden staan op zichzelf. Geef een tekenreeks rechtstreeks door aan de adapter wanneer deze controle van belang is. Een voorafgaande omzetting met `TextEncoder` kan een niet-gepaarde surrogaatcode-eenheid al hebben vervangen.

Behoud U+FEFF ook aan het begin, een letterlijke U+FFFD, U+0000, stuurtekens, niet-toegewezen scalairen en noncharacters. Behoud hoofdlettergebruik, spatiëring en regeleinden. Voer geen normalisatie, trimming, foutsubstitutie, typografische omzetting, taalidentificatie of segmentatie in woorden of grafemen uit. CR en LF nemen afzonderlijke posities in. De reeksen `"é"` en `"e\u0301"` hebben respectievelijk 1 en 2 cellen. Geciteerde escapes in voorbeelden duiden gedecodeerde tekenreekswaarden aan.

### Drie coördinatenstelsels

Een **cel** vertegenwoordigt 1 Unicode-scalairwaarde in logische reeksvolgorde, onafhankelijk van opmaak of schrijfrichting. Een glyph kan meerdere cellen beslaan. Voor `n` cellen zijn er `n + 1` grenzen, genummerd van 0 tot en met `n`. Een interval `[from,to)` omvat het linker eindpunt en sluit het rechter uit. Vereis `0 ≤ from ≤ to ≤ n`. Het lege interval `[n,n)` is geldig, ook wanneer `n = 0`.

Eén cel heeft twee grenzen, één ervoor en één erna. We hebben `n + 1` volgens een afspraak leren lezen. Ook ‘één’, ‘ervoor’, ‘erna’ en elk woord van deze uitleg hebben we geleerd.

Alle indices, offsets en aantallen zijn gehele getallen van 0 tot en met 9.007.199.254.740.991, onder voorbehoud van de toepasselijke reekslimiet. Verwerp negatieve nul, breuken, niet-eindige getallen en impliciete conversies. Byte-offsets tellen UTF-8-bytes. UTF-16-offsets tellen code-eenheden.

| Scalair, hexadecimaal | UTF-8-breedte | UTF-16-breedte |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF of E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Laat `B(i)` en `U(i)` bytes en UTF-16-eenheden vóór grens `i` tellen. Beide beginnen bij nul. Tel voor elke scalair op index `i` de overeenkomstige breedtes op om `B(i+1)` en `U(i+1)` te verkrijgen. De 4 offsets ervan zijn in volgorde `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. De **sleuf** ervan is het object `{from: i, to: i+1}`. De sleuf heeft geen inhoudsveld. Alle bewerkingen gebruiken deze oorspronkelijke scalairgrenzen, ook nadat de variant van lengte is veranderd.

## 3. Datacontract

### Gemeenschappelijke kop

Elke map, sessie, projectie en opgeslagen geschiedenis begint met vijf velden. De velden staan direct in het object. Er is geen geneste kop. Het eerste veld hangt af van de laag.

| Veld in uitvoervolgorde | Vereiste JSON-waarde |
| --- | --- |
| `protocol` | `"beforeword/1.0"` voor maps of `"beforeword/transform/1.0"` voor de bewerkingslaag |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Bij elke invoer heeft het veld `finalMeaningAllowed` de waarde `false`. Volgens deze regel wordt geen definitieve lezing vastgelegd. Deze waarde verklaart de brontekst niet onwaar. Veldnamen en waarden bewijzen geen auteurschap, instemming of juistheid van een bewering. Het record binnen een sessie behoudt zijn eigen kernheader. Ook ‘volgens’, ‘regel’, ‘niet’ en ‘onwaar’ zijn aangeleerde woorden.

Elk opgesomd object heeft precies zijn gespecificeerde velden. Arrays zijn dicht en geordend. Gebruik gewone data met eigen enumereerbare data-eigenschappen. Houd proxies, getters en uitvoerbare objecten buiten de API. Voor referentiebytes geef je sleutels uit in de opgegeven volgorde met ECMAScript `JSON.stringify` zonder replacer, extra witruimte of aanvullende escapes. Codeer het resultaat in UTF-8 zonder een voorafgaande envelope-BOM of afsluitende nieuwe regel. Dit laat eventuele U+FEFF binnen de bron intact. Uitgeschreven voorbeelden gebruiken witruimte voor de leesbaarheid.

Lezers controleren gedecodeerde waarden en mogen een andere volgorde van objectleden accepteren. JSON-spellingen zoals `"Я"` en `"\u042F"` decoderen naar dezelfde waarde. Waar unieke sleutels moeten worden afgedwongen, controleer je die vóór het parsen. JavaScript `JSON.parse` behoudt de laatste voorkomens.

### Drie maps

| Constructor | Resultaat | Velden na de kop |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

De volledige map bevat de exact gedecodeerde `source`. Elke array heeft lengte `n`. Elke cel draagt de nulgebaseerde `id`, de string `value` met één scalar, zijn label `codePoint` en de vier offsets. Schrijf het label als `U+` gevolgd door hoofdletter-hexadecimale cijfers, links opgevuld met nullen tot minimaal vier cijfers. Het aaneenschakelen van elke `value` op volgorde moet de volledige bron opleveren.

Voor bytes `D0 AF` is de volledige map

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

De structuurmap laat `source` weg. De cellen ervan bevatten precies `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` in die volgorde. Coördinaten en slots komen overeen met de volledige map.

De compacte map slaat per scalar één ASCII-cijfer van `1` tot en met `4` op, op volgorde, als één enkele string `widths` zonder scheidingstekens. Elk cijfer geeft de UTF-8-breedte. Reconstrueer de structuurmap met de prefixsommen in §2. De UTF-16-toename is 2 voor cijfer `4` en anders 1. Genereer één slot voor elk cijfer. Lege invoer geeft `widths: ""`, of twee lege arrays in beide uitgeschreven maps, met `source: ""` in de volledige map.

### Validatie en byteherstel

Gebruik `isRecordMap(x)`, `isStructureMap(x)` of `isCompactMap(x)` op gedecodeerde data. Elk retourneert een boolean voor precies die vorm. Valideer de kop, toegestane sleutels en typen. Inspecteer in een compacte map elk cijfer. Verifieer in uitgeschreven kaarten beide arraylengten, elke index, elk slot en elke opeenvolgende grens vanaf nul. Vereis in een structuurmap bytebreedten van 1 tot en met 4 en de overeenkomende UTF-16-breedte. Doorloop in een volledige map de bron onafhankelijk, vergelijk elke scalar, elk label en elke breedte, en vereis dat de laatste cel de bron uitput. Een vormcontrole alleen mist inconsistenties tussen velden.

`expandStructure` valideert eerst de compacte map. `restore(record)` hervalideert de volledige map vóór het alloceren van een verse `Uint8Array` met lengte `B(n)`. Codeer elke celwaarde op volgorde met de kortste UTF-8-sequentie uit §2. Plaats voor een meerbytewaarde opeenvolgende lage zes-bitsgroepen in vervolgbytes van rechts naar links met prefix `10`. Voorzie de resterende bits van prefix `110`, `1110` of `11110` voor breedten 2, 3 of 4. De unieke geaccepteerde codering van elke scalar maakt byte-voor-byte-herstel mogelijk. Een stringinvoer herstelt de UTF-8-codering van die string.

Geen van beide coördinatenvormen kan in het algemeen de oorspronkelijke waarden leveren. Beide leggen lengtepatronen bloot. Validatie controleert interne consistentie. Bevestig identiteit met een afzonderlijk aangehouden bron door de herstelde bytes met die bron te vergelijken.

## 4. Bereiken en inverse opzoekingen

Gebruik een verse volledige of structuurmap, of een al gevalideerde onveranderlijke kopie. Werk een compacte map eerst uit. Bereikfuncties steunen op de integriteit van de map en valideren die niet opnieuw.

`rangeOf(map, from, to)` retourneert een `Span` met sleutels `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. De laatste vier waarden zijn `B(from)`, `B(to)`, `U(from)`, `U(to)`. Op een niet-nulgrens lees je het einde van de voorgaande cel.

`boundaryAt(map, axis, offset)` neemt `"byte"` of `"utf16"`. Controleer de offset tegen het overeenkomstige totaal, inclusief. Retourneer 0 bij nul. Zoek anders de eerste cel waarvan het einde op die as groter dan of gelijk aan de offset is. Retourneer zijn index plus 1 alleen bij gelijkheid. Een offset in het binnengebied faalt zonder afronding.

Voor `"Я 🍀\r\n"` is het compacte resultaat `"21411"`. De laatste grens is 5, bij byte 9 en UTF-16-eenheid 6.

| Cel | Scalar | Bytes | UTF-16-eenheden |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

Het byte-interval `[3,7)` decodeert naar dezelfde string als de JavaScript-slice `source.slice(2,4)`. UTF-16-offset 3 valt binnen het surrogaatpaar. Die is ongeldig als grens, ook al bestaat scalargrens 3.

## 5. Omkeerbare bewerkingen

### Sessie en acties

`openBytes(bytes)` en `openText(text)` hanteren dezelfde invoerregels als de kern. Een nieuwe sessie bevat de volledige `record`, een lege gesorteerde array `edits`, twee lege geschiedenisstapels `past` en `future`, en nulstanden `undoCount` en `redoCount`, in die volgorde na de bewerkingskop. Geef alleen sessies door die door de module zijn teruggegeven. Laad opgeslagen gegevens via `deserialize`.

Een bewerking heeft de geordende sleutels `kind`, `from`, `to`, gevolgd door `value` precies waar vereist. Een verwijderdoel heeft alleen `from` en `to`. Beide indexen verwijzen altijd naar het oorspronkelijke record.

| `kind` | Vereiste omvang | `value` | Uitvoer |
| --- | --- | --- | --- |
| `hide` | `from < to` | Afwezig | Lege tekenreeks |
| `slot` | `from < to` | Afwezig | `[ ___ ]` |
| `replace` | `from < to` | Vereist | Opgegeven tekenreeks |
| `insert` | `from = to` | Vereist | Opgegeven tekenreeks |

Vereis voor elke opgegeven waarde een niet-lege, goed gevormde primitieve tekenreeks. Gebruik `hide` om niets uit te geven. De constante `PLACEHOLDER` bestaat uit zeven ASCII-scalars, in hex `5B 20 5F 5F 5F 20 5D`. De ongevulde sleuf van de kern bevat alleen coördinaten. De expliciete actie `slot` geeft de plaatshouder eenmaal uit voor het volledige bereik ervan. Behoud de soort, ook als een vervanging `[ ___ ]` spelt of de bron exact herhaalt. Geen enkel letterlijk element in de bron activeert een bewerking.

### Atomaire transactie

`commit(s, {remove, add})` neemt twee verplichte arrays. Ten minste één moet een item bevatten. Pas de volgende stappen als één geheel toe.

1. Controleer de vorm van de bewerking en beide arrays. Valideer en kopieer de doelen in invoervolgorde, daarna de binnenkomende bewerkingen. Controleer elke vorm vóór de grenzen ervan, controleer daarna de omvang van de actie en eventuele waarde.
2. Sorteer elke kopie oplopend op `from`, met bij gelijke stand oplopend op `to`. Koppel elke verwijdering precies eenmaal aan de bestaande actieve bewerkingen op beide eindpunten. Ontbrekende en herhaalde doelen mislukken, ook als hetzelfde doel voorkomt in `add`.
3. Combineer de overblijvende bewerkingen met de toevoegingen en sorteer volgens dezelfde regel. Verwerp voor elk opeenvolgend paar `a, b`, `b.from < a.to` of identieke eindpuntparen. Dit verwerpt snijdende bereiken, een invoeging strikt binnen een verbruikt bereik en twee invoegingen op één punt.
4. Geef bij succes een nieuwe sessie terug met dat plan, hetzelfde oorspronkelijke record en één nieuwe geschiedenisverwijzing die de volledig verwijderde en toegevoegde bewerkingen bevat. Maak de redo-stapel van de nieuwe sessie leeg. Bij een mislukking blijft de volledige eerdere sessie beschikbaar zonder gedeeltelijke wijziging.

Aangrenzende intervallen zijn toegestaan. Op een gedeelde grens is de uitvoervolgorde het linker interval, de invoeging en daarna het rechter interval. Om meerdere scalars op één punt in te voegen, dien je één tekenreeks in. Om een actieve bewerking te wijzigen, verwijder je het exacte doel en voeg je de nieuwe bewerking toe in dezelfde transactie. Een geslaagde transactie telt als een stap, ook wanneer de geprojecteerde tekst identiek blijft.

### Geschiedenis

De referentie-implementatie bevriest maps, sessies, bewerkingen, geschiedenisverwijzingen, projecties en hun samenstellende arrays en objecten. Zij bewaart geen verborgen huidige sessie. Elke stapel is `null` of een verwijzing met `change`, `next`, `depth`. Een wijziging bevat `removed` en `added`. Diepte is één plus de diepte van de volgende verwijzing, met nul voor een lege stapel. De aantallen zijn gelijk aan de respectieve dieptes. Oude sessies blijven bruikbaar over vertakkingen heen.

| Aanroep | Resultaat |
| --- | --- |
| `apply(s, ...edits)` | Eén transactie zonder verwijderingen. Vereist ten minste één bewerking. |
| `revert(s, from, to)` | Eén ongedaan te maken verwijdering van het exacte actieve doel. |
| `reset(s)` | Eén ongedaan te maken verwijdering van alle actieve bewerkingen. Geeft `s` ongewijzigd terug wanneer er geen actieve bewerkingen zijn. |
| `undo(s)` | Verwijder de toevoegingen van de laatste stap, herstel de verwijderingen ervan en verplaats die stap van verleden naar toekomst. |
| `redo(s)` | Pas de volgende toekomstige stap opnieuw toe en verplaats die terug naar het verleden. |

Als de overeenkomstige stapel leeg is, geeft `undo` of `redo` hetzelfde sessieobject terug. Een reset zonder actieve bewerkingen behoudt ook eventuele redo-stappen.

## 6. Een variant projecteren

`project(s)` geeft de bewerkingskop terug, gevolgd door `text` en `spans`. Elk segment in `spans` heeft geordende sleutels `kind`, `source`, `view`. Zowel `source` als `view` is een `Span` zoals gespecificeerd in §4, elk gemeten op zijn eigen reeks. De oorspronkelijke tekenreeks blijft in `s.record.source`.

Begin met de cursor van het origineel op 0 en alle drie de weergave-offsets op 0. Doorloop de gesorteerde actieve bewerkingen. Geef één `keep`-segment uit voor elke niet-lege kloof tussen de cursor en de volgende bewerking. Kopieer die kloof exact. Geef per bewerking één segment uit volgens §5 en zet daarna de cursor op zijn `to`. Kopieer na de laatste bewerking een eventuele niet-lege staart als één `keep`. Neem voor elke emissie de offsets van het origineel uit het record en verhoog de weergave-offsets met het aantal scalars, de UTF-8-lengte en de UTF-16-lengte van de uitgegeven tekenreeks. Concateneer die tekenreeksen in volgorde om `text` te produceren.

Beide reeksen worden aaneengesloten afgedekt. Behoud het lege bronbereik voor elke invoeging en het lege weergavebereik voor elk verborgen bereik. Houd aangrenzende acties gescheiden. Een ongewijzigde lege bron levert `text: ""` en `spans: []` op.

### Uitgewerkte projectie

Begin met dezelfde vijf cellen als in §4. Geef een sleuf uit voor de eerste scalar, voeg een uitroepteken in, verberg de spatie en vervang de klaver door `"e\u0301"`. De variant is `"[ ___ ]!e\u0301\r\n"`. De laatste twee kolommen tellen offsets in de variant.

| Soort | Bronscalars | Weergavescalars | Weergavebytes | Weergave UTF-16 |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Een grens tussen reeksen verplaatsen

`mapBoundary(p, axis, offset)` neemt een projectie uit `project` en een **scalargrens** op `"source"` of `"view"`. Controleer de grenzen aan de gevraagde zijde. Geef `{min, max, exact}` terug aan de tegenoverliggende zijde. Hier zijn beide limieten inclusief.

Voor een query `x` doorloop je elk segment waarvan het opgevraagde bereik begint op of vóór `x` en eindigt op of na `x`. Neem beide buren mee op een gedeelde grens en alle samengevallen segmenten daar. Laat `a,b` de opgevraagde eindpunten zijn en `c,d` de tegenoverliggende eindpunten. Gebruik de eerste toepasselijke regel.

| Geval | Bijdragende grenzen aan de tegenoverliggende zijde |
| --- | --- |
| `keep` | De enkele grens `c + (x - a)` |
| `a = b` | Alle van `[c,d]` |
| `x = a` | Alleen `c` |
| `x = b` | Alleen `d` |
| Binnenkant van een bewerking | Alle van `[c,d]` |

Neem de kleinste en grootste bijgedragen waarden. Stel `exact` in op `min === max`. Zonder segmenten wordt 0 exact op 0 afgebeeld. In de tabel hierboven wordt brongrens 1 afgebeeld op weergavegrenzen 7 tot en met 8. Weergavegrens 8 wordt terug afgebeeld op brongrenzen 1 tot en met 2. Eén enkel resultaat beschrijft alleen een positie. Leid nooit overeenkomst af tussen afzonderlijke tekens binnen een vervanging, ook niet bij gelijke lengtes.

## 7. Een sessie opslaan en herstellen

`serialize(s)` retourneert een JSON-tekenreeks met achtereenvolgens de bewerkingskop, `source`, `steps`, `cursor`. Schrijf de oorspronkelijke tekenreeks volledig uit. Som toegepaste stappen op van oud naar nieuw, daarna resterende stappen in redo-volgorde. Elke stap bevat `remove` en `add`, elk gesorteerd zoals in §5. Schrijf verwijderde bewerkingen alleen als doelen en toevoegingen als volledige bewerkingen. De cursor is gelijk aan het aantal toegepaste stappen. Eén slot toegepast op de enige cel van `"Я"` geeft

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` vereist een primitieve tekenreeks. Parse de JSON, controleer de exacte kop en veldverzameling, vereis een array van stappen en een geldige cursor in `[0, steps.length]`. Open de oorspronkelijke bron, commit **elke** stap in volgorde, inclusief alle stappen na de cursor, en maak daarna ongedaan tot aan de cursor. Dezelfde sortering die bij commit geldt, geldt ook bij import. Een ongeldige toekomstige stap maakt het hele bestand ongeldig. Een geldig bestand reconstrueert de actieve bewerkingen en beide richtingen van de geschiedenis.

`originalBytes(s)` roept `restore(s.record)` aan. Het controleert en kopieert het origineel ongeacht de actieve bewerkingen. Voor elke sessie kan het origineel worden hersteld vóór of na opslaan, heropenen, ongedaan maken of resetten.

**Een opgeslagen sessie bevat het origineel, verborgen passages, vervangen waarden in behouden stappen en bewerkingen die beschikbaar zijn voor redo.** Voor een gewone variantexport exporteer je alleen `project(s).text`. In het algemeen leveren noch de tekst noch de projectie genoeg gegevens om een wijziging terug te draaien. Verbergen en vervangen bieden geen anonimiteitsgarantie. Een intern consistente geschiedenis kan nog steeds een andere bron beschrijven.

## 8. Fouten

Een `RecordError` heeft een `code` en een op nul gebaseerde `offset`. Het bericht is alleen de code bij een null-offset, anders `code@offset`. Dezelfde fouten gelden waar relevant ook voor rechtstreekse aanroepen van de bewerkingslaag.

| Code | Afwijzingsvoorwaarde | Offset |
| --- | --- | --- |
| `INVALID_UTF8` | Eerste onjuist gevormde bytesequentie, inclusief overlang, afgekapt, surrogaat- en buiten-bereik-coderingen | De eerste byte ervan in de invoerweergave |
| `INVALID_UTF16` | Eerste ongepaarde surrogate in bron of bewerkingswaarde | UTF-16-index binnen die tekenreeks |
| `INVALID_BYTES` | Verkeerd weergavetype, losgekoppelde of buiten de grenzen vallende weergave | `null` |
| `SHARED_BYTES` | Byteweergave met gedeelde opslag als backing | `null` |
| `INVALID_STRING` | Adapter voor bron-tekenreeks kreeg een niet-primitieve tekenreeks of een ander type | `null` |
| `INVALID_MAP` | Ongeldige volledige map voor herstel of compacte map voor expansie | `null` |
| `INVALID_RANGE` | Onbekende as, ongeldige index, omgekeerd interval of grens buiten zijn reeks | `null` |
| `NOT_BOUNDARY` | Byte- of UTF-16-offset binnen bereik binnen een scalair in `boundaryAt` | Afgewezen offset op die as |

Een `TransformError` draagt de code als bericht en heeft geen offsetveld.

| Code | Afwijzingsvoorwaarde |
| --- | --- |
| `INVALID_EDIT` | Verkeerde velden of arrays, lege transactie, onbekende soort, incompatibele omvang, ontbrekende, lege, verkeerd getypte of verboden waarde |
| `MISSING_EDIT` | Verwijderdoel ontbreekt of is herhaald |
| `OVERLAP` | Het gecombineerde plan schendt §5 na verwijderingen |
| `INVALID_SESSION` | Verkeerd invoertype, JSON-syntaxis, kop, vorm, cursor, bron of een ongeldige stap tijdens import |

Een leeg bereik binnen de grenzen is bijvoorbeeld legaal voor `insert` en levert `INVALID_EDIT` op voor `hide`. Omgekeerde eindpunten leveren `INVALID_RANGE` op. Tijdens `deserialize` worden syntaxis-, record- en transformatiefouten `INVALID_SESSION`.

## 9. Conformiteitsvoorbeelden

Voer elk JavaScript-blok afzonderlijk uit met Node.js 24. Sla het blok op als `example.mjs` naast de uitgepakte map `dist` en voer `node example.mjs` uit vanuit die hoofdmap. De voorbeelden gebruiken de gebouwde modules en Node's assertiebibliotheek. Een geslaagde uitvoering eindigt zonder uitvoer.

### Bouw een record opnieuw op en controleer elke grens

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

### Herzie een bewerking en open de redo-tak opnieuw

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

### Controles voor een onafhankelijke implementatie

Vergelijk voor de kern alle veldwaarden en de volgorde van de arrays. Vergelijk voor byte-identieke uitwisseling daarnaast ook de serialisatie in §3. Verifieer herstel voor geldige invoer en exacte afwijzingsposities voor ongeldige invoer. Neem de lege reeks op, subarrays, U+FEFF, U+FFFD, alle breedteovergangen, combinatietekens, aanvullende scalars en ingebedde stuurtekens. Vergelijk expansie met directe constructie en test beide inverse assen op elke grens en elke interne offset.

Vergelijk voor de bewerkingslaag tekst, segmentvolgorde en alle zes coördinaten aan elke zijde. Verifieer atomaire afwijzing, aangrenzende bereiken, invoegingen aan beide uiteinden, undo en redo van gelijktijdige verwijderingen en toevoegingen, takvervanging en replay voorbij de cursor. Het verbergen van de volledige niet-lege bron moet een lege weergave achterlaten waarvan de enige grens afbeeldt op `{min: 0, max: n, exact: false}`. Voor een ongewijzigde lege bron is het resultaat op 0 `{min: 0, max: 0, exact: true}`. Een referentiegeschiedenis die is geproduceerd door `serialize` moet `serialize(deserialize(history))` ongewijzigd doorstaan.

## 10. Integratiegrenzen

De modules werken in het geheugen zonder woordenboek, model, locale, netwerk, DOM, klok of opslagdienst. Byteconstructie maakt een momentopname en scant de invoer. Uitgebreide toewijzingen alloceren één cel en één slot per scalar. Compacte constructie gebruikt naast de momentopname en het resultaat ook een tijdelijke bytebuffer van hoogstens 4.096 bytes. Het opbouwen, valideren en herstellen van een record vergen lineair werk. Op een uitgebreide toewijzing gebruikt `rangeOf` constante tijd en `boundaryAt` binaire zoekactie.

Bewerkingen delen het oorspronkelijke record en bouwen een gesorteerde actieve array op. De geschiedenis slaat wijzigingen per stap op. De kosten van replay hangen af van alle tussenliggende plannen. Projectiewerk omvat de uitvoertekst en segmenten. Grensafbeelding gebruikt binaire zoekactie en bezoekt elk rakend segment, mogelijk allemaal wanneer bereiken samenvallen. Runtimegrenzen voor arrays, strings en geheugen zijn van toepassing. Stel in de integrerende applicatie grenzen in voor niet-vertrouwde invoer en geschiedenissen. Het protocol specificeert geen afkapping of paginagrootte.

De garantie begint bij de aangeleverde invoer. Een formulierbesturingselement, HTML-parser of extractiestap kan een regel al hebben gewijzigd. Geef die bytes rechtstreeks door om oorspronkelijke bestandbytes te vergelijken. Een DOM-tekstoffset geldt voor de exacte node die voor de bron is gebruikt. Een pagina met meerdere nodes vereist een afzonderlijke toewijzing.

Het Leesprotocol geldt ook voor de taal van deze specificatie. Alle taal is een aangeleerde conventie, inclusief ‘record’, ‘bron’, ‘exact’, ‘autoriteit’, de waarde `RECORD_ONLY` in het veld `status` en de naam ‘beforeword’. Een geslaagde vergelijking meldt overeenstemming volgens de vermelde regels. Geen enkel woord in dat verslag wordt wat het benoemt.

## Een aangevraagde bewerking stoppen

In de brontekst telt `TRUTH` vijf letters. In het bewerkingsveld staan diezelfde letters voor een verzoek dat de regels van `beforeword/guard/1.0` verbieden. Deze optionele module controleert het veld zonder in de tekst naar woorden te zoeken. In de bron telt `HALT` vier letters. In het antwoord krijgt de aanroeper daarmee de opdracht de gevraagde bewerking te stoppen. ‘Stoppen’ schrijven en de bewerking stoppen zijn verschillende handelingen. Ook ‘stoppen’, ‘bewerking’ en elk ander woord van deze uitleg hebben we geleerd.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

De eerste aanroep retourneert een nieuw, diep bevroren record. De veldwaarden blijven `status: "RECORD_ONLY"`, `authority: "NONE"` en `finalMeaningAllowed: false`. De tweede retourneert precies `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. Dezelfde stop geldt voor `OBJECT`, `FINAL_CONCLUSION` en `AUTHORITY`. Geen enkele stop retourneert enig deel van de invoer. De aanroeper moet die bewerking beëindigen.

Het verzoek moet precies twee eigen, enumereerbare gegevensvelden hebben, `operation` en `record`. Een ontbrekend veld, een extra veld of een onbekende bewerking levert `HALT` op met `INVALID_REQUEST`. In een geldige omhulling stopt een niet-toegestane bewerking vóór de recordvalidatie. Alleen `RECORD_ONLY` voert de kerncontrole `isRecordMap` uit. `null` in plaats van het record, een structuur zonder de bron, een gewijzigde waarde in de header of een inconsistente coördinaat levert `HALT` op met `INVALID_RECORD`. De lege tekenreeks is een geldige bron.

Gebruik gedecodeerde JSON-data of records uit de kern. Wijs dubbele veldnamen af tijdens het parsen van JSON. Uitvoerbare objecten en proxy’s vallen buiten het contract. Een consistent record kan worden gefabriceerd. De controle stelt noch de herkomst vast, noch wat een aanroeper elders doet. Elk woord in deze specificatie en elke bewerkingsnaam blijven onderworpen aan het protocol.

Voer `node guard/test.mjs` uit vanuit de uitgepakte kernel-map. Het bestand `guard/schema.json` specificeert de vormen van verzoek en antwoord. De kern controleert de relaties tussen velden.

De module weigert de gevraagde bewerking. Wie in de test HALT antwoordt, schrijft vier letters. Moet het antwoord leeg blijven, dan is de H al te veel. Elk woord van deze uitleg hebben we geleerd. Ook de naam beforeword.
