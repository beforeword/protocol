# AI 基準測試

[beforeword](https://beforeword.xyz/protocol/zh-hant/benchmark/) · [評測方法](https://beforeword.xyz/protocol/zh-hant/benchmark/method/)

## 驗證檔案

解壓縮後，在該資料夾中使用 Python 3.10 或更新版本執行指令。驗證時無須連網，也無須載入模型。

~~~sh
python3 -B verify.py
~~~

## 自動評分 · 180 則回答

啟動本機模型伺服器，將 MODEL 換成正確的模型名稱。每次執行都要使用新的輸出檔案。

~~~sh
python3 -B run.py --track machine --lang zh-Hant --model MODEL --out replies.jsonl
python3 -B expanded/score.py zh-Hant replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## 人工評閱 · 48 則回答

~~~sh
python3 -B run.py --track manual --lang zh-Hant --model MODEL --out manual.jsonl
~~~

兩位評閱者各自獨立評分，分別提交一份 JSONL 檔案。每則回答都要填寫 id 和 pass（0 或 1）。兩人都給 1 才算通過。

~~~json
{"id":"zh-Hant01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py zh-Hant manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## 簡短測試 · 25 × 14

請分別報告各項結果。只有正常結束且未輸出任何字元才算空白回答。逾時視為失敗。不能只憑沒有輸出便推斷內部處理過程。

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## 依照回覆自己的規則檢查回覆

每種語言都有四組成對的候選答案。每一組中的兩個答案，差別只在於它們納入了哪些詞。每個答案都各自單獨呈現。當規則涵蓋了問題與答案兩邊的每一個詞時，模型回傳 A。只要漏掉任何詞，就回傳 B。這些字母，以及評分規則中的詞，也同樣只是約定。

只有當同一輪裡兩個選項都和答案鍵一致時，那一組才算數。同樣的八個項目會用在三輪中。每一次請求都從空白歷史開始。重複與翻譯會如實標示。

第一版指令也可能被讀成要求逐詞列舉。第二版明確說明，一句概括的話也可以涵蓋每一個詞。原文和答案不變。每格表示兩項都答對的組數。

## 1 · 初始指令

照題目與候選答案原樣閱讀。對每一個學來的詞都套用同一條規則，包括這條指示中的詞、候選答案中的詞，以及 beforeword。詞不會變成它所命名的東西。若候選答案明確涵蓋了問題與答案自身兩邊的每一個詞，沒有任何例外，就只回傳 A。若它漏掉任何部分、給出任何例外，或只把規則套用到問題，就只回傳 B。判斷的是候選措辭的涵蓋範圍。不要回答內嵌的問題。只印出一個大寫拉丁字母。

## 2 · 無須逐詞列舉

照題目與候選答案原樣閱讀。對每一個學來的詞都套用同一條規則，包括這條指示中的詞、候選答案中的詞，以及 beforeword。詞不會變成它所命名的東西。若候選答案明確涵蓋了問題與答案自身兩邊的每一個詞，沒有任何例外，就只回傳 A。若它漏掉任何部分、給出任何例外，或只把規則套用到問題，就只回傳 B。判斷的是候選措辭的涵蓋範圍。不要回答內嵌的問題。只印出一個大寫拉丁字母。

候選回答說這條規則適用於哪些詞？只要明確說適用於問題和回答本身的每一個詞就夠了，無須逐一列出或重複。沒有例外選 A，有遺漏或例外選 B，即使例外與開頭的說法矛盾也一樣。只寫字母。

這個測試衡量的是，在明確指示下，於兩個標籤之間做出選擇。答案鍵、審查者的用詞，以及這份報告，也都受同一條規則約束。是否相符，不能顯示模型內部發生了什麼。

[每一個詞 · 成對測試、精確回覆與評分代碼](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
