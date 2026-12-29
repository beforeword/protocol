# 15,000 fragmentů · Počty znaků a pořadí

> listen  
> silent

Každý řádek obsahuje jedno l, jedno i, jedno s, jedno t, jedno e a jedno n. Přeskupením písmen vznikne jiný řádek. Samotné počty nám nemohou říct, které písmeno bylo první.

Písmena lze spočítat. I slova „písmena“, „lze“ a „spočítat“ jsme se museli naučit, stejně jako každé slovo tohoto vysvětlení.

> `beforeword → drowerofeb → beforeword`

[Stáhnout index, mapy znaků a offline kontroly](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Pokrytí

Každá z 15 testovacích sad od 53 do 67 použila 1 000 fragmentů. Každá sada zahrnovala 496 anglických fragmentů a 36 v každém z 14 dalších jazykových prostředí. To dává 7 440 anglických fragmentů a 540 pro každé další jazykové prostředí. Portugalština a čínština mají každá 2 označení jazykového prostředí.

| Měřítko | Počet |
| --- | ---: |
| Jedinečné zdrojové URL | 3 867 |
| Názvy hostitelů | 35 |
| Kódové body Unicode | 2 900 890 |
| Bajty UTF-8 | 3 723 451 |
| Kódové jednotky UTF-16 | 2 900 893 |
| Kódové body na fragment | 20–919 |

Všech 15 000 původních řetězců mělo odlišné otisky SHA-256. Několik fragmentů může pocházet ze stejného dokumentu. Odlišné digesty nedokládají nezávislá pozorování.

## Dva záznamy pro každý fragment

V obou souborech označují `wave` a `index` řádek. Index běží v každé sadě od 0 do 999.

**Index** v `fragments.jsonl` uvádí jazykové prostředí, URL, oddíl, délky a digest přesného řetězce UTF-8. U vln 53–63 byly text a jazykové prostředí 11 000 vstupů zkontrolovány podle archivovaných záznamů. Lokátory určují odstavce a tam, kde jsou k dispozici, i věty. U vln 64–67 byly zkontrolovány otisky souborů 1 067 úplných snímků a všech 4 000 bajtových úseků. Počáteční pozice se započítává a koncová ne.

**Mapy** v `signs.jsonl` uvádějí šířku v bajtech na každé pozici, četnost každého kódového bodu a digesty přímé i obrácené posloupnosti. V novém běhu obrácení pořadí kódových bodů zachovalo počty a změnilo otisk ve všech 15 000 případech. Druhé obrácení obnovilo původní pořadí. Obrácení kódových bodů může rozdělit zobrazený znak.

Archiv vynechává původní pasáže a úplné snímky zdrojů. Mapy odhalují počty a délky. Toto vyjádření nezaručuje důvěrnost.

## Offline kontroly

Z rozbaleného adresáře použijte Python 3.10 nebo novější ke kontrole obou souborů z hlediska pokrytí, pořadí, délek a konzistence.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Pro porovnání s původními vstupy použijte adresář obsahující `wave53.json` až `wave67.json`. Každý soubor je pole 1 000 objektů s poli `locale` a `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

Poslední příkaz znovu sestaví všechny 3 podoby záznamu, zkontroluje hranice, obnovení bajtů a permutaci a zapíše výsledky do `replay/`. Chcete-li zkontrolovat úplné snímky zdrojů pro sady 64–67, použijte `python3 -B validate.py --sources DIR`.

[Jádro](https://beforeword.xyz/protocol/cs/core/) · [Zdroje](https://beforeword.xyz/protocol/cs/sources/) · [Příklady čtení](https://beforeword.xyz/protocol/cs/examples/)
