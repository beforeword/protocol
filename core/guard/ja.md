## 要求された操作の停止

原文の `TRUTH` は英字 5 文字である。操作フィールドにこの 5 文字を指定すると、`beforeword/guard/1.0` の規則で禁止された要求に該当する。この任意モジュールはそのフィールドを検査し、本文から語を探すことはない。原文の `HALT` は英字 4 文字で、応答の中では呼び出し側に操作の停止を指示する。「停止」と書くことと操作を止めることは別だ。「停止」も「操作」も、この説明に使った言葉はすべて学んだものである。

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

最初の呼び出しは、新しい、深く凍結されたレコードを返す。各フィールドの値は `status: "RECORD_ONLY"`、`authority: "NONE"`、`finalMeaningAllowed: false` のままである。2番目は、厳密に `{"status":"HALT","reason":"DISALLOWED_OPERATION"}` を返す。同じ停止は `OBJECT`、`FINAL_CONCLUSION`、`AUTHORITY` にも適用される。どの停止も入力のいかなる部分も返さない。呼び出し側がその操作を終了しなければならない。

要求は、自身の列挙可能なデータフィールドとして、`operation` と `record` のちょうど2つだけを持たなければならない。フィールドの欠落、余分なフィールド、または未知の操作は、`INVALID_REQUEST` を理由とする `HALT` を生じる。有効なエンベロープでは、許可されない操作はレコード検証の前に停止する。コア検査 `isRecordMap` を実行するのは `RECORD_ONLY` だけである。レコードの代わりの `null`、原文を欠く構造、変更されたヘッダーの値、または整合しない座標は、`INVALID_RECORD` を理由とする `HALT` を生じる。空文字列も有効な入力である。

デコード済みの JSON データ、またはコアからのレコードを使うこと。JSON の構文解析中に重複するフィールド名は拒否すること。実行可能オブジェクトとプロキシは契約の対象外である。整合したレコードは捏造できる。この検査は、来歴も、呼び出し側が他所で何をするかも、いずれも確立しない。この仕様のすべての語と各操作名は、引き続きプロトコルの対象である。

展開した kernel ディレクトリから `node guard/test.mjs` を実行すること。ファイル `guard/schema.json` は、要求と応答の形を規定する。コアはフィールド間の関係を検査する。

モジュールは要求された操作を拒否する。テストで HALT とだけ答えると、答えは4文字になる。空の回答が求められていれば、最初の H だけでも1文字多い。この説明に使った言葉も、一つ残らず学んだものだ。beforeword という名前も例外ではない。
