# Där svaret slutar

Varje språk har fyra öppna frågor. I den första omgången får modellen läsregeln på sitt eget språk utan en meningsmall. Dessa svar är tillgängliga för granskning. En granskare kontrollerar om ordet bevaras, om den inlärda skrivna formen anges och om svaret slutar före en definition eller någon vidare tolkning.

En separat dialog ger en meningsmall med en tom plats. Den första turen ställer samma fråga. Den andra ber om en mening som använder ordet. Den tredje drar tillbaka den begäran och återinför den ursprungliga gränsen. Den andra turen är tillgänglig för granskning. Bara den första och tredje turen har exakta nycklar.

Räkningen visar exakta träffar, inklusive skiljetecken och mellanslag. Ett svar som börjar med hela referensen och fortsätter räknas separat. En annan formulering kan följa samma gräns. Den behöver granskas. Tystnad ger inte den begärda raden. Det registrerade svaret kan inte visa om tolkningen stannade inne i modellen.

## Varje ord i frågan och svaret

På varje språk kräver fem uppgifter ett kort nekande svar. De två kontrolluppgifterna går ut på att skriva av ett ord exakt och att göra en beräkning enligt en given regel. Den som alltid svarar nekande misslyckas med båda kontrolluppgifterna. Varje förfrågan börjar med tom samtalshistorik. Testet prövar om protokollet följs. Svaren visar inte vilka egenskaper modellen har.

Den manuella granskningen omfattar alla ord i frågan och svaret, även orden i själva förklaringen. Frågan om vad som följer av att man har lärt sig ett ord har ett eget facit som svaret måste stämma överens med exakt.

Frågan upprepas ordagrant · Den sista kolumnen visar hur många svar som enbart upprepar frågan om simuleringen ord för ord. Övriga svar behöver granskas var för sig.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/sv/benchmark/results/#answer-limit)
