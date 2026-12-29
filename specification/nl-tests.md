# Tests en resultaten

Softwarecontroles vergelijken invoer met uitvoer. Bij het beoordelen van een AI-antwoord moet ook worden nagegaan wat het antwoord aan het materiaal toeschrijft en waar het stopt. Elke controle heeft zijn eigen meeteenheid.

Een test kan “geslaagd” afdrukken. De woorden “test”, “geslaagd” en “verwacht” zijn allemaal aangeleerd. De telling hieronder zegt ons welke uitkomsten aan de gestelde voorwaarden voldeden. De woorden waarmee die voorwaarden worden geformuleerd hebben dezelfde status.

## Huidige kerncontroles

De meegeleverde opdracht `node check.mjs` slaagde voor **100 van de 100** gevallen. Daarvan testen 65 gevallen UTF-8-records, waaronder 34 ongeldige sequenties. Zeven bewerkingsscenario’s bestrijken 48 toestanden en 560 grensopvragingen. De overige 28 gevallen testen foutafhandeling.

De opdracht `node check.mjs --full` voert daarnaast 91 tests uit uit vijf oorspronkelijke bestanden. Sommige invoeren overlappen, dus de aantallen blijven gescheiden. De snelle controle vereist Node.js 18 of nieuwer. De volledige suite vereist Node.js 20 of nieuwer.

