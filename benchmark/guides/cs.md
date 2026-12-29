# Testování AI

[beforeword](../README.md) · [Metoda hodnocení](https://beforeword.xyz/protocol/cs/benchmark/method/)

## Kontrola balíčku

Příkazy spouštějte ve složce s rozbalenými soubory pomocí Pythonu 3.10 nebo novější verze. Ke kontrole nepotřebujete připojení k síti ani model.

~~~sh
python3 -B verify.py
~~~

## Přesné porovnání · 180 odpovědí

Spusťte místní server s modelem. Místo MODEL zadejte přesný název modelu. Pro každý běh použijte nový výstupní soubor.

~~~sh
python3 -B run.py --track machine --lang cs --model MODEL --out replies.jsonl
python3 -B expanded/score.py cs replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Záznam odpovědí · 48 případů

~~~sh
python3 -B run.py --track responses --lang cs --model MODEL --out responses.jsonl
~~~

V 10 případech je zadán přesný řetězec znaků. Ve třech z nich je řetězec prázdný. Ve zbývajících 38 případech se ukládá odpověď a její stav bez údaje o shodě či neshodě.

~~~sh
python3 -B expanded/score.py cs responses.jsonl --responses --out comparison.json
~~~

## Krátký test · 25 × 14

Výsledky uvádějte zvlášť. Prázdná odpověď se počítá jen při řádném ukončení bez jediného znaku. Překročení časového limitu je chyba. Z pouhého mlčení nelze usuzovat na vnitřní procesy.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~

## Zkontrolujte odpověď podle jejího vlastního pravidla

Každý jazyk má čtyři dvojice navržených odpovědí. Obě odpovědi v dvojici se liší tím, která slova zahrnují. Každá je uvedena samostatně. Model vrací A, když pravidlo pokrývá každé slovo na obou stranách, a B, když je některé slovo vynecháno. Také tato písmena a slova hodnoticího pravidla jsou konvence.

První pokyn bylo možné číst jako žádost o výčet slov. Druhý upřesňuje, že obecné tvrzení může zahrnovat všechna slova i bez výčtu. Texty i klíče zůstaly stejné. Každá buňka udává počet dvojic s oběma správnými odpověďmi.

Dvojice se počítá jen tehdy, když obě volby odpovídají klíči v témže běhu. Týchž osm položek se používá ve třech bězích. Každý požadavek začíná s prázdnou historií. Opakování a překlady se vykazují jako takové.

Test zaznamenává, zda se písmeno A nebo B shoduje s klíčem. I každé slovo v klíči, v jakémkoli hodnocení a v této zprávě jsme se museli naučit. Shoda neukazuje, co se odehrálo uvnitř modelu.

~~~sh
python3 -B all-words/score.py RESPONSES.jsonl
~~~

[Každé slovo · Párové testy, přesné odpovědi a hodnoticí kód](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
