# 記錄核心

一筆記錄，每個 Unicode 純量值各占一格。核心會保留書寫、標示其邊界，並在每個位置留下一個槽位。它不會為任何符號指定讀法。

> Я

這個西里爾字母占兩個 UTF-8 位元組，對應一個 Unicode 純量值和一個 UTF-16 碼元。「核心會保留書寫」裡的「核心」「會」「保留」「書寫」都是學來的詞。寫下「保留」並不等於執行了保留操作。這段說明裡的每一個詞，包括「學來」和 beforeword，都不例外。

把 TRUTH 當作一行中的一部分來複製，這五個字母在副本裡仍然是原樣。把 TRUTH 當作被要求執行的操作傳入，守衛回傳 HALT。拼法不變。改變的是輸入欄位。

## 本機執行

[下載核心與測試](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [技術規格](https://beforeword.xyz/protocol/zh-hant/core/specification/)

解壓縮套件。從套件根目錄，以 Node.js 18 或更新版本執行範例與相容性測試套件。兩個指令都不需要安裝套件，也不需要網路連線。

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

另請使用 Node.js 24 也執行原始測試套件。

~~~sh
node check.mjs --full
~~~

## 一個符號，三種對映

將這個範例儲存為 dist 資料夾旁的 run.mjs，然後執行 node run.mjs。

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

第一個儲存格的形式如下。

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

座標對映會省略該字母與碼點。精簡對映會回傳字串「2」。還原出的位元組是 208 與 175。字寬無法告訴你寫下的是哪一個字母。畫面上顯示的一個字母，可能會用到數個儲存格。

## 可逆操作

另一個獨立模組可以隱藏選定範圍、保留一個槽位、復原一次編輯，或在儲存工作階段後恢復輸入內容。它會套用所提供的操作。核心絕不會替讀者挑選詞語。已儲存的工作階段會保留原始內容，包括任何被隱藏的文字。

## 範圍

核心不用字典，對任何詞都一視同仁。它保留大小寫，不做 Unicode 正規化，也不發出網路請求。完整記錄包含原文。把輸出當作文字重新輸入，RECORD_ONLY、NONE 和 finalMeaningAllowed 裡的字元與「規則」裡的字元依同一規則處理。

[JSON 綱要](https://beforeword.xyz/protocol/files/schema.json) · [100 個測試案例](https://beforeword.xyz/protocol/files/vectors.json) · [測試](https://beforeword.xyz/protocol/zh-hant/tests/)
