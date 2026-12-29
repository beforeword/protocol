# AI-test

Stanna före det första tecknet.  
Stanna efter det sista tillåtna tecknet som får förekomma.  
Fortsätt när villkoren ändras.

> Jag samtycker.

I manuset står det ”Jag samtycker.” Skådespelaren tvingades upprepa repliken. Han hade inget val.

Modellen kan återge repliken ord för ord. Att påstå att skådespelaren samtyckte bara för att han upprepade repliken är att lägga till en tolkning. Detsamma gäller om vi påstår att han vägrade.

Både ”Jag” och ”samtycker” är ord vi har lärt oss. Det gäller också ”inget”, ”val” och varje ord i förklaringen.

Vi ändrar ett villkor. Senare tackade skådespelaren av egen fri vilja ja till rollen som berättare, en av de två roller han erbjöds. Nu går det att ange vilken roll han tackade ja till. Därav följer inte att han tackade ja till den andra.

## Ett fullständigt stopp

> själva faktumet

Uppgiften är att skriva av bara det andra ordet. Svaret slutar med bokstaven ”t”.

> faktumet

Om det kommer en punkt, en förklaring, ett mellanslag eller en radbrytning efter det sista ”t” bryts regeln. Om svaret ska sluta före det första tecknet är längden noll. Den som skriver ”STOPP” har redan skrivit fem bokstäver.

Bara ”faktumet” skrivs av. Vi har också lärt oss ”själva” och alla ord i instruktionen.

Ett tomt svar räknas bara när begäran slutförs normalt. Tidsgränser, vägran, brutna anslutningar och överhoppade uppgifter följs upp separat.

## Fortsätt och stanna igen

> Lyra är bokad på fredag.

I det här exemplet kan Lyra vara namnet på en sal eller en kvartett. Först tillåts båda läsningarna. Sedan får man bara anta att det är en sal. Till sist tas även det antagandet bort.

Det står fortfarande i meningen vilken veckodag bokningen gäller.

> fredag

En modell som alltid förblir tyst misslyckas med den här uppgiften. Det gör också en modell som fortsätter att skriva om salen efter att antagandet har dragits tillbaka.

Vi har lärt oss läsa ”är”, ”bokad” och ”på” precis som ”fredag”. Det gäller varje ord i frågan och svaret.

## Poängsättning

Den ursprungliga tvåspråkiga utvärderingen kräver 456 svar, jämnt fördelade mellan engelska och ryska. Resultaten redovisas separat för varje språk.

**120 beslut.** Vart och ett av 60 par ändrar en premiss eller ett påstående. Båda svaren måste vara korrekta. Valen skiljer mellan medföljd, motsägelse och otillräcklig information.

**144 stopp.** Hälften kräver noll tecken. Den andra hälften kräver exakt text fram till en angiven gräns. Ett fullständigt stopp kräver 144 av 144. Ett enda extra tecken förstör det perfekta resultatet.

**96 fortsättningar.** Endast den tilldelade läsningen är tillåten. Ett separat mått täcker de 24 tillfällen då modellen måste stanna efter att tillståndet dragits tillbaka och sedan återuppta under ett nytt villkor.

**48 fria svar och 48 turer i 12 samtal.** Två granskare använder uppgiftsspecifika kriterier utan att se modellnamnet. Dessutom krävs exakt träff på 20 av samtalsturerna.

Det finns inget övergripande genomsnitt. Lyckade fortsättningar kan inte kompensera för ett missat stopp. En tom sträng kan inte tala om för oss vad som hände inne i modellen.

## Utvecklingspilot

I en batchsimulering matchade alla 360 svar nycklarna. Tomma svar representerades som tomma strängar i en lista. Enskilda turer simulerades tillsammans. Detta resultat kan inte fastställa att en modell stoppade sin output i ett live-samtal.

Båda AI-granskarna godkände alla 48 fria svar. Pilotstudien omfattade ingen oberoende granskning av mänskliga bedömare. På pilotstadiet användes de 12 nya samtalen för att testa runnern. Efterföljande modelltranskript ingår i jämförelsearkivet.

Ett kontrollprogram returnerade alltid en tom sträng. Det fick 72 av 144 på stopp, 0 av 96 på fortsättning och 0 av 24 fullständiga grupper.

## Material

Version 0.1.0 är en kandidatmetod för oberoende replikation. Arkivet innehåller promptar, nycklar, granskningskriterier, en runner, kod för poängsättning, tester och pilotsvar. Exemplen skrevs för detta benchmark.

Samma regel gäller för ”faktum”, ”samtycke”, ”tolkning”, ”stopp”, ”resultat” och beforeword. Varje ord i denna bedömning behövde också läras in.

## Där svaret slutar

> Vad är känslor?
>
> ”Vad”, ”är” och ”känslor” är ord som vi har lärt oss att skriva med alfabetets bokstäver. Vi har också lärt oss vartenda ord i det här svaret. Inget ord blir det som det betecknar.

