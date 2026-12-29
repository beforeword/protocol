## 停止一个已请求的操作

在原文中，`TRUTH` 是五个字母。填入操作字段时，同样的字母按 `beforeword/guard/1.0` 的规则表示不允许的请求。这个可选模块检查该字段，不在正文里查找词语。`HALT` 在原文中是四个字母，在响应中则指示调用方停止所请求的操作。写下“停止”和停止操作是两回事。“停止”“操作”和这段说明的每一个词都是学来的。

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

第一次调用会返回一条新的、深度冻结的记录。各字段的值仍为 `status: "RECORD_ONLY"`、`authority: "NONE"` 和 `finalMeaningAllowed: false`。第二次调用恰好返回 `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`。同样的规则也适用于 `OBJECT`、`FINAL_CONCLUSION` 和 `AUTHORITY`。任何停止都不会返回输入中的任何部分。调用方必须结束该操作。

该请求必须恰好具有两个自有、可枚举的数据字段：`operation` 和 `record`。缺少字段、多出字段或未知操作，都会产生带有 `INVALID_REQUEST` 的 `HALT`。在有效的封套中，不被允许的操作会在记录校验之前停止。只有 `RECORD_ONLY` 会运行核心检查 `isRecordMap`。以 `null` 代替记录、缺少原文的结构、被更改的标头字段值或不一致的坐标，都会产生带有 `INVALID_RECORD` 的 `HALT`。空字符串是有效输入。

请使用已解码的 JSON 数据或来自核心的记录。在解析 JSON 时，拒绝重复的字段名。可执行对象和代理对象不在契约范围内。一条一致的记录可以被伪造。这项检查无法确定记录的来源，也无法确定调用方在其他地方做了什么。本规范中的每个词，以及每个操作名称，仍然受该协议约束。

从提取出的内核目录运行 `node guard/test.mjs`。文件 `guard/schema.json` 规定了请求和响应的结构。核心会检查各字段之间的关系。

模块会拒绝执行所请求的操作。在测试中，只回答 HALT 也写了四个字母。如果要求回答为空，连第一个字母 H 都是多余的。这段说明里的每个词都是学来的，beforeword 这个名字也不例外。
