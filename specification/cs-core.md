# Jádro záznamu

Jeden záznam, jedna buňka pro každou skalární hodnotu Unicode. Jádro zachovává zápis, vyznačuje jeho hranice a na každé pozici ponechává slot. Žádnému znaku nepřiřazuje žádné čtení.

> Я

Toto cyrilské písmeno zabírá dva bajty v UTF-8 a odpovídá jedné skalární hodnotě Unicode a jedné kódové jednotce UTF-16. Ve větě „Jádro zachovává zápis“ jsme se naučili každé slovo, i „zachovává“. Napsat „zachovává“ a zachovat zápis jsou různé úkony. Totéž platí pro každé slovo tohoto vysvětlení včetně „naučili“ a „beforeword“.

Zkopírujte TRUTH jako součást řádku a těch pět písmen zůstane v kopii. Předejte TRUTH jako požadovanou operaci a stráž vrátí HALT. Pravopis zůstává stejný. Mění se vstupní pole.

## Spuštění lokálně

[Stáhnout jádro a testy](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Technická specifikace](https://beforeword.xyz/protocol/cs/core/specification/)

Rozbalte sadu. Z jejího kořene spusťte ukázku a sadu testů shody pomocí Node.js 18 nebo novějšího. Ani jeden příkaz nevyžaduje instalaci balíčků ani síťové připojení.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

K spuštění původních sad testů použijte také Node.js 24.

~~~sh
node check.mjs --full
~~~

## Jeden znak, 3 mapy

Uložte tento příklad jako run.mjs vedle složky dist a spusťte node run.mjs.

~~~js
import { beforeword, structureOnly, compactStructure, restore }
  from './dist/record.js'

const input = new TextEncoder().encode('Я')
const record = beforeword(input)
console.log(record.cells[0])
console.log(structureOnly(input).cells[0])
console.log(compactStructure(input).widths)
console.log(restore(record))
~~~

První buňka má tuto podobu.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

Mapa souřadnic vynechává písmeno a kódový bod znaku. Kompaktní mapa vrací řetězec „2“. Obnovené bajty jsou 208 a 175. Šířka vám nemůže říct, které písmeno bylo zapsáno. Zobrazené písmeno může používat několik buněk.

## Reverzibilní operace

Samostatný modul může skrýt vybraný rozsah, ponechat slot, vrátit úpravu zpět nebo obnovit vstup po uložení relace. Použije zadanou operaci. Jádro nikdy nevolí slovo za čtenáře. Uložená relace zachovává původní podobu včetně jakéhokoli skrytého textu.

## Rozsah

Jádro nepoužívá slovníky a pro žádné slovo nedělá výjimku. Zachovává velikost písmen, neprovádí normalizaci Unicode ani síťová volání. Úplný záznam obsahuje původní text. Při opětovném zadání výstupu jako textu zpracuje jádro písmena v RECORD_ONLY, NONE a finalMeaningAllowed stejně jako písmena ve slově „pravidlo“.

[Schéma JSON](https://beforeword.xyz/protocol/files/schema.json) · [100 testovacích případů](https://beforeword.xyz/protocol/files/vectors.json) · [Testy](https://beforeword.xyz/protocol/cs/tests/)
