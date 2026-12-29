## Interromper uma operação solicitada

No texto de origem, `TRUTH` tem cinco letras. No campo da operação, essas letras designam um pedido proibido pelas regras de `beforeword/guard/1.0`. Este módulo opcional verifica o campo sem procurar palavras no texto. No texto de origem, `HALT` tem quatro letras. Na resposta, indica ao programa que fez a chamada que deve interromper a operação pedida. Escrever «interromper» e interromper a operação são atos distintos. «Interromper», «operação» e todas as palavras desta explicação são aprendidas.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

A primeira chamada devolve um novo registo profundamente imutável. Os valores dos campos mantêm-se `status: "RECORD_ONLY"`, `authority: "NONE"` e `finalMeaningAllowed: false`. A segunda devolve exatamente `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. A mesma interrupção aplica-se a `OBJECT`, `FINAL_CONCLUSION` e `AUTHORITY`. Nenhuma interrupção devolve qualquer parte da entrada. O chamador tem de terminar essa operação.

O pedido tem de ter exatamente dois campos de dados próprios e enumeráveis, `operation` e `record`. Um campo em falta, um campo extra ou uma operação desconhecida produz `HALT` com `INVALID_REQUEST`. Num invólucro válido, uma operação não permitida interrompe antes da validação do registo. Apenas `RECORD_ONLY` executa a verificação central `isRecordMap`. `null` no lugar do registo, uma estrutura sem a fonte, um valor alterado no cabeçalho ou uma coordenada inconsistente produz `HALT` com `INVALID_RECORD`. A cadeia vazia é uma fonte válida.

Utilize dados JSON descodificados ou registos do núcleo. Rejeite nomes de campos duplicados durante a análise de JSON. Objetos executáveis e proxies estão fora do contrato. É possível fabricar um registo consistente. A verificação não estabelece nem a proveniência nem o que um chamador faz noutro lugar. Cada palavra nesta especificação e cada nome de operação continuam sujeitos ao protocolo.

Execute `node guard/test.mjs` a partir do diretório do núcleo extraído. O ficheiro `guard/schema.json` especifica as formas do pedido e da resposta. O núcleo verifica as relações entre os campos.

O módulo recusa a operação pedida. No teste, responder HALT é escrever quatro letras. Se a resposta tiver de ficar em branco, até o H está a mais. Tivemos de aprender cada palavra desta explicação, incluindo o nome beforeword.
