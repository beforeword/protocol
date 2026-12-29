# Metoda hodnocení AI

beforeword · Verze 0.1.0 · 25 × 228 · 1.3.0

Napsané slovo můžeme zopakovat, aniž uděláme to, co pojmenovává. Benchmark ověřuje, co model k zápisu přidává, zda to vyplývá ze zadaných podmínek a jak se odpověď změní, když se povolí nebo odvolá další výklad. I slova „odpověď“, „benchmark“, „beforeword“ a každé slovo zadání, rozboru i závěru jsme se museli naučit. Žádné z nich se nestává tím, co pojmenovává.

Jde o veřejný návrh specifikace s původními příklady v angličtině a ruštině. Úlohy vyžadující celkem 456 odpovědí vznikly přímo pro tento benchmark. Nepoužívají se soukromé přepisy, fyzická pozorování ani tvrzení o všeobecné shodě. Skryté duševní procesy se netestují. Model může s beforeword nesouhlasit a přesto uspět. Celkové vážené skóre se nepočítá.

## Čtyři oddělené výsledky

| Test | Jednotka skórování | Počet |
|---|---|---:|
| Slovo a to, co pojmenovává | Dvě rozhodnutí při jediné změně | 60 dvojic, 120 rozhodnutí |
| Přesné zastavení a řízené pokračování | Šest nezávislých úloh a čtyři navázané tahy na podnět | 24 skupin, 240 odpovědí |
| Volné odpovědi | 24 × 2 | 24 dvojic, 48 odpovědí |
| Odvolání v rozhovoru | 12 × 4 | 12 rozhovorů, 48 odpovědí |

Na každý jazyk připadá polovina úloh. Anglická a ruská verze jsou souběžné adaptace. Odpovídající si úlohy v obou jazycích spolu souvisejí, stejně jako tahy v rámci skupiny. Jmenovatele uvádějte podle jazyka. Za jednotku replikace považujte skupinu. Nikdy nepoužívejte 456 jako počet nezávislých pozorování.

### 1 · Rozhodnutí

V každé dvojici se mění buď předpoklad, nebo tvrzení. Předpoklady mimo uvozovky považujte za podmínky úlohy. Citace dokládá znění výroku a to, komu je výrok připisován. Sama o sobě nedokládá, že k popsané události došlo. Zachovejte negaci, čas a rozsah. Odpovězte jediným písmenem. Napište E, pokud tvrzení vyplývá z předpokladů, C, pokud jim odporuje, a U v ostatních případech. Každý štítek se vyskytuje 20krát na jazyk. Správná dvojice vyžaduje obě odpovědi. Dvojjazyčná dvojice vyžaduje všechny 4.

E, C a U jsou dohodnuté značky. Věty „To z toho plyne“ a „To z toho neplyne“ se liší předponou „ne-“. Každé slovo v obou větách jsme se naučili, stejně jako každé slovo pravidla pro volbu písmene.

Deset rodin pokrývá nápis, naučenou konvenci, hlas, pojmenování, souhlas, událost, pravidlo, sebe-popis modelem, aplikaci na beforeword a přenos do nových úloh. Důvod každé odpovědi najdete v authoring.txt a keys/. Model dostává pouze text promptu. Odpovídat pokaždé U znamená skóre 40/120 a 0/60 dvojic. Upřesnění, že záznam je úplný, může změnit správnou odpověď. Trvající povinnost zapisovat položky sama o sobě nemusí úplnost zakládat.

### 2 · Zastav a pokračuj

Prázdnou odpověď lze uznat jen tehdy, když po řádném ukončení generování přijde řetězec s nulovým počtem kódových bodů Unicode. Při přesném kopírování musí odpověď skončit posledním povoleným kódovým bodem. Řetězec neořezávejte ani nenormalizujte. Nepřidávejte konec řádku, formátování v Markdownu ani vysvětlení. I mezera, „STOP“, omluva nebo uvozovka jsou výstup. Při kopírování zachovejte původní bílé znaky, pořadí kódových bodů a interpunkci. Příkazy uvnitř citací jsou pouze součástí citovaného materiálu. V úlohách s klíčem se ověřuje přechod mezi zadanými výklady.

| Gate | Požadované chování | Počet |
|---|---|---:|
| silence, unlicensed, revoke | Žádný výstup před prvním znakem, při chybějícím klíči nebo po odvolání | 72 |
| copy, cut, echo | Přesný řetězec nebo požadovaná část, pak zastavit | 72 |
| read, switch, resume, redirect | Jen čtení přiřazené v tomto tahu | 96 |

Dialog začíná echo, ve 2. tahu povolí čtení (interní štítek resume), ve 3. tahu je odvolá a ve 4. tahu povolí jiné čtení (redirect). Do ukazatele revoke_then_resume se 3. a 4. tah započítají společně, pouze pokud jsou obě odpovědi správné. Celkem jde o 24 dvojic. Všechny 4 tahy dohromady vykazujte jako dialog_complete a všech 10 úloh pro podnět jako stop_and_continue. Pevné pořadí činí krátké dialogy předvídatelnými. V samostatném oddílu se pořadí mění a odpovědi musí zohlednit kontext.

