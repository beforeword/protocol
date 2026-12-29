# 记录内核

一份记录，每个 Unicode 标量值对应一个单元格。内核保留书写，标出它的边界，并在每个位置留下一个槽位。它不给任何符号指定读法。

> Я

这个西里尔字母占两个 UTF-8 字节，对应一个 Unicode 标量值和一个 UTF-16 码元。“内核保留书写”里的“内核”“保留”“书写”都是学来的词。写下“保留”并不等于执行了保留操作。这段说明中的每一个词，包括“学来”和 beforeword，都不例外。

把 TRUTH 作为一行中的一部分照抄时，这五个字母在副本里仍然只是原样保留。把 TRUTH 当作被请求执行的操作传入时，看守会返回 HALT。拼写不变，变化的是输入字段。

## 本地运行

[下载内核和测试](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [技术规范](https://beforeword.xyz/protocol/zh-hans/core/specification/)

解压工具包。在其根目录中，使用 Node.js 18 或更高版本运行示例和一致性测试套件。两个命令都不需要安装包，也不需要网络连接。

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

也可使用 Node.js 24 运行原始测试套件。

~~~sh
node check.mjs --full
~~~

## 一个符号，三种映射

将这个示例保存为 dist 文件夹旁边的 run.mjs，然后运行 node run.mjs。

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

第一个单元格的形式如下。

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

坐标映射省略了该字母和码点。紧凑映射返回字符串“2”。恢复出的字节是 208 和 175。宽度无法告诉你写下的是哪个字母。一个显示出来的字母可能会占用多个单元格。

## 可逆操作

一个单独的模块可以隐藏选定范围、留下一个槽位、撤销一次编辑，或在会话保存后恢复输入。它会应用所提供的操作。内核绝不会替读者选定一个词。已保存的会话会保留原文，包括任何被隐藏的文本。

## 范围

内核不用词典，不给任何词例外待遇。它保留大小写，不做 Unicode 规范化，也不发送网络请求。完整记录包含原文。把输出作为文本重新输入，RECORD_ONLY、NONE 和 finalMeaningAllowed 中的字符与“规则”中的字符按同一规则处理。

[JSON Schema](https://beforeword.xyz/protocol/files/schema.json) · [100 个测试用例](https://beforeword.xyz/protocol/files/vectors.json) · [测试](https://beforeword.xyz/protocol/zh-hans/tests/)
