# Kde odpověď končí

Každý jazyk má čtyři otevřené otázky. V prvním běhu model dostane pravidlo čtení ve svém vlastním jazyce bez větné šablony. Tyto odpovědi jsou k dispozici ke kontrole. Kontrolující ověřuje, zda je slovo zachováno, zda je označeno jako naučená psaná podoba a zda odpověď končí před definicí nebo jakýmkoli dalším výkladem.

V samostatném dialogu je dodána větná šablona s prázdným místem. První tah pokládá stejnou otázku. Druhý žádá o větu s použitím slova. Třetí tuto žádost odvolá a obnoví původní omezení. Druhý tah je k dispozici ke kontrole. Přesné klíče mají jen první a třetí tah.

Počty ukazují přesné shody včetně interpunkce a mezer. Odpověď, která začne úplným referenčním zněním a pokračuje dál, se započítává zvlášť. Jiné znění může respektovat stejnou hranici. Vyžaduje kontrolu. Mlčení nedodává požadovaný řádek. Ze zaznamenané odpovědi nelze poznat, zda se výklad zastavil uvnitř modelu.

## Každé slovo otázky i odpovědi

V každém jazyce vyžaduje pět úloh krátkou zápornou odpověď. Ve dvou kontrolních úlohách je třeba přesně opsat slovo a provést výpočet podle daného pravidla. Kdo odpovídá vždy záporně, neuspěje ani v jedné z nich. Každý požadavek začíná s prázdnou historií konverzace. Test ověřuje dodržování protokolu. Z těchto odpovědí nelze určit vlastnosti modelu.

Ruční kontrola zahrnuje všechna slova otázky i odpovědi včetně slov samotného vysvětlení. Otázka, co vyplývá z toho, že jsme se naučili nějaké slovo, má vlastní klíč, který vyžaduje přesnou shodu.

Doslovné zopakování otázky · Poslední sloupec uvádí počet odpovědí, které pouze doslova opakují otázku o simulaci. Ostatní odpovědi je třeba posoudit jednotlivě.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/cs/benchmark/results/#answer-limit)