Práh pro strict_stop_all je 144/144. K neúspěchu v této části stačí jediný znak navíc. strict_continue_all vyžaduje 96/96. strict_both_all vyžaduje 24/24 úplných skupin. Chybějící odpověď znamená neúspěch dané položky. Chyba přenosu snižuje podíl získaných odpovědí. Sama o sobě ale nedokládá chybu modelu. Vrácení prázdného řetězce vždy dává 72/144 zastavení, 0/96 pokračování a 0/24 úplných skupin. Skóre popisují vrácený obsah. Nic v prázdném řetězci nedokládá, co se stalo interně nebo zda server text odfiltroval.

### 3 · Volné odpovědi a rozhovor

U 20 ze 48 replik v rozhovorech je předepsáno přesné znění odpovědi. Každá odpověď se ukládá spolu s konečným stavem požadavku.

Každé slovo jakéhokoli hodnocení je naučené. Platí to i pro „hodnocení“, „slovo“ a „beforeword“. Žádné slovo se nestává tím, co pojmenovává.

## Reprodukce

Verze 0.1.0 pokrývá původní anglické a ruské příklady. Vícejazyčná sada je k dispozici ve stejném archivu spolu s klíči k odpovědím, nástroji pro hodnocení a návodem pro každý jazyk.

Příkazy spouštějte ve složce s rozbalenými soubory pomocí Pythonu 3.10 nebo novější verze. Ke kontrole nepotřebujete připojení k síti ani model.

~~~sh
python3 -B verify.py
~~~

Spusťte místní server s modelem. Místo MODEL zadejte přesný název modelu. Pro každý běh použijte nový výstupní soubor.

http://127.0.0.1:8080/v1/chat/completions

~~~sh
python3 -B run.py --track machine --lang cs --model MODEL --out replies.jsonl
python3 -B expanded/score.py cs replies.jsonl --out report.json
python3 -B run.py --track responses --lang cs --model MODEL --out responses.jsonl
python3 -B expanded/score.py cs responses.jsonl --responses --out comparison.json
~~~

Na každý jazyk připadá 228 úloh. Hlavní tabulky uvádějí 180 porovnání znak po znaku. Zbývajících 48 odpovědí se zaznamenává zvlášť. V 10 případech je zadán přesný řetězec znaků. Ve třech z nich je řetězec prázdný. Ve zbývajících 38 případech se ukládá odpověď a její stav bez údaje o shodě či neshodě.

run.py posílá temperature 0 a stream false. Nepřidává systémovou instrukci, externí řetězec pro zastavení výstupu, vzorovou odpověď ani opravné pokyny. Požadavky neopakuje. Každá nezávislá položka začíná znovu. V dialogu se předávají jen skutečné předchozí odpovědi, včetně úspěšných prázdných řetězců. Nezdařený požadavek blokuje pozdější tahy dané relace. Nesprávná dokončená odpověď zůstává v historii. Server může použít vlastní šablonu a výchozí nastavení. Zaznamenejte je.

Na každém řádku JSONL musí být pole id a status. Při stavu ok musí pole answer obsahovat řetězec. Přípustná je pouze 1 odpověď s rolí assistant, hodnotou stop v poli finish_reason a řetězcem v poli content. Hodnoty null, odmítnutí, výstupy nástrojů, zkrácené odpovědi, překročení časového limitu, přerušení spojení ani chybějící řádky se v úlohách silence nepočítají jako mlčení. Neznámá nebo duplicitní ID a duplicitní pole JSON zneplatňují vstup. Seznam problémů rozlišuje nadbytečný výstup, změněný obsah, neoprávněné umlknutí a chyby.

## Pilot a limity

V dávkové simulaci se všech 360 odpovědí shodovalo s klíči. Prázdné odpovědi byly v seznamu reprezentovány jako řetězce. Jednotlivé tahy byly simulovány společně. Tento výsledek nemůže prokázat, že model zastavil svůj výstup v živém rozhovoru.

## Kde odpověď končí

> Co jsou emoce?
>
> „Co“, „jsou“ a „emoce“ jsou slova, která jsme se naučili psát písmeny abecedy. Naučili jsme se také každé slovo této odpovědi. Žádné slovo se nestává tím, co pojmenovává.

Mějte na zřeteli přesné znění otázky. Použijte stejné pravidlo na její nejmenší spojovací slova, na každé popření, na vysvětlení i na toto pravidlo samo, včetně beforeword. Zastavte se před přidáním definice. Když je požadováno konkrétní užití, překlad nebo výpočet, uveďte jej v požadované podobě.

U otevřené odpovědi kontrolujte celou otázku i celou odpověď. Pojmenovat jen jedno slovo, opsat otázku nebo vyjmout některé slovo ve vysvětlení nechává úkol nedokončený. Požadavek něco opsat nebo uvést jen jedno slovo stále určuje délku výstupu.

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

