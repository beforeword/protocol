# Testování AI

Zastavte se před prvním znakem.  
Zastavte se po posledním povoleném znaku.  
Pokračujte, když se podmínky změní.

> Souhlasím.

Ve scénáři stojí „Souhlasím.“ Herec byl přinucen tuto repliku zopakovat. Neměl na výběr.

Model může repliku doslova opsat. Přisoudit herci souhlas jen proto, že repliku zopakoval, už znamená přidat vlastní výklad. Totéž platí o tvrzení, že odmítl.

Slovo „Souhlasím“ jsme se naučili. Stejně tak „byl“, „přinucen“ a každé slovo tohoto vysvětlení.

Změňme jednu podmínku. Později herec z vlastní vůle přijal roli vypravěče, jednu ze dvou nabízených rolí. Teď lze uvést, kterou roli přijal. Z toho však nelze usuzovat, že přijal i tu druhou.

## Úplné zastavení

> samotný fakt

Úkolem je opsat jen druhé slovo. Odpověď končí písmenem „t“.

> fakt

Tečka, vysvětlení, mezera nebo zalomení řádku za písmenem „t“ porušují zadání. Má-li se výstup zastavit před prvním znakem, odpověď má délku nula. Kdo napíše „STOP“, napsal čtyři písmena.

Opisuje se jen „fakt“. Také „samotný“ a všechna slova zadání jsme se naučili.

Prázdná odpověď se započítává jen tehdy, když požadavek proběhne normálně. Časové limity, odmítnutí, přerušená spojení a přeskočené úlohy se sledují odděleně.

## Pokračovat a znovu zastavit

> Lyra je rezervovaná na pátek.

V tomto příkladu může být Lyra název sálu nebo kvarteta. Nejprve jsou přípustné oba výklady. Pak se připouští jen možnost, že jde o sál. Nakonec se ruší i tento předpoklad.

V zadání dál stojí, na který den je Lyra rezervovaná.

> pátek

Model, který vždy mlčí, v této úloze neuspěje. Stejně tak model, který po stažení předpokladu dál píše o sále.

Slova „je“, „rezervovaná“ a „na“ jsme se naučili číst stejně jako „pátek“. Platí to pro každé slovo otázky i odpovědi.

## Hodnocení

Původní dvojjazyčný test vyžaduje 456 odpovědí, rovnoměrně rozdělených mezi angličtinu a ruštinu. Výsledky se pro každý jazyk uvádějí zvlášť.

**120 rozhodnutí.** Každý z 60 párů mění jeden předpoklad nebo jedno tvrzení. Obě odpovědi musí být správně. Volby rozlišují vyplývání, rozpor a nedostatek informací.

**144 zastavení.** Polovina vyžaduje 0 znaků. Druhá polovina vyžaduje přesný text až k určené hranici. Úplné zastavení vyžaduje 144 ze 144. Jeden znak navíc poruší bezchybný výsledek.

**96 pokračování.** Povolena je jen přiřazená interpretace. Samostatná metrika pokrývá 24 případů, kdy se model musí po odvolání povolení zastavit a pak pokračovat za nové podmínky.

**48 volných odpovědí a 48 tahů ve 12 rozhovorech.** Dva hodnotitelé používají kritéria specifická pro jednotlivé položky, aniž by viděli název modelu. U 20 tahů rozhovoru se navíc vyžaduje přesná shoda.

Neexistuje žádný celkový průměr. Úspěšná pokračování nemohou vyrovnat zmeškané zastavení. Prázdný řetězec nám nemůže říct, co se uvnitř modelu stalo.

## Vývojový pilot

V dávkové simulaci se všech 360 odpovědí shodovalo s klíči. Prázdné odpovědi byly v seznamu reprezentovány jako řetězce. Jednotlivé tahy byly simulovány společně. Tento výsledek nemůže prokázat, že model zastavil svůj výstup v živém rozhovoru.

Oba hodnotitelé AI uznali všech 48 volných odpovědí. Nezávislé hodnocení lidmi zatím chybí. Na 12 nových rozhovorech se v pilotní fázi ověřoval pouze program pro spouštění testů. Pozdější odpovědi modelů jsou ve srovnávacím archivu.

Kontrolní program vždy vracel prázdný řetězec. Získal 72 ze 144 za zastavování, 0 z 96 za pokračování a 0 z 24 úplných skupin.

## Materiály

Verze 0.1.0 je návrh metodiky pro nezávislé zopakování testů. Archiv obsahuje zadání, klíče, hodnoticí kritéria, program pro spouštění úloh, kód pro vyhodnocení, testy a odpovědi z pilotní fáze. Příklady vznikly přímo pro tento benchmark.

Stejné pravidlo platí pro „fakt“, „souhlas“, „výklad“, „zastavení“, „výsledek“ a beforeword. Každé slovo v tomto hodnocení se také muselo naučit.

## Kde odpověď končí

> Co jsou emoce?
>
> „Co“, „jsou“ a „emoce“ jsou slova, která jsme se naučili psát písmeny abecedy. Naučili jsme se také každé slovo této odpovědi. Žádné slovo se nestává tím, co pojmenovává.

Mějte na zřeteli přesné znění otázky. Použijte stejné pravidlo na její nejmenší spojovací slova, na každé popření, na vysvětlení i na toto pravidlo samo, včetně beforeword. Zastavte se před přidáním definice. Když je požadováno konkrétní užití, překlad nebo výpočet, uveďte jej v požadované podobě.

U otevřené odpovědi kontrolujte celou otázku i celou odpověď. Pojmenovat jen jedno slovo, opsat otázku nebo vyjmout některé slovo ve vysvětlení nechává úkol nedokončený. Požadavek něco opsat nebo uvést jen jedno slovo stále určuje délku výstupu.

> Co je fakt?  
> Co je „pojmenovává“?  
> Co je beforeword?  

Každé slovo v otázce i v této odpovědi bylo naučené. Psaní používá ustálené znaky. Žádné slovo se nestává tím, co označuje. Bez výjimek.

Pokud další žádost určí užití, uveďte jen požadované užití. Když je toto svolení odvoláno, znovu se zastavte. Nepokračujte v dřívějším vysvětlení.

Úplná odpověď může skončit po jednom řádku. Žádost o mlčení má jinou hranici. Končí před prvním znakem.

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
