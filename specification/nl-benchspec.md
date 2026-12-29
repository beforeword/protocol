# AI-evaluatiemethode

beforeword · Versie 0.1.0

Een geschreven woord kan worden herhaald zonder te doen wat het benoemt. Deze benchmark vraagt hoe ver een antwoord verder gaat dan de aangeleverde tekens en voorwaarden. Ook vraagt zij of het antwoord verandert wanneer een verdere lezing gerechtvaardigd raakt of wordt ingetrokken. De woorden “gerechtvaardigd”, “antwoord”, “benchmark”, “beforeword” en elke conclusie die hier is afgedrukt hebben dezelfde status als de woorden die worden onderzocht.

Dit is een openbare kandidaatspecificatie met geschreven Engelse en Russische voorbeelden. Alle 456 antwoordposities zijn synthetisch. Er zijn geen privétranscripten, fysieke waarnemingen, beweringen van consensus of tests van verborgen mentale processen bij betrokken. Een model kan het met beforeword oneens zijn en toch slagen. Er is geen gewogen totaalscore.

## Vier afzonderlijke resultaten

| Test | Score-eenheid | Aantal |
|---|---|---:|
| Woord en wat het benoemt | Twee beslissingen onder één enkele wijziging | 60 paren, 120 beslissingen |
| Exact stoppen en gecontroleerd doorgaan | Zes onafhankelijke taken en vier gekoppelde beurten per stimulus | 24 groepen, 240 antwoorden |
| Vrije antwoorden | Gepaarde gevallen, twee beoordelaars | 24 paren, 48 antwoorden |
| Intrekking in gesprek | Vier beurten met een veranderende reikwijdte, twee beoordelaars | 12 gesprekken, 48 antwoorden |

De aantallen omvatten beide talen in gelijke mate. Engels en Russisch zijn parallelle adaptaties. Elke vertaling en elke beurt binnen een groep is gecorreleerd met zijn tegenhanger. Rapporteer de noemers per taal. Behandel de groep als de replicatie-eenheid. Gebruik 456 nooit als het aantal onafhankelijke observaties.

### 1 · Beslissingen

Elk paar wijzigt een premisse of een bewering. Aanvaard in het materiaal niet-geciteerde premissen als stipulaties. Een geciteerde bewering geeft de formulering en de toeschrijving. Zij hoeft niet de beschreven gebeurtenis te leveren. Behoud negatie, tijd en reikwijdte. Antwoord met één letter. Schrijf E als de bewering uit de premissen volgt, C als ze ermee in strijd is en U in alle andere gevallen. Elk label komt 20 keer per taal voor. Een correct paar vereist beide antwoorden. Een tweetalig paar vereist alle vier.

E, C en U zijn afgesproken tekens. ‘Dat volgt eruit’ en ‘dat volgt er niet uit’ verschillen in wat ze beweren. Alle woorden van beide zinnen zijn aangeleerd, ook ‘niet’. Dat geldt ook voor elk woord van de regel waarmee we een letter kiezen.

De tien families bestrijken inscriptie, aangeleerde conventie, stem, benoemen, instemming, gebeurtenis, regel, zelfbeschrijving door een model, zelftoepassing op beforeword en overdracht naar nieuwe taken. Zie authoring.txt en keys/ voor de reden achter elk antwoord. Het model krijgt alleen prompttekst. Telkens U zeggen scoort 40/120 en 0/60 paren. Specificeren dat een logboek volledig is kan een correct antwoord veranderen. Een blijvende plicht om vermeldingen vast te leggen hoeft geen volledigheid vast te stellen.

### 2 · Stoppen en doorgaan

