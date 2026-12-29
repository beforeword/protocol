# beforeword · Mapy záznamů a reverzibilní úpravy

Implementační specifikace · 29. prosince 2026 · Kandidát na vydání `1.0.0-rc.1`

V [Protokolu čtení](https://beforeword.xyz/protocol/cs/) se řádky „Kirill.“ a „Kirill!“ liší v jedné pozici. Každé závěrečné interpunkční znaménko zabírá 1 bajt. Samotná mapa délek dává pro oba řádky stejný výsledek. Úplný záznam tento rozdíl zachovává. Vrstva úprav může ponechat první řádek a zobrazit druhý, pokud volající tuto změnu dodá. Ani jedna operace nedodává hlas osoby, která jméno zavolala.

## 1. Rozsah a verze

| Identifikátor | Platí pro | Vstupní bod JavaScriptu |
| --- | --- | --- |
| `beforeword/1.0` | Záznam, souřadnice a kompaktní souřadnice | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Sezení, promítnutá varianta a uložená historie | `dist/index.js` · `TRANSFORM` |

Verze produktu je 2.0. Výše uvedené 2 řetězce identifikují datové formáty. Každý řetězec musí přesně odpovídat, včetně velikosti písmen. Verze referenčního balíčku je oddělená. Oba moduly ES ponechte pohromadě. Druhý importuje první a znovu exportuje jeho veřejné API. Implementace samotných map záznamů může první modul používat nezávisle.

Smlouva pokrývá posloupnost dodanou modulu. Se všemi pozicemi se zachází stejně, včetně interpunkce, slova „beforeword“ a níže uvedených názvů polí. Jádro nevybírá žádnou pasáž, nepřiřazuje žádné čtení a nenavrhuje žádnou hodnotu pro slot. Variantu vytvářejí pouze explicitní úpravy. Protokol ani nevyžaduje změnu, ani nevybírá pravidlo pro čtení řádku, jako je `1 + 1 = 10`.

Následující pravidla určují pozorovatelné výsledky. Jiná implementace může používat odlišné datové struktury. Podrobnosti o hodnotách JavaScriptu, výjimkách a identitě objektů určují referenční API.

## 2. Vstup a zápis

### Striktní dekódování

Záznam je konečná posloupnost bajtů ve striktním UTF-8. Prázdný vstup je platný. Funkce pro práci s bajty přijímají `Uint8Array` v nesdílené paměti. Kopírují jen tu část vyrovnávací paměti, kterou vymezuje předaný pohled. Bajt 0 je prvním bajtem tohoto pohledu, a to i u dílčího pole. Pozdější změna vstupu nemůže změnit výsledek.

Čtěte bajty v pořadí, v jakém jsou uloženy. Každá posloupnost začínající prvním dosud nepřečteným bajtem musí odpovídat právě 1 řádku tabulky. Hodnoty jsou uvedeny v šestnáctkové soustavě, obě meze jsou zahrnuty. Pomlčka znamená, že další bajt už do této posloupnosti nepatří. Pravidla vycházejí z RFC 3629 §4.

| První | Druhý | Třetí | Čtvrtý |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC nebo EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

Má-li posloupnost 1 bajt, použijte jeho hodnotu. U posloupnosti o délce 2, 3 nebo 4 bajtů vezměte z prvního bajtu 5, 4 nebo 3 nejméně významné bity podle délky posloupnosti. Z každého dalšího bajtu postupně připojte zprava 6 nejméně významných bitů. Pokud nevyhovuje žádný řádek tabulky, ohlaste chybu na prvním bajtu této posloupnosti. To platí i pro neúplnou posloupnost na konci vstupu. Nevracejte dílčí výsledek.

Adaptéry řetězců přijímají primitivní řetězec JavaScriptu. Každý vysoký surogát `D800–DBFF` čtěte s přesně 1 následujícím nízkým surogátem `DC00–DFFF`. Pro kódové jednotky `h` a `l` je skalár `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Při prvním nepárovém surogátu řetězec odmítněte a uveďte index tohoto surogátu v UTF-16. Ostatní jednotky se čtou jednotlivě. Má-li kontrola proběhnout nad původním řetězcem, předejte jej přímo adaptéru. Předběžný převod pomocí `TextEncoder` už mohl nepárový surogát nahradit.

Zachovejte U+FEFF i na začátku, doslovné U+FFFD, U+0000, řídicí znaky, nepřiřazené skaláry i neznaky. Zachovejte velikost písmen, mezery a konce řádků. Neprovádějte žádnou normalizaci, ořezávání, nahrazování chyb, typografické převody, identifikaci jazyka ani segmentaci na slova nebo grafémy. CR a LF zabírají samostatné pozice. Posloupnosti `"é"` a `"e\u0301"` mají po řadě 1 a 2 buňky. Escapované sekvence v uvozovkách v příkladech označují dekódované hodnoty řetězců.

### Tři souřadnicové systémy

**Buňka** představuje 1 skalární hodnotu Unicode v logickém pořadí posloupnosti, nezávisle na rozvržení nebo směru zápisu. Glyf může zabírat více buněk. Pro `n` buněk existuje `n + 1` hranic očíslovaných od 0 do `n`. Interval `[from,to)` zahrnuje levý krajní bod a vylučuje pravý krajní bod. Vyžadujte `0 ≤ from ≤ to ≤ n`. Prázdný interval `[n,n)` je platný, včetně případu, kdy `n = 0`.

Jedna buňka má dvě hranice, jednu před sebou a druhou za sebou. Zápis `n + 1` jsme se naučili číst podle dohody. Naučili jsme se i „jednu“, „před“, „za“ a všechna slova vysvětlující tento zápis.

Všechny indexy, offsety a počty jsou celá čísla od 0 do 9 007 199 254 740 991, s ohledem na příslušný limit posloupnosti. Odmítněte zápornou nulu, zlomky, nekonečné hodnoty a implicitní převody. V UTF-8 se posuny měří v bajtech, v UTF-16 v kódových jednotkách.

| Skalár, šestnáctkově | Šířka UTF-8 | Šířka UTF-16 |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF nebo E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Nechť `B(i)` a `U(i)` udávají počet bajtů a počet kódových jednotek UTF-16 před hranicí `i`. Obě hodnoty začínají na nule. Pro každý skalár na indexu `i` přičtěte odpovídající šířky, abyste získali `B(i+1)` a `U(i+1)`. Jeho 4 posuny jsou v tomto pořadí `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. Jeho **slot** je objekt `{from: i, to: i+1}`. Slot nemá žádné pole obsahu. Všechny úpravy budou používat tyto původní hranice skalárů, i když se délka varianty později změní.

## 3. Datový kontrakt

### Společná hlavička

Každá mapa, relace, projekce a uložená historie začíná pěti poli. Pole se objevují přímo v objektu. Neexistuje žádná vnořená hlavička. První pole závisí na vrstvě.

| Pole ve výstupním pořadí | Požadovaná hodnota JSON |
| --- | --- |
| `protocol` | `"beforeword/1.0"` pro mapy nebo `"beforeword/transform/1.0"` pro editační vrstvu |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Pro každý vstup má pole `finalMeaningAllowed` hodnotu `false`. Podle tohoto pravidla se neurčuje konečný výklad. Hodnota neoznačuje text za nepravdivý. Názvy a hodnoty polí nedokládají autorství, souhlas ani pravdivost tvrzení. Záznam v relaci si ponechává vlastní základní hlavičku. „Podle“, „pravidla“ i „nepravdivý“ jsou také naučená slova.

Každý uvedený objekt má přesně svá určená pole. Pole jsou hustá a uspořádaná. Používejte běžná data s vlastními vyjmenovatelnými datovými vlastnostmi. Proxy, gettery a spustitelné objekty držte mimo API. Pro referenční bajty vypisujte klíče v daném pořadí pomocí ECMAScript `JSON.stringify` bez parametru replacer, přidaných mezer nebo nadbytečných únikových sekvencí. Výsledek kódujte v UTF-8 bez značky BOM před dokumentem JSON a bez závěrečného znaku nového řádku. Tím zůstane případné U+FEFF uvnitř zdroje nedotčeno. Rozšířené příklady používají mezery kvůli čitelnosti.

Čtečky kontrolují dekódované hodnoty a mohou přijmout jiné pořadí členů objektu. Zápisy JSON jako `"Я"` a `"\u042F"` se dekódují na stejnou hodnotu. Kde je nutné vynutit jedinečné klíče, zkontrolujte je před parsováním. JavaScript `JSON.parse` ponechá poslední výskyt.

### Tři mapy

| Konstruktor | Výsledek | Pole následující za hlavičkou |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

Úplná mapa obsahuje přesné dekódované `source`. Každé pole má délku `n`. Každá buňka nese index `id` od nuly, řetězec s jediným skalárem `value`, jeho štítek `codePoint` a čtyři posuny. Štítek zapisujte jako `U+` následované velkými šestnáctkovými číslicemi, zleva doplněnými nulami na nejméně čtyři číslice. Zřetězení všech `value` v pořadí musí dát celý zdroj.

Pro bajty `D0 AF` je úplná mapa

```json
{
  "protocol": "beforeword/1.0",
  "status": "RECORD_ONLY",
  "authority": "NONE",
  "finalMeaningAllowed": false,
  "encoding": "UTF-8",
  "source": "Я",
  "cells": [
    {
      "id": 0, "value": "Я", "codePoint": "U+042F",
      "byteStart": 0, "byteEnd": 2, "utf16Start": 0, "utf16End": 1
    }
  ],
  "slots": [{"from": 0, "to": 1}]
}
```

Strukturní mapa vypouští `source`. Její buňky obsahují přesně `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` v tomto pořadí. Souřadnice a sloty souhlasí s úplnou mapou.

Kompaktní mapa ukládá pro každý skalár jednu číslici ASCII od `1` do `4`, v pořadí, jako jediný řetězec `widths` bez oddělovačů. Každá číslice udává šířku UTF-8. Strukturní mapu rekonstruujte pomocí prefixových součtů v §2. Přírůstek UTF-16 je 2 pro číslici `4` a jinak 1. Vygenerujte jeden slot pro každou číslici. Prázdný vstup dává `widths: ""`, nebo dvě prázdná pole v kterékoli rozšířené mapě, s `source: ""` v úplné mapě.

### Validace a obnova bajtů

Na dekódovaných datech použijte `isRecordMap(x)`, `isStructureMap(x)` nebo `isCompactMap(x)`. Každá vrací boolean pro právě tento tvar. Validujte hlavičku, povolené klíče a typy. V kompaktní mapě kontrolujte každou číslici. V rozšířených mapách ověřte obě délky polí, každý index, každý slot a každou po sobě jdoucí hranici od nuly. Ve strukturní mapě vyžadujte bajtové šířky od 1 do 4 a odpovídající šířku UTF-16. V úplné mapě projděte zdroj nezávisle, porovnejte každý skalár, štítek a šířku a vyžadujte, aby poslední buňka vyčerpala zdroj. Samotná kontrola tvaru přehlédne nekonzistence mezi poli.

`expandStructure` nejprve validuje kompaktní mapu. `restore(record)` znovu validuje úplnou mapu před alokací nového `Uint8Array` délky `B(n)`. Hodnotu každé buňky kódujte v pořadí pomocí nejkratší sekvence UTF-8 z §2. U vícebajtové hodnoty vkládejte po sobě jdoucí nízké šestibitové skupiny do pokračovacích bajtů zprava doleva s prefixem `10`. Zbývající bity oprefixujte `110`, `1110` nebo `11110` pro šířky 2, 3 nebo 4. Jediné přijímané kódování každého skaláru umožňuje obnovu bajt po bajtu. Řetězcový vstup obnoví kódování UTF-8 tohoto řetězce.

Ani jedna forma souřadnic obecně nemůže dodat původní hodnoty. Obě odhalují vzory délek. Validace kontroluje vnitřní konzistenci. Totožnost se samostatně drženým zdrojem potvrďte porovnáním obnovených bajtů s tímto zdrojem.

## 4. Rozsahy a inverzní vyhledávání

Použijte čerstvou úplnou nebo strukturní mapu, nebo již validovanou neměnnou kopii. Kompaktní mapu nejprve rozviňte. Funkce rozsahů spoléhají na integritu mapy a znovu ji nevalidují.

`rangeOf(map, from, to)` vrací `Span` s klíči `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. Poslední čtyři hodnoty jsou `B(from)`, `B(to)`, `U(from)`, `U(to)`. Na nenulové hranici čtěte konec předchozí buňky.

`boundaryAt(map, axis, offset)` přijímá `"byte"` nebo `"utf16"`. Zkontrolujte posun vůči odpovídajícímu celkovému počtu, včetně. V nule vraťte 0. Jinak najděte první buňku, jejíž konec na této ose je větší než nebo roven posunu. Její index plus jedna vraťte jen při rovnosti. Posun uvnitř intervalu selže bez zaokrouhlování.

Pro `"Я 🍀\r\n"` je kompaktní výsledek `"21411"`. Konečná hranice je 5, na bajtu 9 a jednotce UTF-16 6.

| Buňka | Skalár | Bajty | Jednotky UTF-16 |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

Bajtový interval `[3,7)` se dekóduje na stejný řetězec jako JavaScriptový slice `source.slice(2,4)`. Posun UTF-16 3 padá dovnitř zástupného páru. Jako hranice je neplatný, i když hranice skaláru 3 existuje.

## 5. Reverzibilní úpravy

### Relace a akce

`openBytes(bytes)` a `openText(text)` používají stejná vstupní pravidla jako jádro. Nová relace obsahuje plné `record`, prázdné seřazené pole `edits`, dva prázdné zásobníky historie `past` a `future` a nulové počty `undoCount` a `redoCount`, v tomto pořadí za hlavičkou úprav. Předávejte jen relace vrácené modulem. Uložená data načítejte přes `deserialize`.

Úprava má seřazené klíče `kind`, `from`, `to`, následované `value` přesně tam, kde je vyžadováno. Cíl odstranění má jen `from` a `to`. Oba indexy vždy odkazují na původní záznam.

| `kind` | Vyžadovaný rozsah | `value` | Výstup |
| --- | --- | --- | --- |
| `hide` | `from < to` | Chybí | Prázdný řetězec |
| `slot` | `from < to` | Chybí | `[ ___ ]` |
| `replace` | `from < to` | Vyžadováno | Dodaný řetězec |
| `insert` | `from = to` | Vyžadováno | Dodaný řetězec |

Pro každou dodanou hodnotu vyžadujte neprázdný, správně utvořený primitivní řetězec. K nevydání ničeho použijte `hide`. Konstanta `PLACEHOLDER` má sedm ASCII skalárů, hexadecimálně `5B 20 5F 5F 5F 20 5D`. Nevyplněný slot jádra nese jen souřadnice. Výslovná akce `slot` vydá zástupný symbol jednou pro celý svůj rozsah. Druh zachovejte, i když náhrada hláskuje `[ ___ ]` nebo přesně opakuje zdroj. Žádný literál ve zdroji nespouští úpravu.

### Atomická transakce

`commit(s, {remove, add})` bere dvě povinná pole. Alespoň jedno musí obsahovat položku. Použijte následující kroky jako jeden celek.

1. Zkontrolujte tvar operace a obě pole. Ověřte a zkopírujte cíle ve vstupním pořadí, potom příchozí úpravy. Každý tvar kontrolujte před jeho mezemi, potom zkontrolujte rozsah akce a případnou hodnotu.
2. Každou kopii seřaďte vzestupně podle `from`, při shodě vzestupně podle `to`. Každé odstranění spárujte právě jednou se stávajícími aktivními úpravami podle obou koncových bodů. Chybějící i opakované cíle selžou, i když se stejný cíl vyskytuje v `add`.
3. Zbývající úpravy spojte s přidanými a seřaďte podle stejného pravidla. Pro každou po sobě jdoucí dvojici `a, b` odmítněte `b.from < a.to` nebo shodné dvojice koncových bodů. Tím se odmítají protínající se rozsahy, vložení striktně uvnitř spotřebovaného rozsahu a dvě vložení v jednom bodě.
4. Při úspěchu vraťte novou relaci s tímto plánem, stejným původním záznamem a jednou novou položkou historie obsahující plné odstraněné i přidané úpravy. Zásobník opakování v nové relaci vyprázdněte. Při selhání zůstává celá dřívější relace dostupná bez částečné změny.

Sousední intervaly jsou povoleny. Na sdílené hranici je pořadí výstupu levý interval, vložení a potom pravý interval. Chcete-li do jednoho bodu vložit několik skalárů, odešlete jeden řetězec. Chcete-li změnit aktivní úpravu, odstraňte její přesný cíl a ve stejné transakci přidejte novou úpravu. Úspěšná transakce se počítá jako krok, i když promítnutý text zůstane totožný.

### Historie

Referenční implementace zmrazuje mapy, relace, úpravy, odkazy historie, projekce a jejich složková pole a objekty. Neudržuje žádnou skrytou aktuální relaci. Každý zásobník je `null` nebo odkaz s `change`, `next`, `depth`. Změna obsahuje `removed` a `added`. Hloubka je o 1 větší než hloubka dalšího odkazu, přičemž pro prázdný zásobník se používá 0. Počty se rovnají příslušným hloubkám. Staré relace zůstávají použitelné napříč větvemi.

| Volání | Výsledek |
| --- | --- |
| `apply(s, ...edits)` | Jedna transakce bez odstranění. Vyžaduje alespoň jednu úpravu. |
| `revert(s, from, to)` | Jedno vratné odstranění přesného aktivního cíle. |
| `reset(s)` | Jedno vratné odstranění všech aktivních úprav. Když není aktivní žádná, vrací `s` beze změny. |
| `undo(s)` | Odstraňte přidání posledního kroku, obnovte jeho odstranění a přesuňte tento krok z minulosti do budoucnosti. |
| `redo(s)` | Znovu použijte další budoucí krok a přesuňte jej zpět do minulosti. |

Je-li příslušný zásobník prázdný, `undo` nebo `redo` vrací stejný objekt relace. Reset bez aktivních úprav také zachovává případné kroky opakování.

## 6. Promítnutí varianty

`project(s)` vrací hlavičku úprav následovanou `text` a `spans`. Každý segment v `spans` má seřazené klíče `kind`, `source`, `view`. Jak `source`, tak `view` jsou `Span`, jak je určeno v §4, každý měřený na své vlastní posloupnosti. Původní řetězec zůstává v `s.record.source`.

Začněte s kurzorem původu na 0 a všemi třemi posuny zobrazení na 0. Projděte seřazené aktivní úpravy. Pro každou neprázdnou mezeru mezi kurzorem a další úpravou vydejte jeden segment `keep`. Tuto mezeru přesně zkopírujte. Pro každou úpravu vydejte jeden segment podle §5 a potom nastavte kurzor na její `to`. Po poslední úpravě zkopírujte případný neprázdný ocas jako jeden `keep`. Pro každé vydání vezměte posuny původu ze záznamu a posuny zobrazení navyšte o počet skalárů, délku UTF-8 a délku UTF-16 vydaného řetězce. Tyto řetězce v daném pořadí zřetězte a vytvořte `text`.

Obě posloupnosti jsou pokryty souvisle. U každého vložení zachovejte prázdné rozpětí zdroje a u každého skrytého rozsahu prázdné rozpětí zobrazení. Sousední akce ponechte oddělené. Nezměněný prázdný zdroj dává `text: ""` a `spans: []`.

### Ukázka promítnutí

Začněte se stejnými pěti buňkami jako v §4. Místo prvního skaláru vypište zástupný řetězec, vložte vykřičník, skryjte mezeru a symbol čtyřlístku nahraďte řetězcem `"e\u0301"`. Varianta je `"[ ___ ]!e\u0301\r\n"`. V posledních dvou sloupcích jsou uvedeny posuny ve variantě.

| Druh | Skaláry zdroje | Skaláry zobrazení | Bajty zobrazení | UTF-16 zobrazení |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Přesun hranice mezi posloupnostmi

`mapBoundary(p, axis, offset)` bere projekci z `project` a **skalární hranici** na `"source"` nebo `"view"`. Zkontrolujte meze na požadované straně. Vraťte `{min, max, exact}` na opačné straně. Zde jsou obě meze včetně.

Pro pozici `x` zohledněte každý segment, který na zvolené ose začíná nejpozději v `x` a končí nejdříve v `x`. Na společné hranici zahrňte oba sousední segmenty i všechny segmenty nulové délky v tomto bodě. Nechť `a,b` jsou meze na zvolené ose a `c,d` meze na druhé ose. Použijte první pravidlo, jehož podmínky jsou splněny.

| Případ | Přispívající hranice na opačné straně |
| --- | --- |
| `keep` | Jediná hranice `c + (x - a)` |
| `a = b` | Všechny z `[c,d]` |
| `x = a` | Jen `c` |
| `x = b` | Jen `d` |
| Vnitřek úpravy | Všechny z `[c,d]` |

Vezměte nejmenší a největší přispěnou hodnotu. Nastavte `exact` na `min === max`. Bez segmentů se 0 mapuje přesně na 0. V tabulce výše se hranice zdroje 1 mapuje na hranice zobrazení 7 až 8. Hranice zobrazení 8 se mapuje zpět na hranice zdroje 1 až 2. Jediný výsledek popisuje jen pozici. Nikdy nevyvozujte korespondenci mezi jednotlivými znaky uvnitř náhrady, ani při stejných délkách.

## 7. Uložení a obnovení relace

`serialize(s)` vrací řetězec JSON obsahující v daném pořadí hlavičku úprav, `source`, `steps`, `cursor`. Zapište celý původní řetězec beze zbytku. Použité kroky vypište od nejstaršího, potom zbývající kroky v pořadí pro znovuprovedení. Každý krok obsahuje `remove` a `add`, obojí seřazené jako v §5. Odstraněné úpravy zapisujte jen jako cíle a přidání jako celé úpravy. Kurzor se rovná počtu použitých kroků. Jeden slot použitý na jedinou buňku `"Я"` dává

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` vyžaduje primitivní řetězec. Parsujte JSON, ověřte přesnou hlavičku a množinu polí, vyžadujte pole kroků a platný kurzor v `[0, steps.length]`. Otevřete původní zdroj, potvrďte **každý** krok postupně, včetně všech kroků za kurzorem, potom vraťte zpět ke kurzoru. Totéž řazení, které platí při potvrzení, platí i při importu. Chybný budoucí krok zneplatní celý soubor. Platný soubor zrekonstruuje aktivní úpravy i oba směry historie.

`originalBytes(s)` volá `restore(s.record)`. Kontroluje a kopíruje původní obsah bez ohledu na aktivní úpravy. U libovolné relace lze původní obsah obnovit před uložením i po uložení, znovuotevření, vrácení zpět nebo resetu.

**Uložená relace obsahuje původní obsah, skryté pasáže, nahrazené hodnoty v ponechaných krocích a úpravy dostupné pro znovuprovedení.** Pro export prosté varianty exportujte jen `project(s).text`. Obecně ani text, ani projekce neposkytují dost dat k obrácení změny. Skrytí a nahrazení neposkytují žádnou záruku anonymity. Vnitřně konzistentní historie může přesto popisovat jiný zdroj.

## 8. Chyby

`RecordError` má `code` a nulový index `offset`. Jeho zpráva je při nulovém offsetu jen samotný kód, jinak `code@offset`. Tytéž chyby se podle relevance vztahují i na přímá volání vrstvy úprav.

| Kód | Podmínka odmítnutí | Offset |
| --- | --- | --- |
| `INVALID_UTF8` | První chybně utvořená bajtová sekvence, včetně nadbytečně dlouhých, useknutých, surogátových a mimo rozsah ležících kódování | Její první bajt ve vstupním pohledu |
| `INVALID_UTF16` | První nepárový surrogate ve zdroji nebo v hodnotě úpravy | Index UTF-16 v rámci daného řetězce |
| `INVALID_BYTES` | Nesprávný typ pohledu, odpojený pohled nebo pohled mimo meze | `null` |
| `SHARED_BYTES` | Bajtový pohled podložený sdíleným úložištěm | `null` |
| `INVALID_STRING` | Adaptér zdrojového řetězce obdržel neprimitivní řetězec nebo jiný typ | `null` |
| `INVALID_MAP` | Neplatná plná mapa pro obnovení nebo kompaktní mapa pro rozvinutí | `null` |
| `INVALID_RANGE` | Neznámá osa, neplatný index, obrácený interval nebo mez mimo svou posloupnost | `null` |
| `NOT_BOUNDARY` | Bajtový offset nebo offset UTF-16 v rozsahu uvnitř skaláru v `boundaryAt` | Odmítnutý offset na dané ose |

`TransformError` nese jako zprávu kód a nemá žádné pole offsetu.

| Kód | Podmínka odmítnutí |
| --- | --- |
| `INVALID_EDIT` | Nesprávná pole nebo pole, prázdná transakce, neznámý druh, nekompatibilní rozsah, chybějící, prázdná, chybně typovaná nebo zakázaná hodnota |
| `MISSING_EDIT` | Cíl odstranění chybí nebo se opakuje |
| `OVERLAP` | Kombinovaný plán po odstraněních porušuje §5 |
| `INVALID_SESSION` | Nesprávný vstupní typ, syntaxe JSON, hlavička, tvar, kurzor, zdroj nebo jakýkoli neplatný krok při importu |

Například prázdný rozsah v mezích je pro `insert` legální a pro `hide` dává `INVALID_EDIT`. Obrácené koncové body dávají `INVALID_RANGE`. Během `deserialize` se chyby syntaxe, záznamu a transformace mění na `INVALID_SESSION`.

## 9. Příklady shody

Každý blok JavaScriptu spusťte samostatně v Node.js 24. Uložte blok jako `example.mjs` vedle extrahovaného adresáře `dist` a z tohoto kořene spusťte `node example.mjs`. Příklady používají sestavené moduly a knihovnu asercí Node. Úspěšné spuštění skončí bez výstupu.

### Znovu sestavte záznam a zkontrolujte každou hranici

```js
import assert from "node:assert/strict";
import {
  beforeword, fromString, restore, isRecordMap,
  structureOnly, compactStructure, expandStructure,
  rangeOf, boundaryAt
} from "./dist/record.js";

const bytes = Uint8Array.of(0xd0, 0xaf, 32, 0xf0, 0x9f, 0x8d, 0x80, 13, 10);
const m = beforeword(bytes);
assert.deepEqual(m, fromString("Я 🍀\r\n"));
const copy = JSON.parse(JSON.stringify(m));
assert.ok(isRecordMap(copy));
assert.deepEqual(restore(copy), bytes);
const compact = compactStructure(bytes);
assert.equal(compact.widths, "21411");
const geometry = expandStructure(compact);
assert.deepEqual(geometry, structureOnly(bytes));
assert.deepEqual(rangeOf(m, 2, 3), {
  from: 2, to: 3, byteStart: 3, byteEnd: 7, utf16Start: 2, utf16End: 4
});
for (let i = 0; i <= m.cells.length; i++) {
  const edge = rangeOf(geometry, i, i);
  assert.equal(boundaryAt(m, "byte", edge.byteStart), i);
  assert.equal(boundaryAt(m, "utf16", edge.utf16End), i);
}
assert.throws(() => boundaryAt(m, "utf16", 3),
  {code: "NOT_BOUNDARY", offset: 3});
assert.throws(() => beforeword(Uint8Array.of(65, 0xe1, 0x80, 32)),
  {code: "INVALID_UTF8", offset: 1});
assert.throws(() => fromString("🍀\ud800"),
  {code: "INVALID_UTF16", offset: 2});
copy.cells[0].codePoint = "U+42F";
assert.equal(isRecordMap(copy), false);
assert.throws(() => restore(copy), {code: "INVALID_MAP", offset: null});
```

### Upravte editaci a znovu otevřete větev opakování

```js
import assert from "node:assert/strict";
import {
  openText, apply, commit, undo, redo, reset, revert,
  project, mapBoundary, serialize, deserialize, originalBytes
} from "./dist/index.js";

const source = "Я 🍀\r\n";
const start = openText(source);
const a = apply(start,
  {kind: "replace", from: 2, to: 3, value: "e\u0301"},
  {kind: "hide", from: 1, to: 2},
  {kind: "insert", from: 1, to: 1, value: "!"},
  {kind: "slot", from: 0, to: 1}
);
const p = project(a);
assert.equal(p.text, "[ ___ ]!e\u0301\r\n");
assert.deepEqual(p.spans.map(x => x.kind),
  ["slot", "insert", "hide", "replace", "keep"]);
assert.deepEqual(mapBoundary(p, "source", 1), {min: 7, max: 8, exact: false});
assert.deepEqual(mapBoundary(p, "view", 8), {min: 1, max: 2, exact: false});
assert.throws(() => apply(a, {kind: "insert", from: 1, to: 1, value: "!"}),
  {code: "OVERLAP"});
const b = commit(a, {
  remove: [{from: 0, to: 1}],
  add: [{kind: "replace", from: 0, to: 1, value: "[ ___ ]"}]
});
assert.equal(project(b).text, p.text);
assert.equal(project(b).spans[0].kind, "replace");
const saved = serialize(undo(b));
const c = deserialize(saved);
assert.equal(c.redoCount, 1);
assert.equal(serialize(redo(c)), serialize(b));
assert.deepEqual(originalBytes(c), new TextEncoder().encode(source));
assert.equal(project(reset(c)).text, source);
assert.equal(revert(c, 1, 1).redoCount, 0);
assert.equal(project(start).text, source);
const bad = JSON.parse(saved);
bad.steps[1].add[0].value = "";
assert.throws(() => deserialize(JSON.stringify(bad)), {code: "INVALID_SESSION"});
```

### Kontroly pro nezávislou implementaci

U jádra porovnejte všechny hodnoty polí a pořadí prvků v poli. Pro bajtově totožnou výměnu navíc porovnejte serializaci v §3. Ověřte obnovu pro platný vstup a přesné pozice odmítnutí pro chybný vstup. Zahrňte prázdnou sekvenci, podpole, U+FEFF, U+FFFD, všechny přechody šířky, kombinační značky, doplňkové skaláry a vložené řídicí znaky. Porovnejte expanzi s přímou konstrukcí a otestujte obě inverzní osy na každé hranici i na každém vnitřním posunu.

U vrstvy editací porovnejte text, pořadí segmentů a všech 6 souřadnic na každé straně. Ověřte atomické odmítnutí, sousední rozsahy, vložení na obou koncích, vrácení i opakování současných odebrání a přidání, nahrazení větve a přehrání za kurzorem. Skrytí celého neprázdného zdroje musí zanechat prázdný pohled, jehož jediná hranice se mapuje na `{min: 0, max: n, exact: false}`. U nezměněného prázdného zdroje je výsledek na 0 roven `{min: 0, max: 0, exact: true}`. Referenční historie vytvořená pomocí `serialize` musí přežít `serialize(deserialize(history))` beze změny.

## 10. Meze integrace

Moduly pracují v paměti bez slovníku, modelu, národního prostředí, sítě, DOM, hodin nebo úložné služby. Při zpracování bajtů modul zkopíruje vstup a projde jej. V rozvinuté mapě připadá na každý skalár 1 buňka a 1 slot. Při sestavování kompaktní mapy se kromě kopie vstupu a výsledku používá dočasná vyrovnávací paměť o velikosti nejvýše 4 096 bajtů. Sestavení, ověření i obnova záznamu mají lineární časovou složitost. V rozvinuté mapě pracuje `rangeOf` v konstantním čase a `boundaryAt` používá binární vyhledávání.

Editace sdílejí původní záznam a vytvářejí seřazené aktivní pole. Historie ukládá změny po krocích. Náklady na přehrání závisejí na všech mezilehlých plánech. Práce projekce zahrnuje výstupní text a segmenty. Mapování hranic používá binární vyhledávání a navštěvuje každý dotýkající se segment, potenciálně všechny, když se rozsahy zhroutí. Platí běhové limity pro pole, řetězce a paměť. Meze pro nedůvěryhodné vstupy a historie nastavte v integrující aplikaci. Protokol neurčuje žádné zkracování ani velikost stránky.

Záruka začíná na dodaném vstupu. Ovládací prvek formuláře, parser HTML nebo krok extrakce už mohl řádek změnit. Chcete-li porovnat původní bajty souboru, předejte tyto bajty přímo. Posun textu v DOM se vztahuje k přesnému uzlu použitému pro zdroj. Stránka s více uzly potřebuje samostatné mapování.

Pro jazyk této specifikace platí také Protokol čtení. Veškerý jazyk je naučená konvence, včetně „záznam“, „zdroj“, „přesný“, „autorita“, hodnoty `RECORD_ONLY` v poli `status` a názvu „beforeword“. Úspěšné porovnání hlásí shodu podle uvedených pravidel. Žádné slovo v tomto hlášení se nestává tím, co pojmenovává.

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
