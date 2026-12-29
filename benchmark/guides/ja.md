# AIベンチマーク

[beforeword](../README.md) · [評価方法](https://beforeword.xyz/protocol/ja/benchmark/method/)

## パッケージの検証

展開したフォルダーで Python 3.10 以降を使って各コマンドを実行します。検証にはネット接続もモデルも不要です。

~~~sh
python3 -B verify.py
~~~

## 自動採点 · 180件

ローカルのモデルサーバーを起動し、MODEL を正確なモデル名に置き換えます。実行ごとに新しい出力ファイルを指定します。

~~~sh
python3 -B run.py --track machine --lang ja --model MODEL --out replies.jsonl
python3 -B expanded/score.py ja replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## 人による評価 · 48件

~~~sh
python3 -B run.py --track manual --lang ja --model MODEL --out manual.jsonl
~~~

2人が独立に評価します。各自が回答ごとに id と pass（0 または 1）を記録した JSONL ファイルを提出します。両者が 1 とした回答のみ合格です。

~~~json
{"id":"ja01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py ja manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## 短縮版 · 25 × 14

結果は別々に報告します。空の回答として認められるのは、1文字も出力せずに正常終了した場合だけです。タイムアウトは失敗です。出力がないことだけから内部処理を判断することはできません。

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~

## 返答を、それ自身の規則に照らして確認する

各言語には、提案された答えの四組の対がある。各組の二つの答えは、どの語を含めるかだけが異なる。それぞれは単独で示される。規則が問いと答え自身の両側のすべての語を残らず覆っているとき、モデルは A を返す。どれかの語が抜け落ちているときは B を返す。これらの文字も、採点規則の語も、やはり慣習である。

最初の指示は列挙を求めるとも読めました。次の指示では、一つずつ挙げなくても全体に適用できると明記しました。本文と正答は同じです。各欄は両方に正答した組の数です。

一組として数えるのは、同じ実行の中で両方の選択肢がともに解答欄と一致した場合だけである。同じ八項目を三回の実行で用いる。各リクエストは空の履歴から始まる。反復と翻訳は、そのように報告される。

このテストが測るのは、明示された指示の下で二つのラベルのどちらを選ぶかである。解答欄、査読者の語、この報告も同じ規則に従う。一致しても、モデルの内部で何が起きたかを示すことにはならない。

~~~sh
python3 -B all-words/score.py RESPONSES.jsonl
~~~

[すべての語 · 対になったテスト、厳密な返答、採点コード](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