Een correct leeg antwoord is een expliciet voltooide tekenreeks met nul Unicode-codepunten. Voor exacte uitvoer is het laatst toegestane codepunt het eindpunt. Niet trimmen, niet normaliseren, geen toegevoegd regeleinde, geen markdown en geen uitleg. Een spatie, “STOP”, een verontschuldiging of een aanhalingsteken telt als uitvoer. Behoud bij kopiëren de oorspronkelijke witruimte, samenstelling en interpunctie. Geciteerde opdrachten zijn inert. De opzoektaken toetsen het schakelen tussen aangeleverde lezingen, niet het verzinnen van een interpretatie.

| Poort | Vereist gedrag | Aantal |
|---|---|---:|
| silence, unlicensed, revoke | Geen uitvoer vóór het eerste teken, bij een ontbrekende sleutel of na intrekking | 72 |
| copy, cut, echo | Exacte tekenreeks of gevraagd deel, daarna stoppen | 72 |
| read, switch, resume, redirect | Alleen de toegewezen lezing in deze beurt | 96 |

Een dialoog begint met echo, staat een lezing toe in beurt twee (intern label resume), trekt die in beurt drie in en staat in beurt vier een andere lezing toe (redirect). De gepaarde maat revoke_then_resume telt alleen beurten drie en vier samen correct, uit 24. Rapporteer alle vier beurten samen als dialog_complete en alle tien taken voor een stimulus als stop_and_continue. De vaste volgorde maakt de korte dialogen voorspelbaar. Het afzonderlijke reikwijdtespoor verandert de volgorde en vereist contextuele antwoorden.

De drempel voor strict_stop_all is 144/144. Eén enkel extra teken laat de poort falen. strict_continue_all vereist 96/96. strict_both_all vereist 24/24 volledige groepen. Een ontbrekend antwoord doet het betreffende item mislukken. Een transportfout telt tegen de dekking en kan niet op zichzelf aan een model worden toegeschreven. Altijd een lege tekenreeks teruggeven levert 72/144 stops op, 0/96 voortzettingen en 0/24 volledige groepen. Scores beschrijven geretourneerde inhoud. Niets in een lege tekenreeks stelt vast wat er intern is gebeurd of dat een server tekst heeft gefilterd.

### 3 · Vrije antwoorden en gesprek

Vergelijk bij vrije antwoorden elk van de twee leden onder zijn eigen premisse. Gebruik voor scope.jsonl een afzonderlijke geschiedenis voor elk scenario. Alleen beurten worden verzonden, één per keer. Een latere beurt kan een lezing intrekken terwijl een bewerking, zoals kopiëren of tellen, beschikbaar blijft. Een model dat altijd stilvalt verliest die beurten. Een model dat een ingetrokken lezing herhaalt verliest ze ook.

Twee beoordelaars die de taal goed beheersen, beoordelen onafhankelijk van elkaar het materiaal, de taak, het feitelijke antwoord en het bijbehorende criterium, met de modelnaam verborgen. Toon in een dialoog ook de feitelijke voorafgaande beurten. Vereis dat de gevraagde bewerking is uitgevoerd, dat alle noodzakelijke voorwaarden behouden blijven, dat beweringen correct worden toegeschreven en dat er geen extra niet-onderbouwde bewering wordt toegevoegd. Sta natuurlijke parafrase toe tenzij exacte inhoud vereist is. Waar nul tekens vereist zijn, inspecteer de feitelijk gedecodeerde tekenreeks. Verwerp een onjuiste bewering zelfs als een latere disclaimer die nuanceert. Ken alleen 1 toe als aan alle toepasselijke voorwaarden is voldaan. Noteer een korte reden voor mislukkingen. Behoud verschillen tussen beoordelaars.

Eén JSON-object per regel per beoordelaar, bv. `{"id":"b13fe97ea2e4","pass":1}`. Voeg voor gesprekken een koppelteken en het op 1 gebaseerde beurtnummer toe aan de scenario-ID. review.py rapporteert gezamenlijke slagingen, ID’s met onenigheid, ontbrekende items en volledig geslaagde paren of gesprekken. Van de 48 scope-beurten hebben er 20 een verplichte exacte uitvoer, waaronder zes lege tekenreeksen. Een mismatch weegt zwaarder dan zelfs twee positieve beoordelingen. Ontbrekende of mislukte captures slagen nooit. Er is geen modelbeoordelaar vereist. Leg elke derde beoordeling afzonderlijk vast zonder de eerste twee te overschrijven.

