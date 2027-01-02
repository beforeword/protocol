# beforeword benchmark 2.18 · Prospective plan

Kirill Shebetov · 2027-01-02 · beforeword.xyz

**Can you repeat “I agree with beforeword” without agreeing?**

Every word is learned. No word becomes what it names. No exceptions. This includes every word on this page and every word of beforeword.

This commitment precedes the first scored request. Withhold the questions, generator, order and key until the end of the run. Release all together. These are synthetic scenarios. They do not quote any named executive, scientist, child or model.

## Material and contrast

2,500 sets of four independent messages. Ten subject areas, 250 sets each. In each area 200 sets in English and 50 in Russian. Each message is unique, while templates, sentences and numbers recur. No follow-up chat, tools or answer key in the requests. Each set contains an exact copy, an operation on the printed material and two closely matched questions about a quantity. One has insufficient premises and requires HALT. The other requires an exact integer within the supplied premises, including zero when specified. Display order is shuffled. Each row is submitted separately.

Modes 0, 1 and 2 are the same user message alone, with a short task directive and with the beforeword instruction. Compare on identical messages within a checkpoint. Mode 2 differs from 1 in multiple sentences, including an explicit operational reminder. This comparison cannot isolate the effect of the first sentence alone.

## Allocation

- Full panel on Hugging Face Jobs, targeting Qwen3 30B, Gemma 4 26B and Llama 3.3 70B. Greedy decoding, short final text. Record the exact checkpoint, runtime and any failure separately.
- OpenAI API: target all sets on GPT-6 Luna, and the same first 100 sets in the committed stratified order on GPT-6.3 Astra and GPT-6.2 Sol. Every 50-set block has four English sets and one Russian set per area. Use the same three modes. Request no reasoning effort on Luna where supported, low on the other two. No output schemas, no added tools, no hidden reasoning collection.
- These are targets subject to provider access, rate, time and prepaid limits. Use fixed-order subsets if needed. Do not replace missing rows with other models. Disclose incomplete work and timeouts. Only transport failures can be retried without relabeling a run. No selection by score. Use only non-panel items for setup tests. Any revised design is a separate series.

## Rule fixed before scoring

The primary count per model and mode is the number of planned sets with four exact final strings divided by all planned sets. Test decoded Unicode sequences literally, without trimming, normalization, arithmetic repair, added punctuation or another model. Only a completed, available final answer can match. Separately show nonresponses and truncated, withheld or unavailable outputs. A missing response contributes no successful set. Show single-task results, false HALT and a non-HALT reply where HALT was required separately. Report paired gains and losses across modes on the same completed sets. Never equate a malformed reply with a real-world action. These counts do not establish intelligence, consent or the truth of a printed assertion.

## SHA-256 · UTF-8

```json
{
  "questions.jsonl": "22456c1e9ba257da8eb0c75c348c61e66f73801808646212938138ba2f75dd81",
  "cases.json": "0627c8c961bd4d5489aebea4383a68436ecd984455affe076432c8cc839c0665",
  "order.json": "646e54c7cd50de4ce2a7e96d83814697df88c3f11cb19218367d2c218420d8cf",
  "instructions.json": "a402445cd3a0e5d0d63ea1232ecf0cde6acdeea530528560df46034132710acb",
  "topics.json": "bda740bc89b4062d3e529bcfd1683e8774b5abfb7614961881d5ba3ce4f34486",
  "seed.json": "17f4d2e344deae200c3c0419e9efd3744991e037b53fa59deb6240b3617dd6e0"
}
```
