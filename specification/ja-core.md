# 記録カーネル

1つの記録につき、各Unicodeスカラー値に1つのセル。カーネルは書かれたものを保持し、その境界を示し、各位置にスロットを残す。どの記号にも読みを割り当てない。

> Я

このキリル文字は UTF-8 で 2 バイト、Unicode のスカラー値で 1 個、UTF-16 で 1 コードユニットに当たる。「カーネルは書かれたものを保持し」の「は」も「を」も「保持」も、習い覚えた言葉だ。「保持」と書くだけで保持の操作を実行したことにはならない。この説明のどの言葉も、beforeword も例外ではない。

TRUTH を行の一部として書き写せば、その五文字は写しの中にそのまま残る。TRUTH を要求された操作として渡すと、ガードは HALT を返す。綴りは同じままだ。変わるのは入力欄である。

## ローカルで実行

[カーネルとテストをダウンロード](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [技術仕様](https://beforeword.xyz/protocol/ja/core/specification/)

キットを展開する。ルートから、例と適合性スイートをNode.js 18以降で実行する。どちらのコマンドにも、パッケージのインストールやネットワーク接続は不要である。

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

元のテストスイートも実行するには、Node.js 24を使う。

~~~sh
node check.mjs --full
~~~

## 1つの記号、3つのマップ

この例をdistフォルダーの横にrun.mjsとして保存し、node run.mjsを実行する。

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

最初のセルは次の形になる。

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

座標マップは文字とコードポイントを省く。コンパクトマップは文字列「2」を返す。復元されたバイトは208と175である。幅から、どの文字が書かれたかを知ることはできない。表示された1文字が複数のセルを使うこともある。

## 可逆な操作

別モジュールは、選択した範囲を隠し、スロットを残し、編集を取り消し、あるいはセッション保存後に内容を復元できる。それは与えられた操作を適用する。カーネルが読者のために語を選ぶことは決してない。保存されたセッションには、隠されたテキストを含め、元の内容が保持される。

## 範囲

カーネルは辞書を使わず、特定の語を例外扱いしない。大文字と小文字を区別したまま、Unicode 正規化もネットワーク通信も行わない。完全なレコードには原文が含まれる。出力を文字列として再入力すると、RECORD_ONLY、NONE、finalMeaningAllowed の各文字も「規則」の各文字と同じ手順で処理される。

[JSON Schema](https://beforeword.xyz/protocol/files/schema.json) · [100件のテストケース](https://beforeword.xyz/protocol/files/vectors.json) · [テスト](https://beforeword.xyz/protocol/ja/tests/)
