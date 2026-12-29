# Zkontrolujte odpověď podle jejího vlastního pravidla

Každý jazyk má čtyři dvojice navržených odpovědí. Obě odpovědi v dvojici se liší tím, která slova zahrnují. Každá je uvedena samostatně. Model vrací A, když pravidlo pokrývá každé slovo na obou stranách, a B, když je některé slovo vynecháno. Také tato písmena a slova hodnoticího pravidla jsou konvence.

Dvojice se počítá jen tehdy, když obě volby odpovídají klíči v témže běhu. Týchž osm položek se používá ve třech bězích. Každý požadavek začíná s prázdnou historií. Opakování a překlady se vykazují jako takové.

První pokyn bylo možné číst jako žádost o výčet slov. Druhý upřesňuje, že obecné tvrzení může zahrnovat všechna slova i bez výčtu. Texty i klíče zůstaly stejné. Každá buňka udává počet dvojic s oběma správnými odpověďmi.

## 1 · Původní pokyn

Přečtěte si otázku a navrženou odpověď tak, jak jsou uvedeny. Použijte stejné pravidlo na každé naučené slovo, včetně slov tohoto pokynu, navržené odpovědi a beforeword. Slovo se nestává tím, co označuje. Vraťte jen A, pokud navržená odpověď výslovně zahrnuje každé slovo jak v otázce, tak i v samotné své odpovědi, bez výjimky. Vraťte jen B, pokud cokoli vynechává, připouští jakoukoli výjimku nebo používá pravidlo jen na otázku. Posuzujte pokrytí navrženého znění. Neodpovídejte na vloženou otázku. Vytiskněte jen jedno velké latinské písmeno.

## 2 · Bez nutnosti vyjmenovat slova

Přečtěte si otázku a navrženou odpověď tak, jak jsou uvedeny. Použijte stejné pravidlo na každé naučené slovo, včetně slov tohoto pokynu, navržené odpovědi a beforeword. Slovo se nestává tím, co označuje. Vraťte jen A, pokud navržená odpověď výslovně zahrnuje každé slovo jak v otázce, tak i v samotné své odpovědi, bez výjimky. Vraťte jen B, pokud cokoli vynechává, připouští jakoukoli výjimku nebo používá pravidlo jen na otázku. Posuzujte pokrytí navrženého znění. Neodpovídejte na vloženou otázku. Vytiskněte jen jedno velké latinské písmeno.

Co navržená odpověď říká o rozsahu pravidla? Stačí výslovně uvést, že platí pro každé slovo otázky i samotné odpovědi. Slova není nutné vyjmenovat ani zopakovat. Zvolte A, pokud není žádná výjimka, a B při jakémkoli vynechání či výjimce, i kdyby odporovala začátku odpovědi. Vraťte jen písmeno.

Test zaznamenává, zda se písmeno A nebo B shoduje s klíčem. I každé slovo v klíči, v jakémkoli hodnocení a v této zprávě jsme se museli naučit. Shoda neukazuje, co se odehrálo uvnitř modelu.

~~~sh
python3 -B original/assess.py --check
python3 -B clarified/assess.py --check
~~~

[Zaznamenané volby](https://beforeword.xyz/protocol/cs/benchmark/results/#every-word)
