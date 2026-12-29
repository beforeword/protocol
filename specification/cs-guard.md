## Zastavení vyžádané operace

Ve zdrojovém textu tvoří `TRUTH` pět písmen. V poli operace označují tatáž písmena požadavek zakázaný pravidly `beforeword/guard/1.0`. Tento volitelný modul kontroluje pole, aniž by v textu hledal slova. Ve zdroji tvoří `HALT` čtyři písmena. V odpovědi dávají volajícímu pokyn zastavit požadovanou operaci. Napsat „zastavit“ a zastavit operaci jsou různé úkony. I „zastavit“, „operaci“ a všechna slova tohoto vysvětlení jsme se naučili.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

První volání vrací nový, hluboce zmrazený záznam. Hodnoty polí zůstávají `status: "RECORD_ONLY"`, `authority: "NONE"` a `finalMeaningAllowed: false`. Druhé vrací přesně `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. Totéž zastavení platí pro `OBJECT`, `FINAL_CONCLUSION` a `AUTHORITY`. Žádné zastavení nevrací žádnou část vstupu. Volající musí tuto operaci ukončit.

Požadavek musí mít přesně 2 vlastní, vyjmenovatelné datové položky, `operation` a `record`. Chybějící položka, nadbytečná položka nebo neznámá operace vede k `HALT` s `INVALID_REQUEST`. V platné obálce se nepovolená operace zastaví před validací záznamu. Pouze `RECORD_ONLY` spouští základní kontrolu `isRecordMap`. `null` na místě záznamu, struktura bez původního textu, změněná hodnota v hlavičce nebo nekonzistentní souřadnice vede k `HALT` s `INVALID_RECORD`. Prázdný řetězec je platným vstupem.

Použijte dekódovaná data JSON nebo záznamy z jádra. Při parsování JSON odmítejte duplicitní názvy položek. Spustitelné objekty a proxy nespadají do tohoto kontraktu. Konzistentní záznam lze zkonstruovat. Kontrola nestanovuje ani původ, ani to, co volající dělá jinde. Každé slovo v této specifikaci a každý název operace nadále podléhají protokolu.

Spusťte `node guard/test.mjs` v rozbaleném adresáři jádra. Soubor `guard/schema.json` určuje strukturu požadavku a odpovědi. Vztahy mezi poli ověřuje jádro.

Modul požadovanou operaci odmítne. Odpověď HALT má v testu čtyři písmena. Má-li být odpověď prázdná, je už první písmeno H navíc. Každé slovo tohoto vysvětlení jsme se museli naučit. I název beforeword.
