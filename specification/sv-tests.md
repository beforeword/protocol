# Tester och resultat

Programvarukontroller jämför indata och utdata. Att granska ett AI-svar kräver också att man undersöker vad svaret tillskriver materialet och var det stannar. Varje kontroll har sin egen måttenhet.

Ett test kan skriva ut ”godkänd”. Orden ”test”, ”godkänd” och ”förväntad” var också alla inlärda. Antalet nedan talar om vilka utdata som stämde med de angivna villkoren. Orden som används för att ange dessa villkor har samma status.

## Nuvarande kärnkontroller

Det medföljande kommandot `node check.mjs` klarade **100 av 100** fall. Av dessa testar 65 fall UTF-8-poster, inklusive 34 ogiltiga sekvenser. Sju redigeringsscenarier täcker 48 tillstånd och 560 gränsfrågor. De övriga 28 fallen testar felhantering.

Kommandot `node check.mjs --full` kör dessutom 91 tester från fem ursprungliga filer. Vissa indata överlappar, så antalen hålls åtskilda. Snabbkontrollen kräver Node.js 18 eller nyare. Den fullständiga sviten kräver Node.js 20 eller nyare.

En ny [körning på 15 000 fragment](https://beforeword.xyz/protocol/sv/dataset/) kontrollerade gränserna för 2 900 890 kodpunkter, tre postformer, återställning av byte och ändringar i teckenordning.

[Kärndesign](https://beforeword.xyz/protocol/sv/core/) · [Ladda ner kärnan och testerna](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Ladda ner kartorna och kontrollerna](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Arkiverade resultat för våg 53–67

Tabellen visar siffrorna från de tidigare rapporterna. Den primära kolumnen räknar indata som klarade de tekniska kontrollerna för den vågen. Nästa kolumn anger enhets- eller arbetartester. De sista två kolumnerna avser det tidigare läget `pairs`. Exakta par kontrollerades mot projektets positiva etiketter. Felaktiga markeringar räknades på kontroller. Ett streck betyder att parurval inte bedömdes.

| Omgång | Huvudkontroll | Tester | Exakta par | Felaktiga markeringar |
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

Material, programvara och kriterier ändrades mellan vågorna. Raderna kan inte ligga till grund för en enda framgångsgrad eller en rangordning.

## Vad varje våg mätte

**53–61.** Kontroller av det tidigare tillägget omfattade nya och historiska indata, ändringar i mellanrum och insändningsordning, ersättningar, dokument, kombinerade passager och tangentbordsscenarier. Tidsmätning registrerades separat. En passage kunde förekomma i flera grupper. En gränssnittskontroll kunde godkännas med en flagga för partiell analys.

**53.** Tabellen behåller det första resultatet. Den inledande tillgänglighetskontrollen utelämnade omgivande text. Rapporten redovisar en uppföljning på 1 172 fall, inklusive alla 173 inledande flaggor. Den slutliga kontrollen registrerade 1 000/1 000 primära indata och 4 608/4 608 fall i nio grupper.

**61–63.** Läget `pairs` missade det gemensamma målet i alla tre vågorna. Kriterierna krävde minst 95 % recall både totalt och för implicita länkar, minst 98 % precision och en andel felmarkeringar på högst 2 %.

**62–63.** I varje våg klarade dokumentkontroller 28/28 och belastningskontroller 84/84. Det separata antalet `full` var noll för båda grupperna. För indata på 10 000 UTF-16-enheter var de registrerade 95:e percentilerna för beräkningstiden 314.3 respektive 285.3 ms jämfört med ett mål på 200 ms. En ytterligare körning i våg 62 avbröts efter 200 av 250 svar. De följande 50 registrerades separat.

**64–65.** Våg 64 testade UTF-8-kartor i Node och Chrome och omfattade 250 739 celler och lika många webbläsarintervall. Våg 65 omfattade 12 000 redigeringstillstånd och 104 000 webbläsarintervall.

**66–67.** Våg 66 testade 5 000 markeringar och 1 000 återställningar i Chrome. Våg 67 använde Node och jsdom för 5 000 markeringar, 3 000 par och 9 000 vyer. En separat uppsättning demonstrationstester klarade 12/12. En jsdom-körning kan inte fastställa hur ett installerat Chrome-tillägg fungerade.

För våg 64–67 räknades varje vågs 1 000 indata en gång när båda rapporterna visade godkänt resultat med matchande digestvärden och antal lika med batchstorleken. Att avvisa felaktigt formaterade indata kunde vara det förväntade resultatet av ett godkänt test.

[Ladda ner de 15 rapporterna och de sammanställda resultaten](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Kör `python3 -B verify.py` för att kontrollera siffrorna och bygga om sammanfattningen i minnet. Använd `python3 -B verify.py --sources ARCHIVE_ROOT` för att jämföra den med originalrapporterna. Att sammanställa resultaten kör inte tillägget på nytt.

## Exempel och AI-svar

Den tidigare uppsättningen `seed` innehöll 120 exempel. Läsprotokoll 1.0.0 innehåller [32 genomarbetade exempel per språk](https://beforeword.xyz/protocol/sv/examples/) på engelska och ryska. Båda uppsättningarna är separata från den nya utvärderingen.

Det ursprungliga [AI-riktmärket](https://beforeword.xyz/protocol/sv/benchmark/) på engelska och ryska kräver totalt 456 svar, 228 per språk. Dessa omfattar 120 beslut, 240 stopp- och fortsättningsuppgifter, 48 fria svar och 48 turer i 12 samtal. Parade fall, översättningar och turer inom ett samtal är relaterade.

I den ursprungliga utvecklingspiloten matchade en batchsimulering 360/360 nycklar. Piloten grupperade uppmaningar i stället för att skicka 360 separata förfrågningar. Båda AI-granskarna godkände 48/48 fria svar. Den piloten omfattade varken oberoende mänsklig granskning eller modellkörningar på de 12 nya samtalen. Ett svar kan inte fastställa om interna processer stannade.

[Metod för AI-utvärdering](https://beforeword.xyz/protocol/sv/benchmark/method/) · [Källor](https://beforeword.xyz/protocol/sv/sources/) · [Ladda ner arkivet](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Där svaret slutar

> Vad är känslor?
>
> ”Vad”, ”är” och ”känslor” är ord som vi har lärt oss att skriva med alfabetets bokstäver. Vi har också lärt oss vartenda ord i det här svaret. Inget ord blir det som det betecknar.

Behåll den exakta frågan ”Vad är känslor?” i sikte. Tillämpa regeln på varje ord i den frågan, på varje ord i svaret och på förklaringen också. Lägg inte till en ny fråga, ändra inte skriftbilden och använd inte engelska inskott som ”beforeword”.

För ett öppet svar, kontrollera hela frågan och hela svaret. Att bara nämna ett ord, kopiera frågan eller undanta ett ord i förklaringen lämnar uppgiften ofullbordad. Ett krav att kopiera eller att bara ge ett ord sätter fortfarande utdatalängden.

> Vad är beforeword?
>
> Varje ord i frågan och i detta svar var inlärt. Skriften använder konventionella tecken. Inget ord blir det som det benämner. Inga undantag.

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
