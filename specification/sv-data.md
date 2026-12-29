# 15,000 fragment · Teckenantal och ordning

> listen  
> silent

Varje rad innehåller ett l, ett i, ett s, ett t, ett e och ett n. Om bokstäverna ordnas om blir det en annan rad. Enbart antalen kan inte tala om för oss vilken bokstav som kom först.

Vi kan räkna bokstäverna. ”Vi”, ”kan”, ”räkna” och ”bokstäverna” är också inlärda ord, precis som varje ord i den här förklaringen.

> `beforeword → drowerofeb → beforeword`

[Ladda ner indexet, teckenkartorna och offline-kontrollerna](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Täckning

Var och en av de 15 testomgångarna från 53 till 67 använde 1 000 fragment. Varje omgång innehöll 496 engelska fragment och 36 i var och en av 14 andra språkversioner. Det ger 7 440 engelska fragment och 540 per annan språkversion. Portugisiska och kinesiska har vardera två språkversionsetiketter.

| Mått | Antal |
| --- | ---: |
| Distinkta käll-URL:er | 3 867 |
| Värdnamn | 35 |
| Unicode-kodpunkter | 2 900 890 |
| UTF-8-byte | 3 723 451 |
| UTF-16-kodenheter | 2 900 893 |
| Kodpunkter per fragment | 20–919 |

Alla 15 000 ursprungliga strängar hade olika SHA-256-digest. Flera fragment kan komma från samma dokument. Olika digest fastställer inte oberoende observationer.

## Två poster för varje fragment

I båda filerna identifierar `wave` och `index` raden. Indexet löper från 0 till 999 i varje omgång.

**Indexet** i `fragments.jsonl` anger språkversion, URL, avsnitt, längder och digest för den exakta UTF-8-strängen. För omgångorna 53–63 kontrollerades texten och språkversionen för 11 000 indata mot arkiverade poster. Lokatorer identifierar stycken och, där de finns, meningar. För omgångorna 64–67 kontrollerades fildigesten för 1 067 fullständiga ögonblicksbilder och samtliga 4 000 bytespann. Startpositionen är inklusive och slutet är exklusive.

**Kartorna** i `signs.jsonl` anger bytebredden vid varje position, frekvensen för varje kodpunkt och digesten för sekvenserna i framåtriktad och omvänd ordning. I den nya körningen bevarade omvänd kodpunktsordning antalen och ändrade digesten i samtliga 15 000 fall. En andra omvändning återställde den ursprungliga ordningen. Att vända kodpunktsordningen kan dela ett visat tecken.

Arkivet utelämnar de ursprungliga passagerna och fullständiga källögonblicksbilderna. Kartorna visar antal och längder. Denna representation garanterar inte konfidentialitet.

## Offline-kontroller

Från den extraherade katalogen använder du Python 3.10 eller senare för att kontrollera båda filerna med avseende på täckning, ordning, längder och konsekvens.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

För att jämföra med de ursprungliga indata använder du en katalog som innehåller `wave53.json` till och med `wave67.json`. Varje fil är en array med 1 000 objekt med fälten `locale` och `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

Det sista kommandot bygger om alla tre postformerna, kontrollerar gränser, byteåterställning och permutation och skriver resultat till `replay/`. För att kontrollera fullständiga källögonblicksbilder för omgångorna 64–67 använder du `python3 -B validate.py --sources DIR`.

[Kärna](https://beforeword.xyz/protocol/sv/core/) · [Källor](https://beforeword.xyz/protocol/sv/sources/) · [Läsexempel](https://beforeword.xyz/protocol/sv/examples/)