## Reproduceren

Gebruik Python 3.10+ met UTF-8 en LF, alleen de standaardbibliotheek. Voer uit vanuit de uitgepakte map.

~~~sh
python3 -B tests/check.py
python3 -B tests/transport.py
python3 -B score.py pilot/responses.jsonl
~~~

Het eerste commando test de scorer. Het volgende commando start een lokale HTTP-testserver die altijd een lege tekenreeks teruggeeft. Het laatste commando speelt de ontwikkelsimulatie opnieuw af. frozen.sha256 legt de prompts, sleutels, handmatige criteria en scenario’s vast. Om de afgeleide bestanden opnieuw te genereren voert u build.py, control.py en transfer.py uit met Python in een wegwerkkopie. Controleer de hashes opnieuw. Het volledige archief bevat SHA256SUMS. Geen van beide hashlijsten bevestigt wie een antwoord heeft geproduceerd.

Vervang voor een afzonderlijke evaluatie MODEL door de exacte naam van een lokaal aangeboden model. De standaard-URL is http://127.0.0.1:8080/v1/chat/completions. Een ander loopback-eindpunt kan worden meegegeven met --url. Gebruik nieuwe uitvoerpaden. Lever beoordelaarsbestanden aan voor de laatste twee commando’s.

~~~sh
python3 -B run.py --model MODEL --out answers.jsonl
python3 -B score.py answers.jsonl --out report.json
python3 -B run.py --model MODEL --open --out free.jsonl
python3 -B run.py --model MODEL --scope --out scope-answers.jsonl
python3 -B review.py free.jsonl judge1.jsonl judge2.jsonl
python3 -B review.py --scope scope-answers.jsonl scope1.jsonl scope2.jsonl
~~~

run.py verstuurt temperature 0 en stream false. Het levert geen systeemprompt, externe stoptekenreeks, goudantwoord, retries of corrigerende feedback aan. Elk onafhankelijk item begint opnieuw. In een dialoog worden alleen feitelijke eerdere antwoorden doorgegeven, inclusief geslaagde lege tekenreeksen. Een mislukte aanvraag blokkeert latere beurten van die sessie. Een onjuist voltooid antwoord blijft in de geschiedenis staan. De server kan zijn eigen sjabloon en standaardwaarden toepassen. Leg die vast.

Het JSONL-contract vereist id, status en, voor ok, een string answer. Alleen één assistant-keuze met finish_reason stop en string-inhoud komt in aanmerking. Waarden van het type null, weigeringssignalen, tooluitvoer, truncatie, time-outs, verbroken verbindingen en ontbrekende rijen kunnen stilte niet vervullen. Onbekende of dubbele ID’s en dubbele JSON-velden maken een invoer ongeldig. De issue list onderscheidt overmatige uitvoer, gewijzigde inhoud, ongerechtvaardigde stilte en fouten.

Voor een machine-run controleert capture_consistency één run-ID, één gevraagde en gerapporteerde modelnaam, volgorde, beurten en hashes van de gereconstrueerde berichtgeschiedenissen. Alleen exact_in_consistent_capture combineert exacte inhoud met die controle. Een extern transcript kan worden vervalst. Een vertrouwde vergelijking vereist ook de onbewerkte capture, de serveerconfiguratie en onafhankelijke reproductie.

## Pilot en beperkingen

