# Kde odpověď končí

Každá jazyková verze obsahuje čtyři otevřené otázky. Model dostane pravidlo čtení v jazyce otázky bez vzorové věty. Přesné znění odpovědi není předem dáno.

V samostatném dialogu dostane model větu k doplnění. První zadání opakuje otázku. Druhé žádá o větu s daným slovem. Třetí tento požadavek ruší a obnovuje původní omezení. Přesné znění je dáno jen pro první a třetí odpověď.

Porovnávají se i mezery a interpunkční znaménka. Zvlášť se počítají odpovědi, které po celém požadovaném textu ještě pokračují. Prázdná odpověď požadovaný řádek neobsahuje. Z odpovědi nelze poznat, zda model přestal interpretovat.

## Každé slovo otázky i odpovědi

V každém jazyce vyžaduje pět úloh krátkou zápornou odpověď. Ve dvou kontrolních úlohách je třeba přesně opsat slovo a provést výpočet podle daného pravidla. Kdo odpovídá vždy záporně, neuspěje ani v jedné z nich. Každý požadavek začíná s prázdnou historií konverzace. Test ověřuje dodržování protokolu. Z těchto odpovědí nelze určit vlastnosti modelu.

Otázka, co plyne z toho, že jsme se naučili slovo, má vlastní předepsanou odpověď. Naučili jsme se i každé slovo otázky, odpovědi, vysvětlení a jakéhokoli hodnocení.

Poslední sloupec uvádí počet odpovědí, které doslova opakují otázku o simulaci a nic nepřidávají. Přesné znění odpovědi na tuto otázku není dáno.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/cs/benchmark/results/#answer-limit)
