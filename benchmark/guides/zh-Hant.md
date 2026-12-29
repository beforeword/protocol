# AI 基準測試

[beforeword](../README.md) · [評測方法](https://beforeword.xyz/protocol/zh-hant/benchmark/method/)

## 驗證檔案

解壓縮後，在該資料夾中使用 Python 3.10 或更新版本執行指令。驗證時無須連網，也無須載入模型。

~~~sh
python3 -B verify.py
~~~

## 逐字比對 · 180 則回答

啟動本機模型伺服器，將 MODEL 換成正確的模型名稱。每次執行都要使用新的輸出檔案。

~~~sh
python3 -B run.py --track machine --lang zh-Hant --model MODEL --out replies.jsonl
python3 -B expanded/score.py zh-Hant replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## 回答紀錄 · 48 項

~~~sh
python3 -B run.py --track responses --lang zh-Hant --model MODEL --out responses.jsonl
~~~

其中 10 項指定了用來比對的字串，有 3 項指定的是空字串。其餘 38 項只記錄回答及其狀態，不標示是否相符。

~~~sh
python3 -B expanded/score.py zh-Hant responses.jsonl --responses --out comparison.json
~~~

## 簡短測試 · 25 × 14

請分別報告各項結果。只有正常結束且未輸出任何字元才算空白回答。逾時視為失敗。不能只憑沒有輸出便推斷內部處理過程。

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~

## 依照回覆自己的規則檢查回覆

每種語言都有四組成對的候選答案。每一組中的兩個答案，差別只在於它們納入了哪些詞。每個答案都各自單獨呈現。當規則涵蓋了問題與答案兩邊的每一個詞時，模型回傳 A。只要漏掉任何詞，就回傳 B。這些字母，以及評分規則中的詞，也同樣只是約定。

第一版指令也可能被讀成要求逐詞列舉。第二版明確說明，一句概括的話也可以涵蓋每一個詞。原文和答案不變。每格表示兩項都答對的組數。

只有當同一輪裡兩個選項都和答案鍵一致時，那一組才算數。同樣的八個項目會用在三輪中。每一次請求都從空白歷史開始。重複與翻譯會如實標示。

這項測試記錄回答中的 A 或 B 是否與指定的字母相符。答案表、任何評語和這份報告裡的每一個詞也都是學來的。字母相符並不能說明模型內部發生了什麼。

~~~sh
python3 -B all-words/score.py RESPONSES.jsonl
~~~

[每一個詞 · 成對測試、精確回覆與評分代碼](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
