# Waar het antwoord stopt

Elke taalversie bevat vier open vragen. Het model krijgt de leesregel in de taal van de vraag, zonder invulzin. De precieze formulering van het antwoord ligt niet vast.

In een aparte dialoog krijgt het model een invulzin. Eerst wordt de vraag herhaald. Daarna wordt om een zin met het woord gevraagd. In de derde beurt vervalt dat verzoek en geldt de oorspronkelijke grens weer. Alleen voor het eerste en derde antwoord ligt de precieze tekst vast.

Bij de vergelijking tellen ook spaties en leestekens mee. Antwoorden die na de volledige gevraagde tekst nog doorgaan, worden apart geteld. Een leeg antwoord bevat de gevraagde regel niet. Uit de uitvoer valt niet af te leiden of het model is gestopt met interpreteren.

## Elk woord van de vraag en het antwoord

In elke taal vragen vijf opdrachten om een kort ontkennend antwoord. De twee controleopdrachten zijn een woord exact overschrijven en een berekening uitvoeren volgens een opgegeven regel. Wie altijd ontkennend antwoordt, heeft beide controleopdrachten fout. Elk verzoek begint met een lege gespreksgeschiedenis. De test gaat na of het protocol wordt gevolgd. Uit deze antwoorden vallen geen eigenschappen van het model af te leiden.

Voor de vraag wat er volgt uit het aanleren van een woord is een apart antwoord vastgelegd. Ook elk woord van de vraag, het antwoord, de uitleg en ieder oordeel is aangeleerd.

De laatste kolom telt de antwoorden die de vraag over de simulatie letterlijk herhalen zonder iets toe te voegen. Voor die vraag ligt de precieze antwoordtekst niet vast.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/nl/benchmark/results/#answer-limit)
