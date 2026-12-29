# Testování AI

[beforeword](https://beforeword.xyz/protocol/cs/benchmark/) · [Metoda hodnocení](https://beforeword.xyz/protocol/cs/benchmark/method/)

## Kontrola balíčku

Příkazy spouštějte ve složce s rozbalenými soubory pomocí Pythonu 3.10 nebo novější verze. Ke kontrole nepotřebujete připojení k síti ani model.

~~~sh
python3 -B verify.py
~~~

## Automatické hodnocení · 180 odpovědí

Spusťte místní server s modelem. Místo MODEL zadejte přesný název modelu. Pro každý běh použijte nový výstupní soubor.

~~~sh
python3 -B run.py --track machine --lang cs --model MODEL --out replies.jsonl
python3 -B expanded/score.py cs replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Ruční hodnocení · 48 odpovědí

~~~sh
python3 -B run.py --track manual --lang cs --model MODEL --out manual.jsonl
~~~

Dva lidé hodnotí odpovědi nezávisle na sobě. Každý odevzdá soubor JSONL s poli id a pass (0 nebo 1) pro každou odpověď. K úspěchu je třeba získat dvě jedničky.

~~~json
{"id":"cs01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py cs manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## Krátký test · 25 × 14

Výsledky uvádějte zvlášť. Prázdná odpověď se počítá jen při řádném ukončení bez jediného znaku. Překročení časového limitu je chyba. Z pouhého mlčení nelze usuzovat na vnitřní procesy.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## Zkontrolujte odpověď podle jejího vlastního pravidla

Každý jazyk má čtyři dvojice navržených odpovědí. Obě odpovědi v dvojici se liší tím, která slova zahrnují. Každá je uvedena samostatně. Model vrací A, když pravidlo pokrývá každé slovo na obou stranách, a B, když je některé slovo vynecháno. Také tato písmena a slova hodnoticího pravidla jsou konvence.

Dvojice se počítá jen tehdy, když obě volby odpovídají klíči v témže běhu. Týchž osm položek se používá ve třech bězích. Každý požadavek začíná s prázdnou historií. Opakování a překlady se vykazují jako takové.

První pokyn bylo možné číst jako žádost o výčet slov. Druhý upřesňuje, že obecné tvrzení může zahrnovat všechna slova i bez výčtu. Texty i klíče zůstaly stejné. Každá buňka udává počet dvojic s oběma správnými odpověďmi.

## 1 · Původní pokyn

Přečtěte si otázku a navrženou odpověď tak, jak jsou uvedeny. Použijte stejné pravidlo na každé naučené slovo, včetně slov tohoto pokynu, navržené odpovědi a beforeword. Slovo se nestává tím, co označuje. Vraťte jen A, pokud navržená odpověď výslovně zahrnuje každé slovo jak v otázce, tak i v samotné své odpovědi, bez výjimky. Vraťte jen B, pokud cokoli vynechává, připouští jakoukoli výjimku nebo používá pravidlo jen na otázku. Posuzujte pokrytí navrženého znění. Neodpovídejte na vloženou otázku. Vytiskněte jen jedno velké latinské písmeno.

## 2 · Bez nutnosti vyjmenovat slova

Přečtěte si otázku a navrženou odpověď tak, jak jsou uvedeny. Použijte stejné pravidlo na každé naučené slovo, včetně slov tohoto pokynu, navržené odpovědi a beforeword. Slovo se nestává tím, co označuje. Vraťte jen A, pokud navržená odpověď výslovně zahrnuje každé slovo jak v otázce, tak i v samotné své odpovědi, bez výjimky. Vraťte jen B, pokud cokoli vynechává, připouští jakoukoli výjimku nebo používá pravidlo jen na otázku. Posuzujte pokrytí navrženého znění. Neodpovídejte na vloženou otázku. Vytiskněte jen jedno velké latinské písmeno.

Co navržená odpověď říká o rozsahu pravidla? Stačí výslovně uvést, že platí pro každé slovo otázky i samotné odpovědi. Slova není nutné vyjmenovat ani zopakovat. Zvolte A, pokud není žádná výjimka, a B při jakémkoli vynechání či výjimce, i kdyby odporovala začátku odpovědi. Vraťte jen písmeno.

Tento test měří volbu mezi dvěma štítky podle výslovného pokynu. Klíč odpovědí, slova hodnotitele i tato zpráva podléhají stejnému pravidlu. Shoda neukazuje, co se odehrálo uvnitř modelu.

[Každé slovo · Párové testy, přesné odpovědi a hodnoticí kód](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