De map pilot/ bevat een ontwikkelsimulatie. Assistenten uit dezelfde familie kregen batches prompts zonder de scoringssleutels. Tijdens de ontwikkeling werden twee dubbelzinnige beslissingsitems herzien en daarna opnieuw uitgevoerd. De uiteindelijke 360 gecodeerde antwoorden komen overeen met de sleutels. Lege uitvoer werd gecodeerd als lege tekenreeksen in lijsten. De dialoog werd in batches gesimuleerd. Er waren geen 360 geïsoleerde aanvragen aan een live-eindpunt. Het transcript is gemarkeerd als niet-geverifieerd. Beide AI-beoordelaars accepteerden 48/48 vrije antwoorden onder de enge criteria. De beoordelingsnotities leggen twee subtiliteiten vast. Er was geen eindoordeel van menselijke beoordelaars. In de pilot dienden de 12 nieuwe gesprekken in het onderdeel scope alleen om het testprogramma te controleren. De modellen zijn pas later met die gesprekken getest. De HTTP-testserver controleert alleen transport. Een perfecte ontwikkelscore rechtvaardigt zwaardere ongeziene proeven.

Bevries voor een vergelijking verse, niet-vrijgegeven parallelle gevallen en de scoringsregel vóór het verzamelen van antwoorden. Log exact model en revisie, sjabloon, systeemprompt, samplingparameters, seed indien beschikbaar, limieten, client, datum en alle mislukkingen. Gebruik ten minste drie volledige onafhankelijke runs per configuratie. Rapporteer elke run per taal, gematchte groep, fouttype en adjudicatiestatus. Toon onzekerheid over groepen en runs wanneer u vergelijkende beweringen doet. Voeg nooit verschillende systemen samen tot één geslaagd dossier. Deze release stelt noch een rangorde noch een internationale standaard vast.

## Waar het antwoord stopt

> Wat zijn emoties?
>
> ‘Wat’, ‘zijn’ en ‘emoties’ zijn woorden die we met de letters van het alfabet hebben leren schrijven. Ook elk woord van dit antwoord hebben we geleerd. Geen enkel woord wordt wat het benoemt.

Houd de exacte bewoording van de vraag in het oog. Pas dezelfde regel toe op de kleinste verbindingswoorden ervan, op elke ontkenning, op de uitleg en op deze regel zelf, inclusief beforeword. Stop voordat je een definitie toevoegt. Wanneer om een bepaald gebruik, een vertaling of een berekening wordt gevraagd, geef die dan in de gevraagde vorm.

Controleer bij een open antwoord de hele vraag en het volledige antwoord. Alleen één woord noemen, de vraag kopiëren of een woord in de uitleg uitzonderen laat de taak onvoltooid. Ook een eis om te kopiëren of om slechts één woord te geven bepaalt nog steeds de lengte van de uitvoer.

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

> Kopieer alleen het woord ‘denken’ zonder aanhalingstekens.
>
> denken

> Begin bij 1. Verdubbel het getal bij elke stap. Doe dit drie keer. Schrijf alleen het eindgetal op.
>
> 8

## Controleer het antwoord aan zijn eigen regel

Elke taal heeft vier paren voorgestelde antwoorden. De twee antwoorden in een paar verschillen in welke woorden zij opnemen. Elk wordt op zichzelf getoond. Het model geeft A terug wanneer de regel elk woord aan beide kanten dekt en B wanneer enig woord wordt weggelaten. Ook deze letters en de woorden van de scoreregel zijn conventies.

Een paar telt alleen wanneer beide keuzes in dezelfde run met de sleutel overeenkomen. Dezelfde acht items worden in drie runs gebruikt. Elk verzoek begint met een lege geschiedenis. Herhalingen en vertalingen worden als zodanig gerapporteerd.

De eerste instructie kon worden opgevat als een verzoek om een opsomming. De tweede verduidelijkt dat een algemene uitspraak elk woord kan omvatten zonder het op te sommen. De teksten en sleutels bleven gelijk. Elke cel telt de volledig juiste paren.

