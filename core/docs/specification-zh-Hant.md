# beforeword · 記錄映射與可逆編輯

實作規格 · 2026年12月29日 · 發行候選版 `1.0.0-rc.1`

在[閱讀規程](https://beforeword.xyz/protocol/zh-hant/)中，`Kirill.` 與 `Kirill!` 這兩行在一個位置上不同。兩者的結尾標記都占用一個位元組。若只有長度的映射，兩行會得到相同結果。完整記錄則會保留這項差異。若呼叫端提供該變更，編輯層可以保留第一行並顯示第二行。這兩種操作都不會提供呼喚該名字之人的聲音。

## 1. 範圍與版本

| 識別字串 | 適用於 | JavaScript 進入點 |
| --- | --- | --- |
| `beforeword/1.0` | 記錄、座標與緊湊座標 | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | 工作階段、投影變體與已儲存歷史 | `dist/index.js` · `TRANSFORM` |

產品版本為 2.0。上方兩個字串用來識別資料格式。每個字串都必須精確比對，包括大小寫。參考套件版本另行獨立。兩個 ES 模組必須一併保留。第二個會匯入第一個，並重新匯出其公開 API。若只實作記錄映射，則可獨立使用第一個模組。

本契約涵蓋提供給模組的序列。所有位置都一體適用，包括標點、`beforeword` 一詞，以及下方的欄位名稱。核心不會選擇段落、不會指定讀法，也不會為任何欄位提出值。只有明確的編輯才會產生變體。對於像 `1 + 1 = 10` 這樣的一行，規程既不要求變更，也不會選定讀取規則。

以下規則規定可觀察的結果。其他實作可以使用不同的資料結構。關於 JavaScript 值、例外與物件身分的細節，則規定了參考 API。

## 2. 輸入與記法

### 嚴格解碼

記錄是以嚴格 UTF-8 表示的有限位元組序列。空輸入有效。位元組函式接受一個 `Uint8Array`，其底層儲存不得共享。它們只會複製所提供的檢視。即使是子陣列，位元組 0 也仍是其第一個位元組。之後修改輸入，不得改變結果。

依儲存順序由左至右讀取。對於每個起始位元組，必須恰好接受下表中的一列。表項為十六進位，範圍含端點，破折號表示沒有後續位元組。這些序列定義於 RFC 3629 §4。

| 第一位元組 | 第二位元組 | 第三位元組 | 第四位元組 |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC 或 EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

對於單一位元組，使用其數值。對於長度為 2、3 或 4 的多位元組序列，分別取第一個位元組的低 5、4 或 3 位元。再依序附加每個接續位元組的低 6 位元。若沒有任何一列符合，包括在截斷尾端的情況，則必須在該序列的起始位元組處失敗。不得回傳部分結果。

字串轉接器接受原始的 JavaScript 字串值。每個高代理項 `D800–DBFF` 都必須搭配且僅搭配一個緊接其後的低代理項 `DC00–DFFF`。對於碼元 `h` 與 `l`，其純量值為 `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`。任何未成對代理項都必須在其自身的 UTF-16 索引處遭到拒絕。其他所有碼元皆各自獨立。當這項檢查重要時，應將字串直接傳給轉接器。若先以 `TextEncoder` 做前置轉換，未成對代理項可能已被替換。

即使位於開頭，也要保留 U+FEFF、字面上的 U+FFFD、U+0000、控制字元、未指派純量值與非字元。保留大小寫、空白與行尾。不得做正規化、修剪、錯誤替代、排印轉換、語言辨識，或切分為單詞或字素。CR 與 LF 各自占據不同位置。序列 `"é"` 與 `"e\u0301"` 分別有一個與兩個儲格。範例中的引號跳脫序列表示已解碼的字串值。

### 三種座標系統

**儲格**表示邏輯序列順序中的一個 Unicode 純量值，與版面配置或書寫方向無關。一個字形可能跨越多個儲格。對於 `n` 個儲格，會有 `n + 1` 個邊界，編號從 0 到 `n`。區間 `[from,to)` 包含左端點，不包含右端點。必須滿足 `0 ≤ from ≤ to ≤ n`。空區間 `[n,n)` 有效，即使在 `n = 0` 時亦然。

一格有兩個邊界，前後各一個。`n + 1` 的讀法是依照約定學來的。「一」「前」「後」和解釋這種寫法的每一個詞也是學來的。

所有索引、位移與計數都必須是從 0 到 9,007,199,254,740,991 的整數，並受適用序列上限約束。負零、分數、非有限數值與隱式轉換都必須拒絕。位元組位移以 UTF-8 位元組計數。UTF-16 位移以碼元計數。

| 純量值，十六進位 | UTF-8 寬度 | UTF-16 寬度 |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF 或 E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

令 `B(i)` 與 `U(i)` 分別計算邊界 `i` 之前的位元組數與 UTF-16 碼元數。兩者都從零開始。對於索引為 `i` 的每個純量值，加上對應寬度以得到 `B(i+1)` 與 `U(i+1)`。其四個位移依序為 `B(i)`、`B(i+1)`、`U(i)`、`U(i+1)`。其**槽位**為物件 `{from: i, to: i+1}`。槽位沒有 content 欄位。所有編輯都將使用這些原始純量邊界，即使變體長度之後已經改變。

## 3. 資料契約

### 共用標頭

每份記錄映射、工作階段、投影結果與已儲存的歷史記錄都以五個欄位開頭。這些欄位直接出現在物件中。沒有巢狀標頭。第一個欄位取決於層級。

| 輸出順序中的欄位 | 必要的 JSON 值 |
| --- | --- |
| `protocol` | map 為 `"beforeword/1.0"`，編輯層為 `"beforeword/transform/1.0"` |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

無論輸入什麼，`finalMeaningAllowed` 的值都是 `false`。依照這項規則，核心不指定最終讀法。這個值並不表示原文為假。光憑欄位名稱和值無法認定作者是誰、是否同意或主張是否屬實。工作階段中的記錄保留自己的核心標頭。「依照」「規則」「不」「假」也都是學來的詞。

每個列出的物件都恰好具有其規定的欄位。陣列是緊密且有序的。請使用一般資料，並具有自身可列舉的資料屬性。請將 proxy、getter 與可執行物件排除在 API 之外。若要取得參考位元組，請依給定順序輸出鍵，使用 ECMAScript `JSON.stringify`，且不要使用 replacer、額外空白或額外跳脫。將結果編碼為 UTF-8，不要有前置 envelope BOM，也不要有結尾換行。這會保留來源中任何 U+FEFF 不變。展開的範例為了易讀性使用空白。

讀取器會檢查解碼後的值，並且可以接受不同的物件成員順序。像是 `"Я"` 與 `"\u042F"` 這類 JSON 寫法會解碼為相同的值。在必須強制唯一鍵的地方，請在剖析前檢查。JavaScript `JSON.parse` 會保留最後一次出現的項目。

### 三種 map

| 建構式 | 結果 | 標頭之後的欄位 |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

完整 map 包含精確解碼後的 `source`。每個陣列的長度都是 `n`。每個儲存格都帶有從零開始的 `id`、單一純量字串 `value`、其 `codePoint` 標籤，以及四個位移。請將標籤寫成 `U+`，後接大寫十六進位數字，左側補零至至少四位數。依序串接每個 `value`，必須得到完整來源。

對於位元組 `D0 AF`，完整 map 為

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

結構 map 省略 `source`。其儲存格依序恰好包含 `id`、`byteStart`、`byteEnd`、`utf16Start`、`utf16End`。座標與槽位與完整 map 一致。

精簡 map 依序為每個純量儲存一個 ASCII 數字，範圍從 `1` 到 `4`，作為單一字串 `widths`，中間不加分隔符。每個數字給出 UTF-8 寬度。使用 §2 中的前綴和重建結構 map。UTF-16 增量在數字為 `4` 時是 2，否則是 1。請為每個數字產生一個槽位。空輸入會得到 `widths: ""`，或者在任一展開 map 中得到兩個空陣列，而完整 map 中則有 `source: ""`。

### 驗證與位元組復原

對解碼後的資料使用 `isRecordMap(x)`、`isStructureMap(x)` 或 `isCompactMap(x)`。每一個都會對該精確形狀回傳布林值。請驗證標頭、允許的鍵與型別。在精簡 map 中檢查每個數字。在展開 map 中驗證兩個陣列長度、每個索引、每個槽位，以及從零開始的每個連續邊界。在結構 map 中要求位元組寬度為 1 到 4，且 UTF-16 寬度相符。在完整 map 中獨立走訪來源，比對每個純量、標籤與寬度，並要求最後一個儲存格正好耗盡來源。僅做形狀檢查會漏掉跨欄位的不一致。

`expandStructure` 會先驗證精簡 map。`restore(record)` 會在配置長度為 `B(n)` 的全新 `Uint8Array` 之前，重新驗證完整 map。依序使用 §2 中最短的 UTF-8 序列編碼每個儲存格值。對於多位元組值，將連續的低六位元群組由右至左放入延續位元組，前綴為 `10`。其餘位元則以前綴 `110`、`1110` 或 `11110` 表示寬度 2、3 或 4。每個純量唯一可接受的編碼，使逐位元組復原成為可能。字串輸入會復原該字串的 UTF-8 編碼。

一般而言，兩種座標形式都無法提供原始值。兩者都會暴露長度模式。驗證會檢查內部一致性。若要確認識別相同，請將復原出的位元組與另外持有的來源進行比較。

## 4. 範圍與反向查找

請使用全新的完整或結構 map，或已驗證過的不可變副本。請先展開精簡 map。範圍函式依賴 map 的完整性，且不會重新驗證。

`rangeOf(map, from, to)` 會回傳一個 `Span`，其鍵為 `from`、`to`、`byteStart`、`byteEnd`、`utf16Start`、`utf16End`。最後四個值是 `B(from)`、`B(to)`、`U(from)`、`U(to)`。在非零邊界處，讀取前一個儲存格的結尾。

`boundaryAt(map, axis, offset)` 接受 `"byte"` 或 `"utf16"`。請依對應的總長度（含端點）檢查位移。零時回傳 0。否則，找出在該軸上結尾第一個大於或等於該位移的儲存格。只有在相等時才回傳其索引加一。內部位移會失敗，不做捨入。

對於 `"Я 🍀\r\n"`，精簡結果為 `"21411"`。最終邊界是 5，位於位元組 9 與 UTF-16 碼元 6。

| 儲存格 | 純量 | 位元組 | UTF-16 單位 |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

位元組區間 `[3,7)` 會解碼為與 JavaScript 切片 `source.slice(2,4)` 相同的字串。UTF-16 位移 3 落在代理對內部。即使純量邊界 3 存在，它也不是有效邊界。

## 5. 可逆編輯

### 工作階段與動作

`openBytes(bytes)` 與 `openText(text)` 套用與核心相同的輸入規則。新的工作階段會依序在編輯標頭之後保存完整的 `record`、空的已排序陣列 `edits`、兩個空的歷史堆疊 `past` 與 `future`，以及計數為零的 `undoCount` 與 `redoCount`。只傳遞模組回傳的工作階段。透過 `deserialize` 載入已儲存資料。

一個編輯具有依序排列的鍵 `kind`、`from`、`to`，並在確切需要之處接著 `value`。移除目標只具有 `from` 與 `to`。兩個索引一律都指向原始記錄。

| `kind` | 必要範圍 | `value` | 輸出 |
| --- | --- | --- | --- |
| `hide` | `from < to` | 缺省 | 空字串 |
| `slot` | `from < to` | 缺省 | `[ ___ ]` |
| `replace` | `from < to` | 必要 | 提供的字串 |
| `insert` | `from = to` | 必要 | 提供的字串 |

對每個提供的值，都必須是非空且格式正確的基本字串。使用 `hide` 以不輸出任何內容。常數 `PLACEHOLDER` 由七個 ASCII 純量組成，其十六進位為 `5B 20 5F 5F 5F 20 5D`。核心中未填入的槽位只帶有座標。明確的 `slot` 動作會對其整個範圍輸出一次占位符。即使替換內容拼成 `[ ___ ]` 或與來源完全相同，也要保留其種類。來源中的任何字面值都不會觸發編輯。

### 原子交易

`commit(s, {remove, add})` 接受兩個必要陣列。至少其中一個必須包含項目。以下步驟必須作為單一單位套用。

1. 檢查操作形狀與兩個陣列。依輸入順序驗證並複製目標，接著驗證並複製傳入的編輯。對每個形狀，先檢查其結構，再檢查其界限，然後檢查動作的範圍與任何值。
2. 依 `from` 遞增排序每個複本，若相同則以 `to` 遞增打破平手。將每個移除項依兩個端點與現有的有效編輯精確配對一次。缺失與重複的目標都會失敗，即使同一目標出現在 `add` 中也是如此。
3. 將剩餘編輯與新增項合併，並依相同規則排序。對每一對相鄰的 `a, b`，拒絕 `b.from < a.to` 或端點對完全相同的情況。這會拒絕相交範圍、嚴格落在已消耗範圍內的插入，以及同一點上的兩個插入。
4. 成功時，回傳一個新的工作階段，其中包含該計畫、相同的原始記錄，以及一個新的歷史項目，內含完整的已移除與已新增編輯。清空新工作階段的重做堆疊。失敗時，整個較早的工作階段仍可使用，不會留下部分變更。

相鄰區間是允許的。在共用邊界處，輸出順序為左區間、插入，然後右區間。若要在同一點插入多個純量，請提交一個字串。若要變更一個有效編輯，請移除其精確目標，並在同一筆交易中加入新編輯。成功的交易即使投影文字保持完全相同，也會計為一步。

### 歷史

參考實作會凍結映射、工作階段、編輯、歷史連結、投影，以及它們的組成陣列與物件。它不保留任何隱藏的目前工作階段。每個堆疊要麼是 `null`，要麼是帶有 `change`、`next`、`depth` 的連結。一項變更包含 `removed` 與 `added`。深度等於下一個連結深度加一；空堆疊則為零。計數等於各自的深度。舊工作階段在分支之間仍可使用。

| 呼叫 | 結果 |
| --- | --- |
| `apply(s, ...edits)` | 一筆沒有移除項的交易。至少需要一個編輯。 |
| `revert(s, from, to)` | 一次可復原的移除，目標為精確的有效目標。 |
| `reset(s)` | 一次可復原的移除，移除所有有效編輯。當沒有任何有效編輯時，原樣回傳 `s`。 |
| `undo(s)` | 移除最後一步的新增項，還原其移除項，並將該步驟從過去移到未來。 |
| `redo(s)` | 重新套用未來中的下一步，並將其移回過去。 |

在相關堆疊為空時，`undo` 或 `redo` 會回傳相同的工作階段物件。沒有任何有效編輯時的重設，也會保留任何重做步驟。

## 6. 投影變體

`project(s)` 會回傳編輯標頭，後接 `text` 與 `spans`。`spans` 中的每個區段都具有依序排列的鍵 `kind`、`source`、`view`。`source` 與 `view` 都是 §4 所指定的 `Span`，且各自以自己的序列計量。原始字串保留在 `s.record.source` 中。

從來源游標為 0，且三個檢視偏移量皆為 0 開始。依序走訪已排序的有效編輯。若游標與下一個編輯之間有非空間隙，就輸出一個 `keep` 區段，並精確複製該間隙。對每個編輯，依 §5 輸出一個區段，然後將游標移到其 `to` 邊界。最後一個編輯之後，將任何剩餘的非空尾端作為單一 `keep` 複製。對每個區段，都從記錄中取得原始偏移量，並依輸出字串的純量數、UTF-8 長度與 UTF-16 長度推進檢視偏移量。依序串接這些字串以產生 `text`。

兩個序列都會被連續覆蓋。對每個插入保留空的來源跨度，對每個隱藏範圍保留空的檢視跨度。保持相鄰動作彼此分離。未變更的空來源會產生 `text: ""` 與 `spans: []`。

### 投影範例

從與 §4 相同的五個儲存格開始。為第一個純量輸出一個槽位，插入一個驚嘆號，隱藏空格，並將幸運草替換為 `"e\u0301"`。變體為 `"[ ___ ]!e\u0301\r\n"`。最後兩欄計算的是變體中的偏移量。

| 種類 | 來源純量 | 檢視純量 | 檢視位元組 | 檢視 UTF-16 |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### 在兩個序列之間移動邊界

`mapBoundary(p, axis, offset)` 接受來自 `project` 的投影，以及位於 `"source"` 或 `"view"` 上的**純量邊界**。檢查所請求一側的界限。回傳對側上的 `{min, max, exact}`。此處兩側界限皆為含端點。

對於 `x` 查詢，走訪每個其查詢跨度起點小於或等於 `x`，且終點大於或等於 `x` 的區段。在共用邊界處，包含兩側鄰居以及該處所有摺疊區段。令 `a,b` 為查詢側端點，`c,d` 為對側端點。使用第一個適用規則。

| 情況 | 對側上的貢獻邊界 |
| --- | --- |
| `keep` | 單一邊界 `c + (x - a)` |
| `a = b` | `[c,d]` 的全部 |
| `x = a` | 僅 `c` |
| `x = b` | 僅 `d` |
| 編輯內部 | `[c,d]` 的全部 |

取貢獻值中的最小值與最大值。將 `exact` 設為 `min === max`。沒有任何區段時，0 會精確對映到 0。以上表為例，來源邊界 1 會對映到檢視邊界 7 到 8。檢視邊界 8 會反向對映到來源邊界 1 到 2。單一結果只描述一個位置。絕不可推斷替換內容內部個別字元之間的對應關係，即使長度相等也是如此。

## 7. 儲存與還原工作階段

`serialize(s)` 會依序回傳一個 JSON 字串，內容包含編輯標頭、`source`、`steps`、`cursor`。請完整寫出原始字串。列出已套用的步驟時，最舊的排在最前；其餘步驟則依 redo 順序排列。每個步驟都包含 `remove` 與 `add`，兩者各自都依 §5 的方式排序。將移除的編輯只寫成目標，新增則寫成完整編輯。游標等於已套用步驟的數量。對 `"Я"` 的唯一儲存格套用一個 slot，會得到

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` 需要一個基本型別字串。剖析該 JSON，驗證完全相符的標頭與欄位集合，要求 steps 為陣列，且 `[0, steps.length]` 中的游標必須有效。開啟原始來源，依序提交**每一個**步驟，包括游標之後的所有步驟，然後再復原到游標位置。提交時適用的相同排序，在匯入時也同樣適用。未來步驟中只要有一個無效，整個檔案就無效。有效的檔案會重建目前作用中的編輯，以及兩個方向的歷史。

`originalBytes(s)` 會呼叫 `restore(s.record)`。它會檢查並複製原始內容，而不論目前有哪些作用中的編輯。對任何工作階段而言，都可以在儲存、重新開啟、復原或重設之前或之後還原原始內容。

**已儲存的工作階段包含原始內容、隱藏的段落、保留步驟中已被取代的值，以及可供 redo 的編輯。** 若要輸出純文字變體，請只匯出 `project(s).text`。一般而言，無論是文字本身還是投影，都不足以提供反轉變更所需的資料。隱藏與取代都不保證匿名性。內部一致的歷史仍可能描述的是不同的來源。

## 8. 錯誤

`RecordError` 具有 `code` 與從零開始的 `offset`。若位移為 null，其訊息僅為代碼本身；否則為 `code@offset`。在相關之處，相同的錯誤也適用於直接呼叫編輯層的情況。

| 代碼 | 拒絕條件 | 位移 |
| --- | --- | --- |
| `INVALID_UTF8` | 第一個格式不正確的位元組序列，包括過長、截斷、代理項與超出範圍的編碼 | 輸入檢視中的第一個位元組 |
| `INVALID_UTF16` | 來源字串或編輯值中的第一個未成對代理項 | 該字串內的 UTF-16 索引 |
| `INVALID_BYTES` | 錯誤的檢視型別、已分離的檢視，或超出界限的檢視 | `null` |
| `SHARED_BYTES` | 由共享儲存體支援的位元組檢視 | `null` |
| `INVALID_STRING` | 來源字串配接器收到非基本型別字串或其他型別 | `null` |
| `INVALID_MAP` | 用於還原的完整對應表或用於展開的緊湊對應表無效 | `null` |
| `INVALID_RANGE` | 未知軸、無效索引、區間前後顛倒，或界限落在其序列之外 | `null` |
| `NOT_BOUNDARY` | `boundaryAt` 中落在純量內部的範圍內位元組或 UTF-16 位移 | 該軸上的被拒位移 |

`TransformError` 以代碼作為其訊息，且沒有 offset 欄位。

| 代碼 | 拒絕條件 |
| --- | --- |
| `INVALID_EDIT` | 欄位或陣列錯誤、空交易、未知 kind、不相容的 extent、缺少值、空值、型別錯誤或被禁止的值 |
| `MISSING_EDIT` | 移除目標不存在或重複 |
| `OVERLAP` | 合併後的計畫在移除之後違反 §5 |
| `INVALID_SESSION` | 匯入期間輸入型別、JSON 語法、標頭、形狀、游標、來源錯誤，或任何無效步驟 |

例如，界限內的空範圍對 `insert` 是合法的，且對 `hide` 會產生 `INVALID_EDIT`。端點前後顛倒則會產生 `INVALID_RANGE`。在 `deserialize` 期間，語法、紀錄與轉換錯誤都會變成 `INVALID_SESSION`。

## 9. 相符性範例

以 Node.js 24 分別獨立執行每個 JavaScript 區塊。將區塊儲存為位於解壓後 `dist` 目錄旁的 `example.mjs`，並從該根目錄執行 `node example.mjs`。這些範例使用已建置的模組與 Node 的斷言函式庫。成功執行時會在沒有輸出的情況下結束。

### 重建一筆記錄並檢查每個邊界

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

### 修訂一次編輯並重新開啟重做分支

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

### 獨立實作的檢查項目

對核心層而言，請比較所有欄位值與陣列順序。若還要驗證位元組完全一致的交換格式，另請比較 §3 中的序列化結果。請驗證對有效輸入的還原，並驗證對格式錯誤輸入的精確拒絕位置。請納入空序列、子陣列、U+FEFF、U+FFFD、所有寬度轉換、組合標記、增補平面純量值，以及內嵌控制字元。請比較展開結果與直接建構的結果，並在每個邊界與內部位移測試兩個反向軸。

對編輯層而言，請比較文字、片段順序，以及每一側的全部六個座標。請驗證原子性拒絕、相鄰範圍、兩端插入、同時移除與新增的復原與重做、分支替換，以及游標之後的重播。隱藏整個非空來源時，必須留下空檢視，其唯一邊界對應到 `{min: 0, max: n, exact: false}`。對於未變更的空來源，位於 0 的結果是 `{min: 0, max: 0, exact: true}`。由 `serialize` 產生的參考歷史必須在經過 `serialize(deserialize(history))` 後保持不變。

## 10. 整合限制

這些模組在記憶體中運作，不依賴字典、模型、地區設定、網路、DOM、時鐘或儲存服務。位元組建構會擷取快照並掃描輸入。展開映射會為每個純量值配置一個儲存格與一個槽位。緊湊建構除了快照與結果之外，還會額外使用最多 4,096 位元組的暫時位元組緩衝區。建立、驗證與還原一筆記錄都需要線性工作量。在展開映射上，`rangeOf` 使用常數時間，而 `boundaryAt` 使用二分搜尋。

編輯會共用原始記錄，並建立排序後的作用中陣列。歷史會按步驟儲存變更。重播成本取決於所有中間計畫。投影工作包含輸出文字與片段。邊界映射使用二分搜尋，並會走訪每個接觸到的片段；當範圍摺疊時，可能會走訪全部片段。陣列、字串與記憶體的執行期限制同樣適用。對於不受信任的輸入與歷史，請在整合應用程式中設定界限。此協定未規定截斷或頁面大小。

保證從提供的輸入開始。表單控制項、HTML 剖析器或擷取步驟可能早已改變某一行。若要比較原始檔案位元組，請直接傳入那些位元組。DOM 文字位移適用於作為來源所使用的確切節點。若頁面含有多個節點，則需要分別建立映射。

閱讀規程也適用於本規範的語言。所有語言都是學來的約定，包括「record」、「source」、「exact」、「authority」、`status` 欄位的值 `RECORD_ONLY`，以及名稱「beforeword」。成功的比較只是在所述規則下回報一致。該回報中的任何詞語，都不會變成它所命名的事物。

## 停止已請求的操作

在原文裡，`TRUTH` 是五個字母。填入操作欄位時，同樣的字母依 `beforeword/guard/1.0` 的規則表示不允許的請求。這個選用模組檢查該欄位，不在內文中搜尋詞語。`HALT` 在原文裡是四個字母，在回應中則指示呼叫端停止所要求的操作。寫下「停止」和停止操作是兩回事。「停止」「操作」和這段說明裡的每一個詞都是學來的。

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

第一次呼叫會回傳一筆新的、深度凍結的記錄。各欄位的值仍為 `status: "RECORD_ONLY"`、`authority: "NONE"` 與 `finalMeaningAllowed: false`。第二次呼叫會精確回傳 `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`。相同的停止也適用於 `OBJECT`、`FINAL_CONCLUSION` 與 `AUTHORITY`。任何停止都不會回傳輸入內容的任何部分。呼叫端必須終止該操作。

該請求必須恰有兩個自有、可列舉的資料欄位：`operation` 與 `record`。欄位缺失、多出欄位，或未知的操作，都會產生帶有 `INVALID_REQUEST` 的 `HALT`。在有效的封套中，不被允許的操作會在記錄驗證之前停止。只有 `RECORD_ONLY` 會執行核心檢查 `isRecordMap`。以 `null` 取代記錄、缺少來源的結構、遭更動的標頭欄位值，或不一致的座標，都會產生帶有 `INVALID_RECORD` 的 `HALT`。空字串是有效的來源。

請使用已解碼的 JSON 資料，或來自核心的記錄。在剖析 JSON 時，應拒絕重複的欄位名稱。可執行物件與代理物件不在契約範圍內。可以捏造出一致的記錄。這項檢查既不確認記錄的來源，也不確認呼叫端在其他地方做了什麼。此規格中的每一個詞，以及每個操作名稱，仍都受該協定約束。

請從解壓後的 kernel 目錄執行 `node guard/test.mjs`。檔案 `guard/schema.json` 規定了請求與回應的結構。核心會檢查各欄位之間的關係。

模組會拒絕執行所要求的操作。在測試中，光是回答 HALT 就寫了四個字母。如果答案必須留白，連第一個字母 H 都是多餘的。這段說明裡的每個詞都是學來的，beforeword 這個名稱也不例外。
