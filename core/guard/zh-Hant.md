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
