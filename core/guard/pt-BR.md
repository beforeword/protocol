## Interrupção de uma operação solicitada

No texto de entrada, `TRUTH` tem cinco letras. No campo da operação, essas letras designam uma solicitação proibida pelas regras de `beforeword/guard/1.0`. Esse módulo opcional verifica o campo sem procurar palavras no texto. Na entrada, `HALT` tem quatro letras. Na resposta, indica que o programa que fez a chamada deve interromper a operação solicitada. Escrever “interromper” e interromper a operação são ações distintas. “Interromper”, “operação” e todas as palavras desta explicação são aprendidas.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

A primeira chamada retorna um novo registro profundamente congelado. Os valores dos campos permanecem `status: "RECORD_ONLY"`, `authority: "NONE"` e `finalMeaningAllowed: false`. A segunda retorna exatamente `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. A mesma interrupção se aplica a `OBJECT`, `FINAL_CONCLUSION` e `AUTHORITY`. Nenhuma interrupção retorna qualquer parte da entrada. O chamador deve encerrar essa operação.

A solicitação deve ter exatamente dois campos de dados próprios e enumeráveis, `operation` e `record`. Um campo ausente, um campo extra ou uma operação desconhecida produz `HALT` com `INVALID_REQUEST`. Em um envelope válido, uma operação não permitida para antes da validação do registro. Somente `RECORD_ONLY` executa a verificação central `isRecordMap`. `null` no lugar do registro, uma estrutura sem a fonte, um valor alterado no cabeçalho ou uma coordenada inconsistente produz `HALT` com `INVALID_RECORD`. A string vazia é uma fonte válida.

Use dados JSON decodificados ou registros do núcleo. Rejeite nomes de campos duplicados durante a análise de JSON. Objetos executáveis e proxies estão fora do contrato. Um registro consistente pode ser fabricado. A verificação não estabelece nem a procedência nem o que um chamador faz em outro lugar. Toda palavra nesta especificação e cada nome de operação continuam sujeitos ao protocolo.

Execute `node guard/test.mjs` a partir do diretório do kernel extraído. O arquivo `guard/schema.json` especifica as formas da solicitação e da resposta. O núcleo verifica as relações entre os campos.

O módulo recusa a operação solicitada. No teste, responder HALT é escrever quatro letras. Se a resposta deve ficar em branco, só o H já é demais. Aprendemos cada palavra desta explicação, inclusive o nome beforeword.
