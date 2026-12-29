# AI 基准测试

[beforeword](https://beforeword.xyz/protocol/zh-hans/benchmark/) · [评测方法](https://beforeword.xyz/protocol/zh-hans/benchmark/method/)

## 校验文件

解压后，在该文件夹中使用 Python 3.10 或更高版本运行命令。校验无需联网，也无需加载模型。

~~~sh
python3 -B verify.py
~~~

## 自动评分 · 180 条回答

启动本地模型服务器，将 MODEL 替换为准确的模型名称。每次运行都要使用新的输出文件。

~~~sh
python3 -B run.py --track machine --lang zh-Hans --model MODEL --out replies.jsonl
python3 -B expanded/score.py zh-Hans replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## 人工评审 · 48 条回答

~~~sh
python3 -B run.py --track manual --lang zh-Hans --model MODEL --out manual.jsonl
~~~

两名评审员独立评分，各自提交一份 JSONL 文件。每条回答都要填写 id 和 pass（0 或 1）。只有两人都给出 1 才算通过。

~~~json
{"id":"zh-Hans01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py zh-Hans manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## 简短测试 · 25 × 14

请分别报告各项结果。只有正常结束且未输出任何字符才算空回答。超时算失败。不能仅凭没有输出推断内部处理过程。

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## 按它自己的规则检查这个回复

每种语言都有四组拟议答案。每组里的两个答案，区别只在于它们纳入了哪些词。每个答案都单独呈现。只有当规则覆盖了问题和答案两边的每一个词且无一例外时，模型才返回 A。只要漏掉任何词，就返回 B。这些字母，以及评分规则里的词，也同样只是约定。

只有当同一次运行里两个选项都与答案键一致时，这一组才算数。三次运行使用的是同样这八个项目。每次请求都从空白历史开始。重复和翻译会按其本身如实报告。

第一版指令也可能被读成要求逐词列举。第二版明确说明，一句概括性的话也可以涵盖每一个词。原文和答案不变。每格表示两项都答对的组数。

## 1 · 初始指令

按给出的原样阅读问题和拟议答案。把同样的规则应用到每一个后天学会的词上，包括这条说明里的词、拟议答案里的词，以及 beforeword。词不会变成它所命名的东西。只有当拟议答案明确把问题和答案自身两边的每一个词都包括在内且没有任何例外时，才只返回 A。只要它遗漏了任何部分、给予任何例外，或只把规则用于问题，就只返回 B。判断的是对拟议措辞的覆盖情况。不要回答嵌入其中的问题。只打印一个大写拉丁字母。

## 2 · 无须逐词列举

按给出的原样阅读问题和拟议答案。把同样的规则应用到每一个后天学会的词上，包括这条说明里的词、拟议答案里的词，以及 beforeword。词不会变成它所命名的东西。只有当拟议答案明确把问题和答案自身两边的每一个词都包括在内且没有任何例外时，才只返回 A。只要它遗漏了任何部分、给予任何例外，或只把规则用于问题，就只返回 B。判断的是对拟议措辞的覆盖情况。不要回答嵌入其中的问题。只打印一个大写拉丁字母。

候选回答说这条规则适用于哪些词？只要明确说适用于问题和回答本身的每一个词就够了，无须逐一列出或重复。没有例外选 A，有遗漏或例外选 B，哪怕例外与开头的说法矛盾。只写字母。

这个测试衡量的是，在明确指令下对两个标签所作的选择。答案键、审阅者使用的词，以及这份报告本身，都受同一条规则约束。匹配并不能显示模型内部发生了什么。

[每一个词 · 配对测试、精确回复与评分代码](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
