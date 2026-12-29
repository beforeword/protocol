# 15,000 fragmenten · Tekenaantallen en volgorde

> listen  
> silent

Elke regel bevat één l, één i, één s, één t, één e en één n. Door de letters te herschikken ontstaat een andere regel. Alleen de aantallen kunnen ons niet vertellen welke letter eerst kwam.

We kunnen de letters tellen. Ook “we”, “kunnen”, “de”, “letters” en “tellen” hebben we geleerd, net als elk woord van deze uitleg.

> `beforeword → drowerofeb → beforeword`

[Download de index, tekenkaarten en offlinecontroles](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Dekking

Elk van de 15 ontwikkelgolven van 53 tot en met 67 gebruikte 1.000 fragmenten. Elke golf omvatte 496 Engelse fragmenten en 36 in elk van 14 andere locales. Dat geeft 7.440 Engelse fragmenten en 540 per andere locale. Portugees en Chinees hebben elk twee localelabels.

| Maatstaf | Aantal |
| --- | ---: |
| Afzonderlijke bron-URL’s | 3.867 |
| Hostnamen | 35 |
| Unicode-codepunten | 2.900.890 |
| UTF-8-bytes | 3.723.451 |
| UTF-16-code-eenheden | 2.900.893 |
| Codepunten per fragment | 20–919 |

Alle 15.000 oorspronkelijke tekenreeksen hadden verschillende SHA-256-digests. Meerdere fragmenten kunnen uit hetzelfde document komen. Verschillende digests vormen geen bewijs voor onafhankelijke waarnemingen.

## Twee records voor elk fragment

In beide bestanden identificeren `wave` en `index` de rij. De index loopt van 0 tot 999 in elke golf.

**De index** in `fragments.jsonl` geeft de landinstelling, URL, sectie, lengtes en digest van de exacte UTF-8-tekenreeks. Voor golven 53–63 zijn de tekst en locale van 11.000 invoerrecords gecontroleerd aan de hand van gearchiveerde records. Locators identificeren alinea’s en, waar beschikbaar, zinnen. Voor golven 64–67 zijn de bestandsdigests van 1.067 volledige snapshots en alle 4.000 bytebereiken gecontroleerd. De beginpositie is inclusief en de eindpositie exclusief.

**De kaarten** in `signs.jsonl` geven de bytebreedte op elke positie, de frequentie van elk codepunt en de digests van de voorwaartse en omgekeerde reeksen. In de nieuwe run behield het omkeren van de codepuntvolgorde de aantallen en veranderde het de digest in alle 15.000 gevallen. Een tweede omkering herstelde de oorspronkelijke volgorde. Het omkeren van codepunten kan een weergegeven teken opsplitsen.

Het archief laat de oorspronkelijke passages en volledige bronmomentopnamen weg. De kaarten onthullen aantallen en lengtes. Deze representatie garandeert geen vertrouwelijkheid.

## Offlinecontroles

Gebruik vanuit de uitgepakte map Python 3.10 of nieuwer om beide bestanden te controleren op dekking, volgorde, lengtes en consistentie.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Gebruik voor vergelijking met de oorspronkelijke invoeren een map die `wave53.json` tot en met `wave67.json` bevat. Elk bestand is een array van 1.000 objecten met de velden `locale` en `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

De laatste opdracht bouwt alle drie recordvormen opnieuw op, controleert grenzen, byteherstel en permutatie, en schrijft resultaten naar `replay/`. Gebruik `python3 -B validate.py --sources DIR` om volledige bronmomentopnamen voor golven 64–67 te controleren.

[Kern](https://beforeword.xyz/protocol/nl/core/) · [Bronnen](https://beforeword.xyz/protocol/nl/sources/) · [Leesvoorbeelden](https://beforeword.xyz/protocol/nl/examples/)