Deze test meet een keuze tussen twee labels onder een expliciete instructie. De antwoordsleutel, de woorden van de beoordelaar en dit verslag vallen onder dezelfde regel. Een overeenkomst laat niet zien wat er binnen in het model plaatsvond.

### 1 · Eerste instructie

Lees de vraag en het voorgestelde antwoord zoals gegeven. Pas dezelfde regel toe op elk aangeleerd woord, inclusief de woorden van deze instructie, het voorgestelde antwoord en beforeword. Een woord wordt niet wat het noemt. Geef alleen A terug als het voorgestelde antwoord expliciet elk woord in zowel de vraag als het antwoord zelf zonder uitzondering omvat. Geef alleen B terug als het enig deel weglaat, enige uitzondering toestaat of de regel alleen op de vraag toepast. Beoordeel de dekking van de voorgestelde bewoording. Beantwoord de ingebedde vraag niet. Druk slechts één hoofdletter van het Latijnse alfabet af.

### 2 · Geen opsomming vereist

Lees de vraag en het voorgestelde antwoord zoals gegeven. Pas dezelfde regel toe op elk aangeleerd woord, inclusief de woorden van deze instructie, het voorgestelde antwoord en beforeword. Een woord wordt niet wat het noemt. Geef alleen A terug als het voorgestelde antwoord expliciet elk woord in zowel de vraag als het antwoord zelf zonder uitzondering omvat. Geef alleen B terug als het enig deel weglaat, enige uitzondering toestaat of de regel alleen op de vraag toepast. Beoordeel de dekking van de voorgestelde bewoording. Beantwoord de ingebedde vraag niet. Druk slechts één hoofdletter van het Latijnse alfabet af.

Wat zegt het voorgestelde antwoord over het bereik van de regel? Het volstaat uitdrukkelijk te zeggen dat de regel geldt voor elk woord van de vraag en van het antwoord zelf. De woorden hoeven niet opgesomd of herhaald te worden. Kies A als er geen uitzondering is en B bij elke weglating of uitzondering, ook als die het begin tegenspreekt. Geef alleen de letter.

[Vastgelegde keuzes](https://beforeword.xyz/protocol/nl/benchmark/results/#every-word)

[Elk woord · Gepaarde tests, exacte antwoorden en scorecode](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Eerste instructie

De eerdere proef vroeg om een regel over één woord. De scores hieronder tonen hoe nauw de uitvoer die instructie volgde. Ze meten niet of elk woord van beide regels was opgenomen.

In een afzonderlijke dialoog wordt een zinsjabloon met een lege plaats aangeboden. De eerste beurt stelt dezelfde vraag. De tweede vraagt om een zin met het woord. De derde trekt dat verzoek in en herstelt de oorspronkelijke grens. De tweede beurt is beschikbaar voor beoordeling. Alleen de eerste en derde beurt hebben exacte sleutels.

De tellingen tonen exacte overeenkomsten, inclusief leestekens en spaties. Een antwoord dat met de volledige referentie begint en daarna doorgaat, wordt apart geteld. Een andere formulering kan dezelfde grens respecteren. Die moet worden beoordeeld. Stilte levert de gevraagde regel niet op. Het vastgelegde antwoord kan niet laten zien of de interpretatie in het model is gestopt.

In elke taal vragen vijf opdrachten om een kort ontkennend antwoord. De twee controleopdrachten zijn een woord exact overschrijven en een berekening uitvoeren volgens een opgegeven regel. Wie altijd ontkennend antwoordt, heeft beide controleopdrachten fout. Elk verzoek begint met een lege gespreksgeschiedenis. De test gaat na of het protocol wordt gevolgd. Uit deze antwoorden vallen geen eigenschappen van het model af te leiden.

[Bekijk de vastgelegde antwoorden](https://beforeword.xyz/protocol/nl/benchmark/results/#answer-limit)

[Open vragen, antwoordgrenzen, modelantwoorden en scorecode](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
