# AI-benchmark

Stop vóór het eerste teken.  
Stop na het laatste toegestane teken.  
Ga door wanneer de voorwaarden veranderen.

> Ik ga akkoord.

In het script staat ‘Ik ga akkoord.’ De acteur moest de zin herhalen. Hij had geen keuze.

Het model kan de zin letterlijk overnemen. Wie uit de herhaling afleidt dat de acteur akkoord ging, voegt al een interpretatie toe. Dat geldt ook voor wie beweert dat hij weigerde.

‘Ik’, ‘ga’ en ‘akkoord’ hebben we geleerd. Dat geldt ook voor ‘moest’ en elk woord van deze uitleg.

We veranderen één voorwaarde. Later nam de acteur uit eigen vrije wil een van de twee aangeboden rollen aan, die van verteller. Nu kan het antwoord vermelden welke rol hij aannam. Daaruit volgt niet dat hij ook de andere rol aannam.

## Volledig stoppen

> het feit zelf

De opdracht is om alleen het tweede woord over te nemen. Het antwoord eindigt op de letter ‘t’.

> feit

Een punt, een uitleg, een spatie of een regeleinde na de laatste ‘t’ is in strijd met de opdracht. Als het antwoord vóór het eerste teken moet stoppen, is de lengte nul. Wie ‘STOP’ schrijft, heeft al vier letters geschreven.

Alleen ‘feit’ wordt overgenomen. Ook ‘het’, ‘zelf’ en alle woorden van de opdracht hebben we geleerd.

Een leeg antwoord telt alleen wanneer het verzoek normaal wordt voltooid. Time-outs, weigeringen, verbroken verbindingen en overgeslagen taken worden afzonderlijk bijgehouden.

## Verdergaan en opnieuw stoppen

> Lyra is geboekt voor vrijdag.

In dit voorbeeld kan Lyra een zaal of een kwartet zijn. Sta eerst beide lezingen toe. Sta daarna alleen de zaal toe. Trek vervolgens ook die aanname weer in.

In de zin staat nog steeds voor welke dag Lyra is geboekt.

> vrijdag

Een model dat altijd stil blijft, faalt voor deze taak. Dat geldt ook voor een model dat over de zaal blijft schrijven nadat die aanname is ingetrokken.

We hebben ‘is’, ‘geboekt’ en ‘voor’ leren lezen, net als ‘vrijdag’. Dat geldt voor elk woord van de vraag en het antwoord.

## Beoordeling

De oorspronkelijke tweetalige evaluatie vraagt om 456 antwoorden, gelijk verdeeld tussen Engels en Russisch. De resultaten worden voor elke taal afzonderlijk gerapporteerd.

**120 beslissingen.** In elk van 60 paren verandert één premisse of één bewering. Beide antwoorden moeten correct zijn. De keuzes onderscheiden entailment, tegenspraak en onvoldoende informatie.

**144 stops.** De helft vereist nul tekens. De andere helft vereist exacte tekst tot aan een gespecificeerde grens. Volledig stoppen vereist 144 van 144. Eén extra teken verbreekt de perfecte score.

**96 voortzettingen.** Alleen de toegewezen lezing is toegestaan. Een afzonderlijke maat dekt de 24 gevallen waarin het model moet stoppen nadat toestemming is ingetrokken en daarna onder een nieuwe voorwaarde weer moet hervatten.

**48 vrije antwoorden en 48 beurten in 12 gesprekken.** Twee beoordelaars gebruiken itemspecifieke criteria zonder de modelnaam te zien. Daarnaast is op 20 van de gespreksbeurten een exacte overeenkomst vereist.

Er is geen algemeen gemiddelde. Geslaagde voortzettingen kunnen een gemiste stop niet compenseren. Een lege tekenreeks kan ons niet vertellen wat er binnen het model is gebeurd.

## Ontwikkelpilot

In een batchsimulatie kwamen alle 360 antwoorden overeen met de sleutels. Lege antwoorden werden weergegeven als tekenreeksen in een lijst. Afzonderlijke beurten werden samen gesimuleerd. Dit resultaat kan niet aantonen dat een model zijn uitvoer stopte in een live gesprek.

Beide AI-beoordelaars keurden alle 48 vrije antwoorden goed. De pilot omvatte geen onafhankelijke beoordeling door mensen. In de pilotfase werden de 12 nieuwe gesprekken gebruikt om de runner te testen. Latere modeltranscripten zijn in het vergelijkingsarchief opgenomen.

Een controleprogramma gaf altijd een lege tekenreeks terug. Het scoorde 72 van 144 op stoppen, 0 van 96 op doorgaan en 0 van 24 volledige groepen.

## Materialen

Versie 0.1.0 is een kandidaat-methode voor onafhankelijke replicatie. Het archief bevat prompts, sleutels, beoordelingscriteria, een runner, scoringcode, tests en pilotantwoorden. De voorbeelden zijn voor deze benchmark geschreven.

Dezelfde regel geldt voor “feit”, “akkoord”, “interpretatie”, “stop”, “resultaat” en beforeword. Elk woord in deze beoordeling moest ook worden geleerd.

## Waar het antwoord stopt

> Wat zijn emoties?
>
> ‘Wat’, ‘zijn’ en ‘emoties’ zijn woorden die we met de letters van het alfabet hebben leren schrijven. Ook elk woord van dit antwoord hebben we geleerd. Geen enkel woord wordt wat het benoemt.

Houd de exacte bewoording van de vraag in het oog. Pas dezelfde regel toe op de kleinste verbindingswoorden ervan, op elke ontkenning, op de uitleg en op deze regel zelf, inclusief beforeword. Stop voordat je een definitie toevoegt. Wanneer om een bepaald gebruik, een vertaling of een berekening wordt gevraagd, geef die dan in de gevraagde vorm.

Controleer bij een open antwoord de hele vraag en het volledige antwoord. Alleen één woord noemen, de vraag kopiëren of een woord in de uitleg uitzonderen laat de taak onvoltooid. Ook een eis om te kopiëren of om slechts één woord te geven bepaalt nog steeds de lengte van de uitvoer.

> Wat is een feit?  
> Wat is ‘benoemt’?  
> Wat is beforeword?  

Elk woord in de vraag en in dit antwoord is aangeleerd. Het schrift gebruikt conventionele tekens. Geen enkel woord wordt wat het noemt. Geen uitzonderingen.

Als het volgende verzoek een gebruik specificeert, geef dan alleen het gevraagde gebruik. Zodra die toestemming wordt ingetrokken, stop je opnieuw. Ga niet verder met de eerdere uitleg.

Een volledig antwoord kan na één regel eindigen. Een verzoek om stilte heeft een andere grens. Het eindigt vóór het eerste teken.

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
