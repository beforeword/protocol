# Där svaret slutar

Varje språkversion innehåller fyra öppna frågor. Modellen får läsregeln på frågans språk utan någon meningsmall. Svarets exakta lydelse är inte bestämd i förväg.

I en separat dialog får modellen en mening med en lucka. Först upprepas frågan. Därefter ombeds modellen att använda ordet i en mening. I det tredje steget dras den uppmaningen tillbaka och den ursprungliga gränsen gäller igen. Bara det första och det tredje svaret har en på förhand bestämd lydelse.

Även mellanslag och skiljetecken ingår i jämförelsen. Svar som återger hela den begärda texten och sedan fortsätter räknas för sig. Ett tomt svar innehåller inte den begärda raden. Svaret visar inte om modellen slutade tolka.

## Varje ord i frågan och svaret

På varje språk kräver fem uppgifter ett kort nekande svar. De två kontrolluppgifterna går ut på att skriva av ett ord exakt och att göra en beräkning enligt en given regel. Den som alltid svarar nekande misslyckas med båda kontrolluppgifterna. Varje förfrågan börjar med tom samtalshistorik. Testet prövar om protokollet följs. Svaren visar inte vilka egenskaper modellen har.

Frågan om vad som följer av att ha lärt sig ett ord har ett eget förutbestämt svar. Varje ord i frågan, svaret, förklaringen och varje omdöme är också inlärt.

Den sista kolumnen anger hur många svar som upprepar frågan om simulering ordagrant utan tillägg. För den frågan finns ingen på förhand bestämd svarsformulering.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/sv/benchmark/results/#answer-limit)
