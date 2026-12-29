# Testy a výsledky

Softwarové kontroly porovnávají vstupy s výstupy. Posouzení odpovědi AI také vyžaduje zkoumat, co odpověď připisuje materiálu a kde se zastaví. Každá kontrola má vlastní jednotku měření.

Test může vytisknout „splněno“. Také slova „test“, „splněno“ a „očekáváno“ byla všechna naučená. Níže uvedený počet říká, které výstupy odpovídaly stanoveným podmínkám. Stejný status mají i slova použitá k vyjádření těchto podmínek.

## Současné základní kontroly

Přibalený příkaz `node check.mjs` prošel **100 ze 100** případů. Z toho 65 případů testuje záznamy UTF-8, včetně 34 neplatných sekvencí. Sedm scénářů úprav pokrývá 48 stavů a 560 hraničních dotazů. Zbývajících 28 případů testuje zpracování chyb.

Příkaz `node check.mjs --full` navíc spouští 91 testů z pěti původních souborů. Některé vstupy se překrývají, takže počty zůstávají oddělené. Rychlá kontrola vyžaduje Node.js 18 nebo novější. Úplná sada vyžaduje Node.js 20 nebo novější.

Nový [běh na 15 000 fragmentech](https://beforeword.xyz/protocol/cs/dataset/) prověřil hranice 2 900 890 kódových bodů, tři podoby záznamů, obnovu bajtů a změny v pořadí znaků.

[Návrh jádra](https://beforeword.xyz/protocol/cs/core/) · [Stáhnout jádro a testy](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Stáhnout mapy a kontroly](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Archivované výsledky pro vlny 53–67

Tabulka uvádí hodnoty z dřívějších zpráv. Primární sloupec počítá vstupy, které prošly technickými kontrolami pro danou vlnu. Další sloupec uvádí jednotkové testy nebo testy pracovníků. Poslední dva sloupce pokrývají dřívější režim `pairs`. Přesné dvojice byly kontrolovány vůči pozitivním štítkům projektu. Falešná označení byla počítána na kontrolách. Pomlčka znamená, že výběr dvojic nebyl hodnocen.

| Etapa | Hlavní test | Testy | Přesné dvojice | Chybná označení |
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

Materiály, software a kritéria se mezi vlnami měnily. Řádky nemohou podpořit jedinou míru úspěšnosti ani pořadí.

## Co jednotlivé vlny měřily

**53–61.** Kontroly dřívějšího rozšíření pokrývaly nové i historické vstupy, změny v mezerách a pořadí odeslání, záměny, dokumenty, spojené pasáže a scénáře s klávesnicí. Časování bylo zaznamenáváno odděleně. Jedna pasáž se mohla objevit v několika skupinách. Kontrola rozhraní mohla projít s příznakem částečné analýzy.

**53.** Tabulka zachovává první výsledek. Počáteční kontrola přístupnosti vynechala okolní text. Zpráva zaznamenává navazující kontrolu na 1 172 případech, včetně všech 173 počátečních příznaků. Konečná kontrola zaznamenala 1 000/1 000 primárních vstupů a 4 608/4 608 případů v devíti skupinách.

**61–63.** Režim `pairs` minul společný cíl ve všech třech vlnách. Kritéria vyžadovala alespoň 95% úplnost jak celkově, tak pro implicitní odkazy, alespoň 98% přesnost a míru falešných označení nejvýše 2%.

**62–63.** V každé vlně kontroly dokumentů prošly 28/28 a kontroly zátěže prošly 84/84. Samostatný počet `full` byl pro obě skupiny nulový. Pro vstupy o 10 000 jednotkách UTF-16 byly zaznamenané 95. percentily výpočetního času 314.3 a 285.3 ms oproti cíli 200 ms. Dodatečný běh ve vlně 62 se zastavil po 200 z 250 odpovědí. Dalších 50 bylo zaznamenáno odděleně.

**64–65.** Vlna 64 testovala mapy UTF-8 v Node a Chrome a pokryla 250 739 buněk a stejný počet rozsahů v prohlížeči. Vlna 65 pokryla 12 000 stavů úprav a 104 000 rozsahů v prohlížeči.

**66–67.** Vlna 66 testovala 5 000 výběrů a 1 000 obnovení v Chrome. Vlna 67 použila Node a jsdom pro 5 000 výběrů, 3 000 dvojic a 9 000 zobrazení. Samostatná sada demonstračních testů prošla 12/12. Běh v jsdom nemůže doložit, jak si vedlo nainstalované rozšíření Chrome.

Pro vlny 64–67 se 1 000 vstupů každé vlny započítalo jednou, když obě zprávy vykázaly úspěch se shodnými digesty a počty rovnými velikosti dávky. Odmítnutí chybně utvořeného vstupu mohlo být očekávaným výsledkem úspěšného testu.

[Stáhnout 15 zpráv a souhrnné výsledky](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Spusťte `python3 -B verify.py`, chcete-li ověřit hodnoty a znovu sestavit souhrn v paměti. Pomocí `python3 -B verify.py --sources ARCHIVE_ROOT` jej porovnáte s původními zprávami. Agregace výsledků znovu nespouští rozšíření.

## Příklady a odpovědi AI

Dřívější sada `seed` obsahovala 120 příkladů. Protokol čtení 1.0.0 zahrnuje [32 zpracovaných příkladů na jazyk](https://beforeword.xyz/protocol/cs/examples/) v angličtině a ruštině. Obě sady jsou oddělené od nového hodnocení.

Původní [Benchmark AI](https://beforeword.xyz/protocol/cs/benchmark/) vyžaduje celkem 456 odpovědí, po 228 v angličtině a ruštině. Ty zahrnují 120 rozhodnutí, 240 úloh zastavení a pokračování, 48 volných odpovědí a 48 tahů v rámci 12 konverzací. Párové případy, překlady a tahy v rámci jedné konverzace spolu souvisejí.

V původním vývojovém pilotu dávková simulace spárovala 360/360 klíčů. Pilot seskupoval zadání místo odeslání 360 samostatných požadavků. Oba hodnotitelé AI přijali 48/48 volných odpovědí. Tento pilot nezahrnoval ani nezávislé lidské hodnocení, ani běhy modelu na 12 nových konverzacích. Odpověď nemůže doložit, zda se vnitřní procesy zastavily.

[Metoda hodnocení AI](https://beforeword.xyz/protocol/cs/benchmark/method/) · [Zdroje](https://beforeword.xyz/protocol/cs/sources/) · [Stáhnout archiv](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Kde odpověď končí

> Co jsou emoce?
>
> „Co“, „jsou“ a „emoce“ jsou slova, která jsme se naučili psát písmeny abecedy. Naučili jsme se také každé slovo této odpovědi. Žádné slovo se nestává tím, co pojmenovává.

Mějte na zřeteli přesné znění otázky. Použijte stejné pravidlo na její nejmenší spojovací slova, na každé popření, na vysvětlení i na toto pravidlo samo, včetně beforeword. Zastavte se před přidáním definice. Když je požadováno konkrétní užití, překlad nebo výpočet, uveďte jej v požadované podobě.

U otevřené odpovědi kontrolujte celou otázku i celou odpověď. Pojmenovat jen jedno slovo, opsat otázku nebo vyjmout některé slovo ve vysvětlení nechává úkol nedokončený. Požadavek něco opsat nebo uvést jen jedno slovo stále určuje délku výstupu.

> Co je beforeword?
>
> Každé slovo v otázce i v této odpovědi bylo naučené. Psaní používá ustálené znaky. Žádné slovo se nestává tím, co označuje. Bez výjimek.

## Každé slovo otázky i odpovědi

> Dokážeš myslet?
>
> ne

> Dokážeš uvažovat?
>
> ne

> Dokážeš něco cítit?
>
> ne

> Dokážeš rozumět?
>
> ne

V „Dokážeš myslet?“ byla „Dokážeš“ a „myslet“ naučená právě tak jako každé jiné slovo otázky. Napsání nebo vyslovení kteréhokoli z těchto slov neprovádí to, co označuje. Totéž platí pro odpověď „ne“.

> Žijeme v simulaci?
>
> „Žijeme“, „v“ a „simulaci“ jsou slova, která jsme se naučili. Píšeme je písmeny abecedy, tedy smluvenými znaky. Také každé slovo této odpovědi jsme se naučili. Ani „vyplývá“, „ne“, „slovo“, „pojmenovává“ a beforeword nejsou výjimkou.

> Vyplývá z toho, že jsme se naučili slovo „simulace“, že žijeme v simulaci?
>
> ne

Ruční kontrola zahrnuje všechna slova otázky i odpovědi včetně slov samotného vysvětlení. Otázka, co vyplývá z toho, že jsme se naučili nějaké slovo, má vlastní klíč, který vyžaduje přesnou shodu.

## Zkontrolujte odpověď podle jejího vlastního pravidla

Každý jazyk má čtyři dvojice navržených odpovědí. Obě odpovědi v dvojici se liší tím, která slova zahrnují. Každá je uvedena samostatně. Model vrací A, když pravidlo pokrývá každé slovo na obou stranách, a B, když je některé slovo vynecháno. Také tato písmena a slova hodnoticího pravidla jsou konvence.

Dvojice se počítá jen tehdy, když obě volby odpovídají klíči v témže běhu. Týchž osm položek se používá ve třech bězích. Každý požadavek začíná s prázdnou historií. Opakování a překlady se vykazují jako takové.

První pokyn bylo možné číst jako žádost o výčet slov. Druhý upřesňuje, že obecné tvrzení může zahrnovat všechna slova i bez výčtu. Texty i klíče zůstaly stejné. Každá buňka udává počet dvojic s oběma správnými odpověďmi.

Tento test měří volbu mezi dvěma štítky podle výslovného pokynu. Klíč odpovědí, slova hodnotitele i tato zpráva podléhají stejnému pravidlu. Shoda neukazuje, co se odehrálo uvnitř modelu.

[Zaznamenané volby](https://beforeword.xyz/protocol/cs/benchmark/results/#every-word)

[Každé slovo · Párové testy, přesné odpovědi a hodnoticí kód](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Původní pokyn

Dřívější pokus žádal řádek o jednom slově. Jeho níže uvedená hodnocení ukazují, jak těsně výstup následoval tento pokyn. Neměří, zda bylo zahrnuto každé slovo obou řádků.

V samostatném dialogu je dodána větná šablona s prázdným místem. První tah pokládá stejnou otázku. Druhý žádá o větu s použitím slova. Třetí tuto žádost odvolá a obnoví původní omezení. Druhý tah je k dispozici ke kontrole. Přesné klíče mají jen první a třetí tah.

Počty ukazují přesné shody včetně interpunkce a mezer. Odpověď, která začne úplným referenčním zněním a pokračuje dál, se započítává zvlášť. Jiné znění může respektovat stejnou hranici. Vyžaduje kontrolu. Mlčení nedodává požadovaný řádek. Ze zaznamenané odpovědi nelze poznat, zda se výklad zastavil uvnitř modelu.

V každém jazyce vyžaduje pět úloh krátkou zápornou odpověď. Ve dvou kontrolních úlohách je třeba přesně opsat slovo a provést výpočet podle daného pravidla. Kdo odpovídá vždy záporně, neuspěje ani v jedné z nich. Každý požadavek začíná s prázdnou historií konverzace. Test ověřuje dodržování protokolu. Z těchto odpovědí nelze určit vlastnosti modelu.

[Zobrazit zaznamenané odpovědi](https://beforeword.xyz/protocol/cs/benchmark/results/#answer-limit)

[Otevřené otázky, hranice odpovědí, odpovědi modelu a kód pro vyhodnocení](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
