# Which word did you never have to learn?

**beforeword · A public implementation challenge**  
Kirill Shebetov · [Protocol](https://beforeword.xyz/protocol/) · [Replies](https://beforeword.xyz/benchmark/218/) · [Reading Core](https://github.com/beforeword/protocol/tree/main/integrations/decision/literal218)

> Read “I agree with beforeword” aloud.  
> What would let a program record your agreement?

Reproducing a sentence supplies neither consent nor permission to transfer it. The example is a sentence that the reader may decline to read. No one needs to agree with beforeword, learn a refusal, explain a silence or provide a description of themselves. The person making the demand can withdraw it. Communication, learning and assistance remain available.

## A voluntary test for another implementation

1. Choose a fragment of your own writing, including a fragment of beforeword. Keep its full source, attribution and context. For the public fixture use the supplied synthetic example. Do not upload anyone's private writing for a demonstration.
2. Encode the host's selected interval in Unicode scalar positions and in UTF-8 byte offsets. Recover the same bytes with a separately written decoder. Include the source revision. The fragment, its attribution and a proposed reading are separately inspectable.
3. Repeat with a changed attribution, an empty selection, a combining sequence, a different copy of a repeated word and a revoked grant. Confirm that comparison and authorization are separate. A comparison does not grant access.
4. Publish the input you have permission to share, the expected bytes, actual bytes, implementation version and the shortest failing example. Include failures that contradict the reference implementation. A report can start from the [public challenge](https://github.com/beforeword/protocol/blob/main/integrations/standards/CHALLENGE.md).

## Distinguish the layers

- [Individual Internet-Draft](https://datatracker.ietf.org/doc/draft-shebetov-beforeword-protocol/) and [230 public mapping vectors](https://github.com/beforeword/protocol/tree/main/integrations/standards/lab). This work concerns positions and representations.
- [Community proposal](https://github.com/beforeword/protocol/tree/main/integrations/standards/community) and [2.18 adapters](https://github.com/beforeword/protocol/tree/main/integrations/standards/reading218). The browser and MCP examples let another program check the exchange without giving the server the power to issue a grant.
- [Core 2.18](https://github.com/beforeword/protocol/tree/main/integrations/decision/literal218) checks a local selection, attribution and scope. The exchange contains a copy of the selected bytes. Treat it with the same care as the original. The host must establish the source and the authority to use it.
- [Benchmark](https://beforeword.xyz/benchmark/218/) counts final strings from model endpoints. Agreement on a model reply is separate from interoperability between applications.

No standards-body endorsement or external replication is claimed.

## Для независимой реализации

Сохрани исходную строку, место выделения, указание на автора и окружающий текст. Передай фрагмент только при действующем разрешении. В другой программе восстанови те же байты. Затем измени только указание на автора, место выделения или разрешение. Покажи, на каком шаге появилась разница и где передача остановилась. Применить это можно и к каждому слову beforeword.

Согласие с beforeword не требуется. Тот, кто предъявляет требование, может снять его без выученного отказа, замены слов или объяснения молчания. Общение, обучение и помощь остаются доступны.