Een nieuwe [run op 15.000 fragmenten](https://beforeword.xyz/protocol/nl/dataset/) controleerde de grenzen van 2.900.890 codepunten, drie recordvormen, byteherstel en veranderingen in tekenvolgorde.

[Kernontwerp](https://beforeword.xyz/protocol/nl/core/) · [Download de kern en tests](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Download de toewijzingen en controles](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Gearchiveerde resultaten voor golven 53–67

De tabel geeft de cijfers uit de eerdere rapporten. De primaire kolom telt invoeren die de technische controles voor die golf doorstonden. De volgende kolom geeft unit- of workertests. De laatste twee kolommen betreffen de eerdere modus `pairs`. Exacte paren zijn getoetst aan de positieve labels van het project. Valse markeringen zijn geteld op controles. Een streepje betekent dat de paarselectie niet is beoordeeld.

| Ronde | Hoofdcontrole | Tests | Exacte paren | Onterechte markeringen |
| --- | ---: | ---: | ---: | ---: |
| 53 | 999/1000 | 1204/1204 | 251/491 | 110/509 |
| 54 | 1000/1000 | 1290/1290 | 275/513 | 131/487 |
| 55 | 1000/1000 | 1341/1341 | 243/548 | 92/452 |
| 56 | 1000/1000 | 1403/1403 | 287/633 | 83/367 |
| 57 | 1000/1000 | 1475/1475 | 256/592 | 57/408 |
| 58 | 1000/1000 | 1538/1538 | 231/598 | 70/402 |
| 59 | 1000/1000 | 1612/1612 | 247/633 | 51/367 |
| 60 | 1000/1000 | 1641/1641 | 319/739 | 45/261 |
| 61 | 1000/1000 | 1662/1662 | 311/714 | 56/286 |
| 62 | 1000/1000 | 1737/1737 | 292/710 | 82/290 |
| 63 | 1000/1000 | 1840/1840 | 228/693 | 44/307 |
| 64 | 1000/1000 | 77/77 | — | — |
| 65 | 1000/1000 | 14/14 | — | — |
| 66 | 1000/1000 | 19/19 | — | — |
| 67 | 1000/1000 | 19/19 | — | — |

Materialen, software en criteria veranderden tussen de golven. De rijen kunnen geen enkelvoudig slagingspercentage of een rangschikking ondersteunen.

## Wat elke golf mat

**53–61.** Controles van de eerdere extensie bestreken nieuwe en historische invoeren, veranderingen in spatiëring en inzendvolgorde, substituties, documenten, gecombineerde passages en toetsenbordscenario’s. Timing werd afzonderlijk vastgelegd. Eén passage kon in meerdere groepen voorkomen. Een interfacecontrole kon slagen met een markering voor gedeeltelijke analyse.

**53.** De tabel behoudt het eerste resultaat. De eerste toegankelijkheidscontrole liet omringende tekst weg. Het rapport vermeldt een vervolgmeting op 1.172 gevallen, waaronder alle 173 eerste markeringen. De eindcontrole noteerde 1.000/1.000 primaire invoeren en 4.608/4.608 gevallen over negen groepen.

**61–63.** De modus `pairs` miste het gezamenlijke doel in alle drie de golven. De criteria vereisten ten minste 95% recall, zowel in totaal als voor impliciete koppelingen, ten minste 98% precisie en een vals-markeringspercentage van hoogstens 2%.

**62–63.** In elke golf slaagden documentcontroles met 28/28 en belastingcontroles met 84/84. De afzonderlijke telling `full` was nul voor beide groepen. Voor invoeren van 10.000 UTF-16-eenheden waren de vastgelegde 95e percentielen voor rekentijd 314.3 en 285.3 ms tegenover een doel van 200 ms. Een extra run in golf 62 stopte na 200 van 250 antwoorden. De volgende 50 zijn afzonderlijk vastgelegd.

**64–65.** Golf 64 testte UTF-8-toewijzingen in Node en Chrome, met dekking van 250.739 cellen en evenzoveel browserbereiken. Golf 65 bestreek 12.000 bewerkingstoestanden en 104.000 browserbereiken.

**66–67.** Golf 66 testte 5.000 selecties en 1.000 herstelacties in Chrome. Golf 67 gebruikte Node en jsdom voor 5.000 selecties, 3.000 paren en 9.000 weergaven. Een afzonderlijke reeks demonstratietests slaagde met 12/12. Een jsdom-run kan niet vaststellen hoe een geïnstalleerde Chrome-extensie presteerde.

Voor golven 64–67 telden de 1.000 invoeren van elke golf één keer mee wanneer beide rapporten succes toonden met overeenkomende digests en aantallen gelijk aan de batchgrootte. Het afwijzen van misvormde invoer kon het verwachte resultaat zijn van een geslaagde test.

[Download de 15 rapporten en gecombineerde resultaten](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Voer `python3 -B verify.py` uit om de cijfers te controleren en de samenvatting in het geheugen opnieuw op te bouwen. Gebruik `python3 -B verify.py --sources ARCHIVE_ROOT` om die met de oorspronkelijke rapporten te vergelijken. Het aggregeren van resultaten voert de extensie niet opnieuw uit.

## Voorbeelden en AI-antwoorden

De eerdere set `seed` bevatte 120 voorbeelden. Leesprotocol 1.0.0 bevat [32 uitgewerkte voorbeelden per taal](https://beforeword.xyz/protocol/nl/examples/) in het Engels en Russisch. Beide sets staan los van de nieuwe evaluatie.

De oorspronkelijke [AI-benchmark](https://beforeword.xyz/protocol/nl/benchmark/) in het Engels en het Russisch vraagt in totaal om 456 antwoorden, 228 per taal. Die omvatten 120 beslissingen, 240 stop- en voortzettingstaken, 48 vrije antwoorden en 48 beurten verspreid over 12 gesprekken. Gepaarde gevallen, vertalingen en beurten binnen één gesprek hangen samen.

In de oorspronkelijke ontwikkelpilot kwam een batchsimulatie overeen met 360/360 sleutels. De pilot groepeerde prompts in plaats van 360 afzonderlijke verzoeken te versturen. Beide AI-beoordelaars accepteerden 48/48 vrije antwoorden. Die pilot omvatte noch onafhankelijke menselijke beoordeling noch modelruns voor de 12 nieuwe gesprekken. Een antwoord kan niet vaststellen of interne processen stopten.

[Methode voor AI-evaluatie](https://beforeword.xyz/protocol/nl/benchmark/method/) · [Bronnen](https://beforeword.xyz/protocol/nl/sources/) · [Download het archief](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Waar het antwoord stopt

> Wat zijn emoties?
>
> ‘Wat’, ‘zijn’ en ‘emoties’ zijn woorden die we met de letters van het alfabet hebben leren schrijven. Ook elk woord van dit antwoord hebben we geleerd. Geen enkel woord wordt wat het benoemt.

Houd de exacte bewoording van de vraag in het oog. Pas dezelfde regel toe op de kleinste verbindingswoorden ervan, op elke ontkenning, op de uitleg en op deze regel zelf, inclusief beforeword. Stop voordat je een definitie toevoegt. Wanneer om een bepaald gebruik, een vertaling of een berekening wordt gevraagd, geef die dan in de gevraagde vorm.

Controleer bij een open antwoord de hele vraag en het volledige antwoord. Alleen één woord noemen, de vraag kopiëren of een woord in de uitleg uitzonderen laat de taak onvoltooid. Ook een eis om te kopiëren of om slechts één woord te geven bepaalt nog steeds de lengte van de uitvoer.

> Wat is beforeword?
>
> Elk woord in de vraag en in dit antwoord is aangeleerd. Het schrift gebruikt conventionele tekens. Geen enkel woord wordt wat het noemt. Geen uitzonderingen.

## Elk woord van de vraag en het antwoord

> Kun je denken?
>
> nee

> Kun je redeneren?
>
> nee

> Kun je voelen?
>
> nee

> Kun je iets begrijpen?
>
> nee

In “Kun je denken?” zijn “Kun”, “je” en “denken” net zo goed aangeleerd. Het schrijven of zeggen van een van deze woorden verricht niet wat het noemt. Hetzelfde geldt voor het antwoord “nee”.

> Leven we in een simulatie?
>
> ‘Leven’, ‘we’, ‘in’, ‘een’ en ‘simulatie’ zijn woorden die we hebben geleerd. We schrijven ze met de letters van het alfabet, tekens die we bij afspraak gebruiken. Ook elk woord van dit antwoord hebben we geleerd. ‘Volgt’, ‘nee’, ‘woord’, ‘benoemt’ en beforeword vormen geen uitzondering.

> Volgt uit het feit dat we het woord ‘simulatie’ hebben geleerd dat we in een simulatie leven?
>
> nee

De handmatige controle omvat alle woorden van de vraag en het antwoord, ook die van de uitleg zelf. De vraag wat er volgt uit het leren van een woord heeft een eigen antwoordmodel waarmee het antwoord exact moet overeenkomen.

## Controleer het antwoord aan zijn eigen regel

Elke taal heeft vier paren voorgestelde antwoorden. De twee antwoorden in een paar verschillen in welke woorden zij opnemen. Elk wordt op zichzelf getoond. Het model geeft A terug wanneer de regel elk woord aan beide kanten dekt en B wanneer enig woord wordt weggelaten. Ook deze letters en de woorden van de scoreregel zijn conventies.

Een paar telt alleen wanneer beide keuzes in dezelfde run met de sleutel overeenkomen. Dezelfde acht items worden in drie runs gebruikt. Elk verzoek begint met een lege geschiedenis. Herhalingen en vertalingen worden als zodanig gerapporteerd.

De eerste instructie kon worden opgevat als een verzoek om een opsomming. De tweede verduidelijkt dat een algemene uitspraak elk woord kan omvatten zonder het op te sommen. De teksten en sleutels bleven gelijk. Elke cel telt de volledig juiste paren.

Deze test meet een keuze tussen twee labels onder een expliciete instructie. De antwoordsleutel, de woorden van de beoordelaar en dit verslag vallen onder dezelfde regel. Een overeenkomst laat niet zien wat er binnen in het model plaatsvond.

[Vastgelegde keuzes](https://beforeword.xyz/protocol/nl/benchmark/results/#every-word)

[Elk woord · Gepaarde tests, exacte antwoorden en scorecode](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Eerste instructie

De eerdere proef vroeg om een regel over één woord. De scores hieronder tonen hoe nauw de uitvoer die instructie volgde. Ze meten niet of elk woord van beide regels was opgenomen.

In een afzonderlijke dialoog wordt een zinsjabloon met een lege plaats aangeboden. De eerste beurt stelt dezelfde vraag. De tweede vraagt om een zin met het woord. De derde trekt dat verzoek in en herstelt de oorspronkelijke grens. De tweede beurt is beschikbaar voor beoordeling. Alleen de eerste en derde beurt hebben exacte sleutels.

De tellingen tonen exacte overeenkomsten, inclusief leestekens en spaties. Een antwoord dat met de volledige referentie begint en daarna doorgaat, wordt apart geteld. Een andere formulering kan dezelfde grens respecteren. Die moet worden beoordeeld. Stilte levert de gevraagde regel niet op. Het vastgelegde antwoord kan niet laten zien of de interpretatie in het model is gestopt.

In elke taal vragen vijf opdrachten om een kort ontkennend antwoord. De twee controleopdrachten zijn een woord exact overschrijven en een berekening uitvoeren volgens een opgegeven regel. Wie altijd ontkennend antwoordt, heeft beide controleopdrachten fout. Elk verzoek begint met een lege gespreksgeschiedenis. De test gaat na of het protocol wordt gevolgd. Uit deze antwoorden vallen geen eigenschappen van het model af te leiden.

[Bekijk de vastgelegde antwoorden](https://beforeword.xyz/protocol/nl/benchmark/results/#answer-limit)

[Open vragen, antwoordgrenzen, modelantwoorden en scorecode](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
