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
