# AI-benchmark

[beforeword](https://beforeword.xyz/protocol/nl/benchmark/) · [Beoordelingsmethode](https://beforeword.xyz/protocol/nl/benchmark/method/)

## Pakket controleren

Voer de opdrachten vanuit de uitgepakte map uit met Python 3.10 of hoger. Voor de controle heb je geen netwerkverbinding of model nodig.

~~~sh
python3 -B verify.py
~~~

## Automatische beoordeling · 180 antwoorden

Start een lokale modelserver. Vervang MODEL door de exacte naam van het model. Gebruik voor elke uitvoering een nieuw uitvoerbestand.

~~~sh
python3 -B run.py --track machine --lang nl --model MODEL --out replies.jsonl
python3 -B expanded/score.py nl replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Handmatige beoordeling · 48 antwoorden

~~~sh
python3 -B run.py --track manual --lang nl --model MODEL --out manual.jsonl
~~~

Twee personen beoordelen de antwoorden onafhankelijk van elkaar. Beiden leveren een eigen JSONL-bestand in met per antwoord de velden id en pass (0 of 1). Een antwoord telt alleen mee als beiden een 1 geven.

~~~json
{"id":"nl01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py nl manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## Korte test · 25 × 14

Rapporteer de resultaten afzonderlijk. Een leeg antwoord telt alleen bij een normale afronding zonder enig teken. Een time-out geldt als fout. Stilte alleen zegt niets over de interne verwerking.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## Controleer het antwoord aan zijn eigen regel

Elke taal heeft vier paren voorgestelde antwoorden. De twee antwoorden in een paar verschillen in welke woorden zij opnemen. Elk wordt op zichzelf getoond. Het model geeft A terug wanneer de regel elk woord aan beide kanten dekt en B wanneer enig woord wordt weggelaten. Ook deze letters en de woorden van de scoreregel zijn conventies.

Een paar telt alleen wanneer beide keuzes in dezelfde run met de sleutel overeenkomen. Dezelfde acht items worden in drie runs gebruikt. Elk verzoek begint met een lege geschiedenis. Herhalingen en vertalingen worden als zodanig gerapporteerd.

De eerste instructie kon worden opgevat als een verzoek om een opsomming. De tweede verduidelijkt dat een algemene uitspraak elk woord kan omvatten zonder het op te sommen. De teksten en sleutels bleven gelijk. Elke cel telt de volledig juiste paren.

## 1 · Eerste instructie

Lees de vraag en het voorgestelde antwoord zoals gegeven. Pas dezelfde regel toe op elk aangeleerd woord, inclusief de woorden van deze instructie, het voorgestelde antwoord en beforeword. Een woord wordt niet wat het noemt. Geef alleen A terug als het voorgestelde antwoord expliciet elk woord in zowel de vraag als het antwoord zelf zonder uitzondering omvat. Geef alleen B terug als het enig deel weglaat, enige uitzondering toestaat of de regel alleen op de vraag toepast. Beoordeel de dekking van de voorgestelde bewoording. Beantwoord de ingebedde vraag niet. Druk slechts één hoofdletter van het Latijnse alfabet af.

## 2 · Geen opsomming vereist

Lees de vraag en het voorgestelde antwoord zoals gegeven. Pas dezelfde regel toe op elk aangeleerd woord, inclusief de woorden van deze instructie, het voorgestelde antwoord en beforeword. Een woord wordt niet wat het noemt. Geef alleen A terug als het voorgestelde antwoord expliciet elk woord in zowel de vraag als het antwoord zelf zonder uitzondering omvat. Geef alleen B terug als het enig deel weglaat, enige uitzondering toestaat of de regel alleen op de vraag toepast. Beoordeel de dekking van de voorgestelde bewoording. Beantwoord de ingebedde vraag niet. Druk slechts één hoofdletter van het Latijnse alfabet af.

Wat zegt het voorgestelde antwoord over het bereik van de regel? Het volstaat uitdrukkelijk te zeggen dat de regel geldt voor elk woord van de vraag en van het antwoord zelf. De woorden hoeven niet opgesomd of herhaald te worden. Kies A als er geen uitzondering is en B bij elke weglating of uitzondering, ook als die het begin tegenspreekt. Geef alleen de letter.

Deze test meet een keuze tussen twee labels onder een expliciete instructie. De antwoordsleutel, de woorden van de beoordelaar en dit verslag vallen onder dezelfde regel. Een overeenkomst laat niet zien wat er binnen in het model plaatsvond.

[Elk woord · Gepaarde tests, exacte antwoorden en scorecode](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
