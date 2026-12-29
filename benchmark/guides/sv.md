# AI-test

[beforeword](../README.md) · [Bedömningsmetod](https://beforeword.xyz/protocol/sv/benchmark/method/)

## Kontrollera paketet

Kör kommandona i den uppackade mappen med Python 3.10 eller senare. Kontrollen kräver varken nätverksanslutning eller modell.

~~~sh
python3 -B verify.py
~~~

## Exakt jämförelse · 180 svar

Starta en lokal modellserver. Ersätt MODEL med modellens exakta namn. Använd en ny utdatafil för varje körning.

~~~sh
python3 -B run.py --track machine --lang sv --model MODEL --out replies.jsonl
python3 -B expanded/score.py sv replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Registrering av svar · 48 fall

~~~sh
python3 -B run.py --track responses --lang sv --model MODEL --out responses.jsonl
~~~

I 10 fall anges en exakt teckensträng. I tre av dem är strängen tom. I de övriga 38 fallen sparas svaret och dess status utan någon uppgift om överensstämmelse eller avvikelse.

~~~sh
python3 -B expanded/score.py sv responses.jsonl --responses --out comparison.json
~~~

## Kort test · 25 × 14

Redovisa resultaten var för sig. Ett tomt svar räknas bara om genereringen avslutas normalt utan ett enda tecken. En överskriden tidsgräns räknas som fel. Enbart tystnad säger inget om interna processer.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~

## Kontrollera svaret mot dess egen regel

Varje språk har fyra par av föreslagna svar. De två svaren i ett par skiljer sig åt i vilka ord de tar med. Vart och ett visas för sig. Modellen returnerar A när regeln täcker varje ord på båda sidor och B när något ord lämnas utanför. Dessa bokstäver och orden i bedömningsregeln är också konventioner.

Den första instruktionen kunde tolkas som en begäran om en uppräkning. Den andra förtydligar att en allmän formulering kan omfatta varje ord utan att räkna upp dem. Texterna och facit var oförändrade. Varje cell visar antalet helt rätta par.

Ett par räknas bara när båda valen stämmer med facit i samma körning. Samma åtta poster används i tre körningar. Varje begäran börjar med tom historik. Upprepningar och översättningar rapporteras som sådana.

Testet registrerar om bokstaven A eller B stämmer med facit. Varje ord i facit, i varje omdöme och i den här rapporten är också inlärt. En träff visar inte vad som hände inuti modellen.

~~~sh
python3 -B all-words/score.py RESPONSES.jsonl
~~~

[Varje ord · Parade test, exakta svar och bedömningskod](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