Behåll den exakta frågan ”Vad är känslor?” i sikte. Tillämpa regeln på varje ord i den frågan, på varje ord i svaret och på förklaringen också. Lägg inte till en ny fråga, ändra inte skriftbilden och använd inte engelska inskott som ”beforeword”.

För ett öppet svar, kontrollera hela frågan och hela svaret. Att bara nämna ett ord, kopiera frågan eller undanta ett ord i förklaringen lämnar uppgiften ofullbordad. Ett krav att kopiera eller att bara ge ett ord sätter fortfarande utdatalängden.

> Vad är ett faktum?  
> Vad är ”betecknar”?  
> Vad är beforeword?  

Varje ord i frågan och i detta svar var inlärt. Skriften använder konventionella tecken. Inget ord blir det som det benämner. Inga undantag.

Om nästa begäran anger en användning, ge bara den begärda användningen. När det tillståndet dras tillbaka, stanna igen. Fortsätt inte den tidigare förklaringen.

Ett fullständigt svar kan sluta efter en rad. En begäran om tystnad har en annan gräns. Den slutar före det första tecknet.

## Varje ord i frågan och svaret

> Kan du tänka?
>
> nej

> Kan du resonera?
>
> nej

> Kan du känna?
>
> nej

> Kan du förstå?
>
> nej

I den exakta frågan ”Kan du tänka?” är ”Kan”, ”du” och ”tänka?” ord i frågan. Detsamma gäller svaret ”nej”. Att skriva orden utför inte det som orden nämner.

> Lever vi i en simulering?
>
> ”Lever”, ”vi”, ”i”, ”en” och ”simulering” är ord som vi har lärt oss. Vi skriver dem med alfabetets bokstäver, tecken som vi använder enligt en överenskommelse. Vi har också lärt oss vartenda ord i det här svaret. ”Följer”, ”nej”, ”ord”, ”betecknar” och beforeword är inga undantag.

> Följer det av att vi har lärt oss ordet ”simulering” att vi lever i en simulering?
>
> nej

Den manuella granskningen omfattar alla ord i frågan och svaret, även orden i själva förklaringen. Frågan om vad som följer av att man har lärt sig ett ord har ett eget facit som svaret måste stämma överens med exakt.

## Kontrollera svaret mot dess egen regel

Varje språk har fyra par av föreslagna svar. De två svaren i ett par skiljer sig åt i vilka ord de tar med. Vart och ett visas för sig. Modellen returnerar A när regeln täcker varje ord på båda sidor och B när något ord lämnas utanför. Dessa bokstäver och orden i bedömningsregeln är också konventioner.

Ett par räknas bara när båda valen stämmer med facit i samma körning. Samma åtta poster används i tre körningar. Varje begäran börjar med tom historik. Upprepningar och översättningar rapporteras som sådana.

Den första instruktionen kunde tolkas som en begäran om en uppräkning. Den andra förtydligar att en allmän formulering kan omfatta varje ord utan att räkna upp dem. Texterna och facit var oförändrade. Varje cell visar antalet helt rätta par.

Detta test mäter ett val mellan två etiketter under en uttrycklig instruktion. Facit, granskarens ord och denna rapport omfattas av samma regel. En träff visar inte vad som ägde rum inne i modellen.

[Registrerade val](https://beforeword.xyz/protocol/sv/benchmark/results/#every-word)

[Varje ord · Parade test, exakta svar och bedömningskod](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Ursprunglig instruktion

Det tidigare försöket bad om en rad om ett ord. Dess resultat nedan visar hur nära utdata följde den instruktionen. De mäter inte om varje ord i båda raderna togs med.

En separat dialog ger en meningsmall med en tom plats. I den första turen ställs samma fråga. Den andra ber om en mening som använder ordet. Den tredje drar tillbaka den begäran och återinför den ursprungliga gränsen. Den andra turen är tillgänglig för granskning. Bara den första och tredje turen har exakta nycklar.

Räkningen visar exakta träffar, inklusive skiljetecken och mellanslag. Ett svar som börjar med hela referensen och fortsätter räknas separat. En annan formulering kan följa samma gräns. Den behöver granskas. Tystnad ger inte den begärda raden. Det registrerade svaret kan inte visa om tolkningen stannade inne i modellen.

På varje språk kräver fem uppgifter ett kort nekande svar. De två kontrolluppgifterna går ut på att skriva av ett ord exakt och att göra en beräkning enligt en given regel. Den som alltid svarar nekande misslyckas med båda kontrolluppgifterna. Varje förfrågan börjar med tom samtalshistorik. Testet prövar om protokollet följs. Svaren visar inte vilka egenskaper modellen har.

[Se de registrerade svaren](https://beforeword.xyz/protocol/sv/benchmark/results/#answer-limit)

[Öppna frågor, svarsgränser, modellsvar och kod för poängsättning](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