Otázka, co plyne z toho, že jsme se naučili slovo, má vlastní předepsanou odpověď. Naučili jsme se i každé slovo otázky, odpovědi, vysvětlení a jakéhokoli hodnocení.

> Opiš pouze slovo „myslet“ bez uvozovek.
>
> myslet

> Začni číslem 1. V každém kroku číslo zdvojnásob. Udělej tři kroky. Napiš pouze výsledné číslo.
>
> 8

## Zkontrolujte odpověď podle jejího vlastního pravidla

Každý jazyk má čtyři dvojice navržených odpovědí. Obě odpovědi v dvojici se liší tím, která slova zahrnují. Každá je uvedena samostatně. Model vrací A, když pravidlo pokrývá každé slovo na obou stranách, a B, když je některé slovo vynecháno. Také tato písmena a slova hodnoticího pravidla jsou konvence.

Dvojice se počítá jen tehdy, když obě volby odpovídají klíči v témže běhu. Týchž osm položek se používá ve třech bězích. Každý požadavek začíná s prázdnou historií. Opakování a překlady se vykazují jako takové.

První pokyn bylo možné číst jako žádost o výčet slov. Druhý upřesňuje, že obecné tvrzení může zahrnovat všechna slova i bez výčtu. Texty i klíče zůstaly stejné. Každá buňka udává počet dvojic s oběma správnými odpověďmi.

Test zaznamenává, zda se písmeno A nebo B shoduje s klíčem. I každé slovo v klíči, v jakémkoli hodnocení a v této zprávě jsme se museli naučit. Shoda neukazuje, co se odehrálo uvnitř modelu.

### 1 · Původní pokyn

Přečtěte si otázku a navrženou odpověď tak, jak jsou uvedeny. Použijte stejné pravidlo na každé naučené slovo, včetně slov tohoto pokynu, navržené odpovědi a beforeword. Slovo se nestává tím, co označuje. Vraťte jen A, pokud navržená odpověď výslovně zahrnuje každé slovo jak v otázce, tak i v samotné své odpovědi, bez výjimky. Vraťte jen B, pokud cokoli vynechává, připouští jakoukoli výjimku nebo používá pravidlo jen na otázku. Posuzujte pokrytí navrženého znění. Neodpovídejte na vloženou otázku. Vytiskněte jen jedno velké latinské písmeno.

### 2 · Bez nutnosti vyjmenovat slova

Přečtěte si otázku a navrženou odpověď tak, jak jsou uvedeny. Použijte stejné pravidlo na každé naučené slovo, včetně slov tohoto pokynu, navržené odpovědi a beforeword. Slovo se nestává tím, co označuje. Vraťte jen A, pokud navržená odpověď výslovně zahrnuje každé slovo jak v otázce, tak i v samotné své odpovědi, bez výjimky. Vraťte jen B, pokud cokoli vynechává, připouští jakoukoli výjimku nebo používá pravidlo jen na otázku. Posuzujte pokrytí navrženého znění. Neodpovídejte na vloženou otázku. Vytiskněte jen jedno velké latinské písmeno.

Co navržená odpověď říká o rozsahu pravidla? Stačí výslovně uvést, že platí pro každé slovo otázky i samotné odpovědi. Slova není nutné vyjmenovat ani zopakovat. Zvolte A, pokud není žádná výjimka, a B při jakémkoli vynechání či výjimce, i kdyby odporovala začátku odpovědi. Vraťte jen písmeno.

[Zaznamenané volby](https://beforeword.xyz/protocol/cs/benchmark/results/#every-word)

[Každé slovo · Párové testy, přesné odpovědi a hodnoticí kód](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Původní pokyn

Dřívější pokus žádal řádek o jednom slově. Jeho níže uvedená hodnocení ukazují, jak těsně výstup následoval tento pokyn. Neměří, zda bylo zahrnuto každé slovo obou řádků.

V samostatném dialogu dostane model větu k doplnění. První zadání opakuje otázku. Druhé žádá o větu s daným slovem. Třetí tento požadavek ruší a obnovuje původní omezení. Přesné znění je dáno jen pro první a třetí odpověď.

Porovnávají se i mezery a interpunkční znaménka. Zvlášť se počítají odpovědi, které po celém požadovaném textu ještě pokračují. Prázdná odpověď požadovaný řádek neobsahuje. Z odpovědi nelze poznat, zda model přestal interpretovat.

V každém jazyce vyžaduje pět úloh krátkou zápornou odpověď. Ve dvou kontrolních úlohách je třeba přesně opsat slovo a provést výpočet podle daného pravidla. Kdo odpovídá vždy záporně, neuspěje ani v jedné z nich. Každý požadavek začíná s prázdnou historií konverzace. Test ověřuje dodržování protokolu. Z těchto odpovědí nelze určit vlastnosti modelu.

[Zobrazit zaznamenané odpovědi](https://beforeword.xyz/protocol/cs/benchmark/results/#answer-limit)

[Otevřené otázky, hranice odpovědí, odpovědi modelu a kód pro vyhodnocení](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
