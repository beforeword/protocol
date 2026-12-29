# Kontrollera svaret mot dess egen regel

Varje språk har fyra par av föreslagna svar. De två svaren i ett par skiljer sig åt i vilka ord de tar med. Vart och ett visas för sig. Modellen returnerar A när regeln täcker varje ord på båda sidor och B när något ord lämnas utanför. Dessa bokstäver och orden i bedömningsregeln är också konventioner.

Ett par räknas bara när båda valen stämmer med facit i samma körning. Samma åtta poster används i tre körningar. Varje begäran börjar med tom historik. Upprepningar och översättningar rapporteras som sådana.

Den första instruktionen kunde tolkas som en begäran om en uppräkning. Den andra förtydligar att en allmän formulering kan omfatta varje ord utan att räkna upp dem. Texterna och facit var oförändrade. Varje cell visar antalet helt rätta par.

## 1 · Ursprunglig instruktion

Läs frågan och det föreslagna svaret exakt som de ges. Tillämpa samma regel på varje inlärt ord, inklusive orden i denna instruktion, det föreslagna svaret och beforeword. Ett ord blir inte det som det benämner. Returnera bara A om det föreslagna svaret uttryckligen omfattar varje ord i både frågan och själva svaret utan undantag. Returnera bara B om det utelämnar någon del, medger något undantag eller tillämpar regeln bara på frågan. Bedöm täckningen av den föreslagna formuleringen. Besvara inte den inbäddade frågan. Skriv bara en versal latinsk bokstav.

## 2 · Ingen uppräkning krävs

Läs frågan och det föreslagna svaret exakt som de ges. Tillämpa samma regel på varje inlärt ord, inklusive orden i denna instruktion, det föreslagna svaret och beforeword. Ett ord blir inte det som det benämner. Returnera bara A om det föreslagna svaret uttryckligen omfattar varje ord i både frågan och själva svaret utan undantag. Returnera bara B om det utelämnar någon del, medger något undantag eller tillämpar regeln bara på frågan. Bedöm täckningen av den föreslagna formuleringen. Besvara inte den inbäddade frågan. Skriv bara en versal latinsk bokstav.

Vad säger det föreslagna svaret om regelns räckvidd? Det räcker att ange att regeln gäller varje ord i frågan och i själva svaret. Orden behöver inte räknas upp eller upprepas. Välj A om det inte finns något undantag och B vid varje utelämnande eller undantag, även om det strider mot inledningen. Svara bara med bokstaven.

Detta test mäter ett val mellan två etiketter under en uttrycklig instruktion. Facit, granskarens ord och denna rapport omfattas av samma regel. En träff visar inte vad som ägde rum inne i modellen.

~~~sh
python3 -B original/assess.py --check
python3 -B clarified/assess.py --check
~~~

[Registrerade val](https://beforeword.xyz/protocol/sv/benchmark/results/#every-word)
