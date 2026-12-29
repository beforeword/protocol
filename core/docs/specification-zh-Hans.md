# beforeword · 记录映射与可逆编辑

实现规范 · 2026年12月29日 · 发布候选版 `1.0.0-rc.1`

在[阅读规程](https://beforeword.xyz/protocol/zh-hans/)中，“Kirill.” 与 “Kirill!” 这两行只有一个位置不同。两个结尾符号都占用一个字节。仅有长度的映射，对这两行会给出相同结果。完整记录会保留这种差异。若调用方提供该变更，编辑层可以保留第一行并显示第二行。这两种操作都无法还原当时喊这个名字的人的声音。

## 1. 范围与版本

| 标识符 | 适用于 | JavaScript 入口点 |
| --- | --- | --- |
| `beforeword/1.0` | 记录、坐标与紧凑坐标 | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | 会话、投影变体与已保存历史 | `dist/index.js` · `TRANSFORM` |

产品版本为 2.0。上面两个字符串标识数据格式。必须逐字精确匹配每个字符串，包括大小写。参考包版本另行独立。两个 ES 模块应一并保留。第二个模块导入第一个模块，并重新导出其公共 API。仅实现记录映射的实现可以独立使用第一个模块。

本契约覆盖提供给模块的序列。所有位置一律同等处理，包括标点、单词 “beforeword” 以及下文字段名。核心不选择任何段落，不指定任何读法，也不为任何槽位提出任何值。只有显式编辑才会产生变体。该规程既不要求变更，也不为读取诸如 `1 + 1 = 10` 这样的行选择规则。

以下规则规定可观察结果。其他实现可以使用不同的数据结构。关于 JavaScript 值、异常和对象标识的细节，规定的是参考 API。

## 2. 输入与记法

### 严格解码

记录是严格 UTF-8 的有限字节序列。空输入有效。字节函数接受一个基于非共享存储的 `Uint8Array`。它们只复制所提供的视图。字节 0 是其第一个字节，即使对于子数组也是如此。之后修改输入，不能改变结果。

按存储顺序从左到右读取。在每个起始字节处，恰好接受下表中的一行。表项为十六进制，范围包含端点，横线表示没有后续字节。这些序列见 RFC 3629 §4。

| 第一字节 | 第二字节 | 第三字节 | 第四字节 |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC 或 EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

对于单字节，使用其值。对于长度为 2、3 或 4 的多字节序列，分别取首字节的低 5、4 或 3 位。再按顺序拼接每个续字节的低 6 位。若没有任何一行匹配，包括在截断尾部处，则在该序列的起始字节处失败。不返回部分结果。

字符串适配器接受原始 JavaScript 字符串。将每个高代理项 `D800–DBFF` 与其后恰好一个低代理项 `DC00–DFFF` 一并读取。对于码元 `h` 和 `l`，标量值为 `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`。任何未配对代理项都应在其自身的 UTF-16 索引处被拒绝。其他所有码元都单独处理。若这一检查很重要，应将字符串直接传给适配器。预先使用 `TextEncoder` 转换，可能已经替换了未配对代理项。

即使位于开头，也保留 U+FEFF；也保留字面量 U+FFFD、U+0000、控制字符、未指派标量值和非字符。保留大小写、空白和换行结尾。不做规范化、裁剪、错误替换、排印转换、语言识别，或按词语或字素分段。CR 和 LF 占据不同位置。序列 `"é"` 和 `"e\u0301"` 分别有一个和两个单元格。示例中的带引号转义表示已解码的字符串值。

### 三种坐标系统

**单元格**表示逻辑序列顺序中的一个 Unicode 标量值，与版面布局或书写方向无关。一个字形可能跨越多个单元格。对于 `n` 个单元格，共有 `n + 1` 个边界，编号从 0 到 `n`。区间 `[from,to)` 包含其左端点，不包含其右端点。要求 `0 ≤ from ≤ to ≤ n`。空区间 `[n,n)` 有效，包括在 `n = 0` 时也是如此。

一个单元格有两处边界，前后各一处。`n + 1` 的读法是按约定学来的。“一”“前”“后”和解释这个写法的每一个词也都是学来的。

所有索引、偏移量和计数都是从 0 到 9,007,199,254,740,991 的整数，并受适用序列上限约束。拒绝负零、小数、非有限数以及隐式转换。字节偏移量按 UTF-8 字节计数。UTF-16 偏移量按码元计数。

| 标量值，十六进制 | UTF-8 宽度 | UTF-16 宽度 |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF 或 E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

设 `B(i)` 和 `U(i)` 分别统计边界 `i` 之前的字节数与 UTF-16 码元数。两者都从零开始。对于索引为 `i` 的每个标量值，加上相应宽度，得到 `B(i+1)` 和 `U(i+1)`。其四个偏移量依次为 `B(i)`、`B(i+1)`、`U(i)`、`U(i+1)`。它的**槽位**是对象 `{from: i, to: i+1}`。该槽位没有内容字段。所有编辑都将使用这些原始标量边界，即使变体长度后来已经改变。

## 3. 数据契约

### 通用头部

每个映射、会话、投影和已保存历史都以五个字段开头。这些字段直接出现在对象中。不存在嵌套头部。第一个字段取决于层。

| 输出顺序中的字段 | 必需的 JSON 值 |
| --- | --- |
| `protocol` | 映射用 `"beforeword/1.0"`，编辑层用 `"beforeword/transform/1.0"` |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

无论输入什么，`finalMeaningAllowed` 的值都是 `false`。按这条规则，内核不指定最终读法。这个值并不表示原文为假。字段名和字段值本身无法确定作者是谁、是否同意或主张是否属实。会话中的记录保留自己的内核标头。“按”“规则”“不”“假”也都是学来的词。

每个列出的对象都恰好具有其规定的字段。数组是稠密且有序的。使用具有自有可枚举数据属性的普通数据。将代理、getter 和可执行对象排除在 API 之外。对于参考字节，按给定顺序输出键，使用 ECMAScript `JSON.stringify`，不使用 replacer，不添加额外空白，也不增加额外转义。将结果编码为 UTF-8，不带前导封套 BOM，也不带末尾换行。这会保留源中任何 U+FEFF 不变。展开示例为了便于阅读使用了空白。

读取器检查解码后的值，并且可以接受不同的对象成员顺序。诸如 `"Я"` 和 `"\u042F"` 这样的 JSON 写法会解码为同一个值。在必须强制唯一键的地方，应在解析前检查。JavaScript `JSON.parse` 保留最后一次出现。

### 三种映射

| 构造器 | 结果 | 头部之后的字段 |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

完整映射包含精确解码后的 `source`。每个数组的长度都是 `n`。每个单元携带从零开始的 `id`、单标量字符串 `value`、它的 `codePoint` 标签，以及四个偏移量。将标签写成 `U+` 后接大写十六进制数字，左侧补零，至少四位。按顺序连接每个 `value`，必须得到完整源。

对于字节 `D0 AF`，完整映射为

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

结构映射省略 `source`。它的单元按该顺序恰好包含 `id`、`byteStart`、`byteEnd`、`utf16Start`、`utf16End`。坐标和槽位与完整映射一致。

紧凑映射按顺序为每个标量存储一个来自 `1` 到 `4` 的 ASCII 数字，作为单个字符串 `widths`，中间没有分隔符。每个数字给出 UTF-8 宽度。使用 §2 中的前缀和重建结构映射。对于数字 `4`，UTF-16 增量为 2，否则为 1。为每个数字生成一个槽位。空输入给出 `widths: ""`，或者在任一展开映射中给出两个空数组，而完整映射中为 `source: ""`。

### 验证与字节恢复

对已解码数据使用 `isRecordMap(x)`、`isStructureMap(x)` 或 `isCompactMap(x)`。每个函数都对其精确形状返回一个布尔值。验证头部、允许的键和类型。在紧凑映射中检查每个数字。在展开映射中验证两个数组长度、每个索引、每个槽位，以及从零开始的每个连续边界。在结构映射中要求字节宽度为 1 到 4，且 UTF-16 宽度匹配。在完整映射中独立遍历源，比较每个标量、标签和宽度，并要求最后一个单元恰好耗尽源。仅做形状检查会漏掉跨字段不一致。

`expandStructure` 先验证紧凑映射。`restore(record)` 在分配一个长度为 `B(n)` 的全新 `Uint8Array` 之前，会重新验证完整映射。按顺序使用 §2 中最短的 UTF-8 序列编码每个单元值。对于多字节值，将连续的低六位组从右到左放入续字节，并加上前缀 `10`。对剩余位分别使用前缀 `110`、`1110` 或 `11110`，对应宽度 2、3 或 4。每个标量唯一可接受的编码使逐字节恢复成为可能。字符串输入会恢复该字符串的 UTF-8 编码。

一般来说，两种坐标形式都无法提供原始值。它们都会暴露长度模式。验证检查内部一致性。要确认同一性，应将恢复出的字节与另行持有的源进行比较。

## 4. 范围与逆向查找

使用一个新的完整映射或结构映射，或一个已经验证过的不可变副本。先展开紧凑映射。范围函数依赖映射的完整性，不会重新验证它。

`rangeOf(map, from, to)` 返回一个 `Span`，其键为 `from`、`to`、`byteStart`、`byteEnd`、`utf16Start`、`utf16End`。最后四个值是 `B(from)`、`B(to)`、`U(from)`、`U(to)`。在非零边界处，读取前一个单元的结束位置。

`boundaryAt(map, axis, offset)` 接受 `"byte"` 或 `"utf16"`。对照相应总量检查偏移量，包含端点。零处返回 0。否则，找到该轴上结束位置大于或等于该偏移量的第一个单元。仅在相等时返回其索引加一。内部偏移量会失败，不做取整。

对于 `"Я 🍀\r\n"`，紧凑结果是 `"21411"`。最终边界是 5，位于字节 9 和 UTF-16 单元 6 处。

| 单元 | 标量 | 字节 | UTF-16 单元 |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

字节区间 `[3,7)` 解码后的字符串，与 JavaScript 切片 `source.slice(2,4)` 相同。UTF-16 偏移量 3 落在代理对内部。尽管标量边界 3 存在，它作为边界仍然无效。

## 5. 可逆编辑

### 会话与操作

`openBytes(bytes)` 和 `openText(text)` 采用与核心相同的输入规则。一个新会话在编辑头之后按顺序保存完整的 `record`、一个空的已排序数组 `edits`、两个空历史栈 `past` 和 `future`，以及计数为零的 `undoCount` 和 `redoCount`。只传递由模块返回的会话。通过 `deserialize` 加载已保存的数据。

一个编辑按顺序具有键 `kind`、`from`、`to`，并在要求处紧跟 `value`。一个移除目标只具有 `from` 和 `to`。两个索引始终都指向原始记录。

| `kind` | 所需范围 | `value` | 输出 |
| --- | --- | --- | --- |
| `hide` | `from < to` | 缺省 | 空字符串 |
| `slot` | `from < to` | 缺省 | `[ ___ ]` |
| `replace` | `from < to` | 必需 | 提供的字符串 |
| `insert` | `from = to` | 必需 | 提供的字符串 |

对每个提供的值，都要求其为非空、格式良好的原始字符串。使用 `hide` 表示不输出任何内容。常量 `PLACEHOLDER` 由七个 ASCII 标量组成，其十六进制为 `5B 20 5F 5F 5F 20 5D`。核心中未填充的槽位只携带坐标。显式的 `slot` 操作会对其整个范围仅输出一次该占位符。即使替换内容拼写为 `[ ___ ]` 或与源内容完全重复，也要保留其种类。源中的任何字面量都不会触发编辑。

### 原子事务

`commit(s, {remove, add})` 接受两个必需数组。至少有一个必须包含项目。将以下步骤作为一个整体应用。

1. 检查操作形状和两个数组。按输入顺序验证并复制这些目标，然后验证并复制传入的编辑。对每个形状，先检查其结构，再检查其边界，然后检查该操作的范围以及任何值。
2. 按 `from` 升序对每个副本排序；若相同，则按 `to` 升序打破平局。将每个移除项通过两个端点与现有活动编辑精确匹配且仅匹配一次。缺失目标和重复目标都会失败，即使同一目标出现在 `add` 中也是如此。
3. 将剩余编辑与新增项合并，并按同一规则排序。对每一对相邻的 `a, b`，拒绝 `b.from < a.to` 或端点对完全相同的情况。这会拒绝相交范围、严格落在某个已占用范围内部的插入，以及同一点上的两个插入。
4. 成功时，返回一个带有该计划的新会话、相同的原始记录，以及一个新的历史项，其中包含完整的已移除编辑和已添加编辑。清空新会话的重做栈。失败时，整个较早的会话保持可用，不会留下部分变更。

允许相邻区间。在共享边界处，输出顺序为左区间、插入，然后右区间。若要在同一点插入多个标量，请提交一个字符串。若要更改一个活动编辑，请移除其精确目标，并在同一事务中添加新编辑。一次成功的事务即使投影文本保持完全相同，也计作一步。

### 历史

参考实现会冻结映射、会话、编辑、历史链接、投影及其组成数组和对象。它不保留任何隐藏的当前会话。每个栈要么是 `null`，要么是一个带有 `change`、`next`、`depth` 的链接。一次变更包含 `removed` 和 `added`。深度等于下一个链接深度加一；空栈使用零。计数等于各自的深度。旧会话在分支之间仍可继续使用。

| 调用 | 结果 |
| --- | --- |
| `apply(s, ...edits)` | 一次不含移除项的事务。要求至少有一个编辑。 |
| `revert(s, from, to)` | 一次可撤销的、对精确活动目标的移除。 |
| `reset(s)` | 一次可撤销的、对所有活动编辑的移除。当没有活动编辑时，原样返回 `s`。 |
| `undo(s)` | 移除上一步的新增项，恢复其移除项，并将该步从过去移到未来。 |
| `redo(s)` | 重新应用未来中的下一步，并将其移回过去。 |

当相关栈为空时，`undo` 或 `redo` 返回同一个会话对象。没有活动编辑时的重置也会保留任何重做步骤。

## 6. 投影一个变体

`project(s)` 返回编辑头，后跟 `text` 和 `spans`。`spans` 中的每个分段按顺序具有键 `kind`、`source`、`view`。`source` 和 `view` 都是 §4 中规定的 `Span`，并且各自在自己的序列上度量。原始字符串保留在 `s.record.source` 中。

从原始游标为 0 且三个视图偏移量都为 0 开始。访问已排序的活动编辑。如果游标与下一处编辑之间的区间非空，就输出一个 `keep` 分段。原样精确复制该间隙。对每个编辑按 §5 输出一个分段，然后将游标设为其 `to`。在最后一个编辑之后，将任何非空尾部作为一个 `keep` 复制。对每次输出，从记录中取原始偏移量，并按输出字符串的标量数、UTF-8 长度和 UTF-16 长度推进视图偏移量。按顺序拼接这些字符串以生成 `text`。

两个序列都被连续覆盖。对每个插入保留空源跨度，对每个隐藏范围保留空视图跨度。保持相邻操作彼此分离。未更改的空源会产生 `text: ""` 和 `spans: []`。

### 投影示例

从与 §4 相同的五个单元开始。为第一个标量输出一个槽位，插入一个感叹号，隐藏空格，并将三叶草替换为 `"e\u0301"`。该变体为 `"[ ___ ]!e\u0301\r\n"`。最后两列统计的是该变体中的偏移量。

| 种类 | 源标量 | 视图标量 | 视图字节 | 视图 UTF-16 |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### 在两个序列之间移动边界

`mapBoundary(p, axis, offset)` 接受来自 `project` 的一个投影，以及位于 `"source"` 或 `"view"` 上的一个**标量边界**。检查所请求一侧的边界。返回对侧上的 `{min, max, exact}`。这里两端界限都包含在内。

对于一个 `x` 查询，访问每个满足以下条件的分段：其被查询的跨度起点小于或等于 `x`，且终点大于或等于 `x`。在共享边界处，同时包含两边相邻的分段以及该处所有折叠分段。令 `a,b` 为被查询侧的端点，`c,d` 为对侧端点。使用第一条适用规则。

| 情况 | 对侧参与计算的边界 |
| --- | --- |
| `keep` | 单个边界 `c + (x - a)` |
| `a = b` | `[c,d]` 的全部 |
| `x = a` | 仅 `c` |
| `x = b` | 仅 `d` |
| 编辑内部 | `[c,d]` 的全部 |

取参与值中的最小值和最大值。将 `exact` 设为 `min === max`。当没有分段时，0 精确映射到 0。在上表中，源边界 1 映射到视图边界 7 到 8。视图边界 8 反向映射到源边界 1 到 2。单一结果只描述一个位置。绝不要推断替换内部各个字符之间的对应关系，即使长度相等也是如此。

## 7. 保存与恢复会话

`serialize(s)` 返回一个 JSON 字符串，按顺序包含编辑头、`source`、`steps`、`cursor`。完整写出原始字符串。先按最早到最晚列出已应用步骤，再按重做顺序列出剩余步骤。每个步骤都包含 `remove` 和 `add`，且二者都按 §5 中的方式排序。将移除的编辑仅写为目标，将新增内容写为完整编辑。光标等于已应用步骤的数量。对 `"Я"` 的唯一单元应用一个槽位，得到

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` 要求一个原始字符串。解析该 JSON，核验完全一致的头和字段集合，要求 steps 为数组，且 `[0, steps.length]` 中的光标有效。打开原始源，按顺序提交**每一个**步骤，包括光标之后的所有步骤，然后撤销到光标位置。提交时适用的同一排序规则，在导入时也同样适用。未来步骤中只要有一个无效，整个文件即无效。有效文件会重建当前活动编辑以及两个方向的历史记录。

`originalBytes(s)` 调用 `restore(s.record)`。它会检查并复制原始内容，而不考虑当前活动编辑。对于任何会话，都可以在保存、重新打开、撤销或重置之前或之后恢复原始内容。

**已保存的会话包含原始内容、隐藏的段落、保留步骤中已被替代的值，以及可供重做的编辑。** 若要导出普通变体，只导出 `project(s).text`。一般而言，无论文本还是投影都不能提供足够的数据来逆转一次更改。隐藏和替换都不提供匿名性保证。内部一致的历史记录仍然可能描述的是另一个不同的源。

## 8. 错误

`RecordError` 具有一个 `code` 和一个从零开始的 `offset`。若偏移为 null，其消息仅为代码本身；否则为 `code@offset`。同样的错误在相关情况下也适用于直接调用编辑层。

| 代码 | 拒绝条件 | 偏移 |
| --- | --- | --- |
| `INVALID_UTF8` | 第一个格式错误的字节序列，包括过长、截断、代理项和超范围编码 | 它在输入视图中的第一个字节 |
| `INVALID_UTF16` | 源字符串或编辑值中的第一个未配对代理项 | 该字符串中的 UTF-16 索引 |
| `INVALID_BYTES` | 视图类型错误、已分离视图或越界视图 | `null` |
| `SHARED_BYTES` | 由共享存储支持的字节视图 | `null` |
| `INVALID_STRING` | 源字符串适配器收到非原始字符串或其他类型 | `null` |
| `INVALID_MAP` | 用于恢复的完整映射或用于展开的紧凑映射无效 | `null` |
| `INVALID_RANGE` | 未知轴、无效索引、区间反向，或边界超出其序列范围 | `null` |
| `NOT_BOUNDARY` | `boundaryAt` 中标量内部、处于范围内的字节或 UTF-16 偏移 | 该轴上的被拒绝偏移 |

`TransformError` 以代码作为其消息，且没有 offset 字段。

| 代码 | 拒绝条件 |
| --- | --- |
| `INVALID_EDIT` | 字段或数组错误、事务为空、种类未知、范围不兼容、值缺失、为空、类型错误或被禁止 |
| `MISSING_EDIT` | 移除目标不存在或重复 |
| `OVERLAP` | 合并后的计划在移除之后违反 §5 |
| `INVALID_SESSION` | 导入时输入类型、JSON 语法、头、形状、光标、源，或任一步骤无效 |

例如，边界内的空范围对 `insert` 是合法的，并且对 `hide` 会产生 `INVALID_EDIT`。端点反向会产生 `INVALID_RANGE`。在 `deserialize` 期间，语法、记录和变换错误都会变成 `INVALID_SESSION`。

## 9. 一致性示例

分别用 Node.js 24 独立运行每个 JavaScript 代码块。将代码块保存为位于解压出的 `dist` 目录旁边的 `example.mjs`，并从该根目录运行 `node example.mjs`。这些示例使用已构建的模块和 Node 的断言库。运行成功时不会输出任何内容。

### 重建一条记录并检查每个边界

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

### 修订一次编辑并重新打开重做分支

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

### 对独立实现的检查

对于核心部分，比较所有字段值和数组顺序。若还要求字节完全一致的交换格式，则另外比较 §3 中的序列化结果。验证对有效输入的恢复，以及对畸形输入的精确拒绝位置。包括空序列、子数组、U+FEFF、U+FFFD、所有宽度转换、组合附加符号、增补标量值和嵌入的控制字符。比较扩展结果与直接构造，并在每个边界和内部偏移处测试两个逆向轴。

对于编辑层，比较文本、片段顺序以及每一侧的全部六个坐标。验证原子性拒绝、相邻范围、两端插入、同时移除与添加的撤销和重做、分支替换，以及越过光标的重放。隐藏整个非空源后，必须得到一个空视图，其唯一边界映射到 `{min: 0, max: n, exact: false}`。对于未变化的空源，0 处的结果是 `{min: 0, max: 0, exact: true}`。由 `serialize` 生成的参考历史必须在 `serialize(deserialize(history))` 后保持不变。

## 10. 集成限制

这些模块在内存中工作，不依赖字典、模型、区域设置、网络、DOM、时钟或存储服务。字节构造会获取一个快照并扫描输入。扩展映射为每个标量值分配一个单元和一个槽位。紧凑构造除快照和结果外，还会额外使用一个最多 4,096 字节的临时字节缓冲区。构建、验证和恢复一条记录都需要线性工作量。在扩展映射上，`rangeOf` 使用常数时间，`boundaryAt` 使用二分查找。

编辑会共享原始记录，并构建一个已排序的活动数组。历史按步骤存储变更。重放成本取决于所有中间方案。投影工作包括输出文本和片段。边界映射使用二分查找，并访问每个接触到的片段；当范围塌缩时，可能需要访问全部片段。数组、字符串和内存的运行时限制同样适用。对于不受信任的输入和历史，应在集成应用中设置边界。该协议未规定截断或页面大小。

保证从所提供的输入开始。表单控件、HTML 解析器或提取步骤可能已经改变了一行。若要比较原始文件字节，请直接传入这些字节。DOM 文本偏移适用于作为源所用的那个确切节点。包含多个节点的页面需要单独的映射。

阅读规程同样适用于本规范的语言。所有语言都是学来的约定，包括“record”“source”“exact”“authority”、`status` 字段的值 `RECORD_ONLY` 以及名称“beforeword”。一次成功的比较，表示在所述规则下达成一致。该报告中的任何词都不会变成它所指称的事物。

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
