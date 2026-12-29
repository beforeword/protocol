# beforeword · Mapas de registros e edições reversíveis

Especificação de implementação · 29 de dezembro de 2026 · Candidata a lançamento `1.0.0-rc.1`

No [Protocolo de Leitura](https://beforeword.xyz/protocol/pt-br/), as linhas “Kirill.” e “Kirill!” diferem em uma posição. Ambos os sinais finais ocupam um byte. Um mapa apenas de comprimentos produz o mesmo resultado para ambas as linhas. Um registro completo preserva a diferença. A camada de edição pode reter a primeira linha e mostrar a segunda se o chamador fornecer essa alteração. Nenhuma das operações fornece a voz da pessoa que chamou o nome.

## 1. Escopo e versões

| Identificador | Aplica-se a | Ponto de entrada JavaScript |
| --- | --- | --- |
| `beforeword/1.0` | Registro, coordenadas e coordenadas compactas | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Sessão, variante projetada e histórico salvo | `dist/index.js` · `TRANSFORM` |

A versão do produto é 2.0. As duas cadeias de caracteres acima identificam formatos de dados. Faça a correspondência exata de cada cadeia, incluindo maiúsculas e minúsculas. A versão do pacote de referência é separada. Mantenha ambos os módulos ES juntos. O segundo importa o primeiro e reexporta sua API pública. Uma implementação apenas de mapas de registros pode usar o primeiro módulo de forma independente.

O contrato cobre a sequência fornecida ao módulo. Todas as posições recebem o mesmo tratamento, incluindo pontuação, a palavra “beforeword” e os nomes de campo abaixo. O núcleo não escolhe passagem alguma, não atribui leitura alguma e não propõe valor algum para um slot. Apenas edições explícitas produzem uma variante. O protocolo não exige uma alteração nem seleciona uma regra para ler uma linha como `1 + 1 = 10`.

As regras a seguir especificam resultados observáveis. Outra implementação pode usar estruturas de dados diferentes. Detalhes sobre valores JavaScript, exceções e identidade de objeto especificam a API de referência.

## 2. Entrada e notação

### Decodificação estrita

Um registro é uma sequência finita de bytes em UTF-8 estrito. A entrada vazia é válida. As funções de bytes aceitam um `Uint8Array` sobre armazenamento não compartilhado. Elas copiam apenas a visualização fornecida. O byte 0 é seu primeiro byte, mesmo para um subarray. Modificar a entrada depois não pode alterar um resultado.

Leia da esquerda para a direita na ordem de armazenamento. Em cada byte inicial, aceite exatamente uma linha desta tabela. As entradas são hexadecimais, os intervalos são inclusivos, e um travessão significa nenhum byte adicional. Estas são as sequências da RFC 3629 §4.

| Primeiro | Segundo | Terceiro | Quarto |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC ou EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

Para um único byte, use seu valor. Para uma sequência multibyte de comprimento 2, 3 ou 4, tome respectivamente os 5, 4 ou 3 bits baixos do primeiro byte. Acrescente os 6 bits baixos de cada byte de continuação em ordem. Se nenhuma linha corresponder, inclusive em uma cauda truncada, falhe no primeiro byte dessa sequência. Não retorne resultado parcial.

Os adaptadores de string aceitam uma string primitiva JavaScript. Leia cada substituto alto `D800–DBFF` com exatamente um substituto baixo `DC00–DFFF` imediatamente seguinte. Para as unidades de código `h` e `l`, o escalar é `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Rejeite qualquer substituto desemparelhado em seu próprio índice UTF-16. Todas as demais unidades permanecem sozinhas. Passe uma string diretamente ao adaptador quando essa verificação importar. Uma conversão preliminar com `TextEncoder` já pode ter substituído um substituto desemparelhado.

Preserve U+FEFF mesmo no início, um U+FFFD literal, U+0000, controles, escalares não atribuídos e não caracteres. Preserve maiúsculas e minúsculas, espaçamento e finais de linha. Não faça normalização, remoção de espaços nas extremidades, substituição de erro, conversão tipográfica, identificação de idioma nem segmentação em palavras ou grafemas. CR e LF ocupam posições separadas. As sequências `"é"` e `"e\u0301"` têm uma e duas células, respectivamente. Escapes entre aspas nos exemplos denotam valores de string já decodificados.

### Três sistemas de coordenadas

Uma **célula** representa um valor escalar Unicode na ordem lógica da sequência, independentemente de leiaute ou direção de escrita. Um glifo pode abranger várias células. Para `n` células há `n + 1` fronteiras numeradas de 0 a `n`. Um intervalo `[from,to)` inclui sua extremidade esquerda e exclui sua extremidade direita. Exija `0 ≤ from ≤ to ≤ n`. O intervalo vazio `[n,n)` é válido, inclusive quando `n = 0`.

Uma célula tem dois limites, um antes e outro depois. Aprendemos a ler `n + 1` por convenção. Também aprendemos “um”, “antes”, “depois” e todas as palavras que explicam a notação.

Todos os índices, deslocamentos e contagens são inteiros de 0 a 9,007,199,254,740,991, sujeitos ao limite aplicável da sequência. Rejeite zero negativo, frações, números não finitos e conversões implícitas. Deslocamentos de bytes contam bytes UTF-8. Deslocamentos UTF-16 contam unidades de código.

| Escalar, hexadecimal | Largura UTF-8 | Largura UTF-16 |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF ou E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Sejam `B(i)` e `U(i)` as contagens de bytes e de unidades UTF-16 antes da fronteira `i`. Ambos começam em zero. Para cada escalar no índice `i`, some as larguras correspondentes para obter `B(i+1)` e `U(i+1)`. Seus quatro deslocamentos, em ordem, são `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. Seu **espaço** é o objeto `{from: i, to: i+1}`. O espaço não tem campo de conteúdo. Todas as edições usarão essas fronteiras escalares originais, mesmo depois que a variante tiver mudado de comprimento.

## 3. Contrato de dados

### Cabeçalho comum

Cada mapa, sessão, projeção e histórico salvo começa com cinco campos. Os campos aparecem diretamente no objeto. Não há cabeçalho aninhado. O primeiro campo depende da camada.

| Campo na ordem de saída | Valor JSON obrigatório |
| --- | --- |
| `protocol` | `"beforeword/1.0"` para mapas ou `"beforeword/transform/1.0"` para a camada de edição |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

O campo `finalMeaningAllowed` recebe o valor `false` para qualquer entrada. Por essa regra, não se atribui uma leitura definitiva. Esse valor não declara que o texto é falso. Os nomes e valores dos campos não comprovam autoria, consentimento ou veracidade de uma afirmação. O registro mantém seu próprio cabeçalho do núcleo dentro da sessão. “Por”, “regra”, “não” e “falso” também são palavras aprendidas.

Todo objeto listado tem exatamente os campos especificados. Arrays são densos e ordenados. Use dados comuns com propriedades de dados próprias enumeráveis. Mantenha proxies, getters e objetos executáveis fora da API. Para bytes de referência, emita as chaves na ordem dada usando ECMAScript `JSON.stringify` sem replacer, espaços em branco extras nem escapes adicionais. Codifique o resultado em UTF-8 sem BOM inicial de envelope nem nova linha final. Isso preserva qualquer U+FEFF dentro da fonte. Exemplos expandidos usam espaços em branco para legibilidade.

Leitores verificam valores decodificados e podem aceitar uma ordem diferente dos membros do objeto. Grafias JSON como `"Я"` e `"\u042F"` decodificam para o mesmo valor. Quando for necessário impor unicidade de chaves, verifique-as antes da análise. JavaScript `JSON.parse` mantém a última ocorrência.

### Três mapas

| Construtor | Resultado | Campos após o cabeçalho |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

O mapa completo contém o `source` decodificado exato. Cada array tem comprimento `n`. Cada célula carrega o `id` com base zero, a string de escalar único `value`, seu rótulo `codePoint` e os quatro deslocamentos. Escreva o rótulo como `U+` seguido de dígitos hexadecimais em maiúsculas, preenchido à esquerda com zeros até um mínimo de quatro dígitos. A concatenação de cada `value` em ordem deve produzir a fonte inteira.

Para bytes `D0 AF`, o mapa completo é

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

O mapa de estrutura omite `source`. Suas células contêm exatamente `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` nessa ordem. Coordenadas e slots correspondem ao mapa completo.

O mapa compacto armazena um dígito ASCII de `1` até `4` por escalar, em ordem, como uma única string `widths` sem separadores. Cada dígito fornece a largura em UTF-8. Reconstrua o mapa de estrutura usando as somas prefixadas em §2. O incremento em UTF-16 é 2 para o dígito `4` e 1 caso contrário. Gere uma posição para cada dígito. Entrada vazia produz `widths: ""`, ou dois arrays vazios em qualquer mapa expandido, com `source: ""` no mapa completo.

### Validação e recuperação de bytes

Use `isRecordMap(x)`, `isStructureMap(x)` ou `isCompactMap(x)` em dados decodificados. Cada um retorna um boolean para aquela forma exata. Valide o cabeçalho, as chaves permitidas e os tipos. Em um mapa compacto, inspecione cada dígito. Em mapas expandidos, verifique ambos os comprimentos de array, cada índice, cada posição e cada limite consecutivo a partir de zero. Em um mapa de estrutura, exija larguras em bytes de 1 a 4 e a largura UTF-16 correspondente. Em um mapa completo, percorra a fonte de modo independente, compare cada escalar, rótulo e largura, e exija que a última célula esgote a fonte. Uma verificação apenas da forma não detecta inconsistências entre campos.

`expandStructure` valida primeiro o mapa compacto. `restore(record)` revalida o mapa completo antes de alocar um novo `Uint8Array` de comprimento `B(n)`. Codifique o valor de cada célula em ordem usando a sequência UTF-8 mais curta da §2. Para um valor multibyte, coloque grupos sucessivos dos seis bits menos significativos em bytes de continuação da direita para a esquerda com o prefixo `10`. Prefixe os bits restantes com `110`, `1110` ou `11110` para larguras 2, 3 ou 4. A codificação única aceita de cada escalar torna possível a recuperação byte a byte. Uma entrada string recupera a codificação UTF-8 dessa string.

Nenhuma das formas de coordenadas pode fornecer os valores originais em geral. Ambas expõem padrões de comprimento. A validação verifica a consistência interna. Confirme a identidade com uma fonte mantida separadamente comparando os bytes recuperados com essa fonte.

## 4. Intervalos e buscas inversas

Use um mapa completo ou de estrutura novo, ou uma cópia imutável já validada. Expanda primeiro um mapa compacto. Funções de intervalo dependem da integridade do mapa e não o revalidam.

`rangeOf(map, from, to)` retorna um `Span` com chaves `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. Os últimos quatro valores são `B(from)`, `B(to)`, `U(from)`, `U(to)`. Em um limite diferente de zero, leia o fim da célula anterior.

`boundaryAt(map, axis, offset)` recebe `"byte"` ou `"utf16"`. Verifique o deslocamento em relação ao total correspondente, inclusive. Retorne 0 em zero. Caso contrário, encontre a primeira célula cujo fim nesse eixo seja maior que ou igual ao deslocamento. Retorne seu índice mais um apenas em caso de igualdade. Um deslocamento interno falha sem arredondamento.

Para `"Я 🍀\r\n"`, o resultado compacto é `"21411"`. O limite final é 5, no byte 9 e na unidade UTF-16 6.

| Célula | Escalar | Bytes | Unidades UTF-16 |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

O intervalo de bytes `[3,7)` decodifica para a mesma string que o slice de JavaScript `source.slice(2,4)`. O deslocamento UTF-16 3 cai dentro do par substituto. Ele é inválido como limite, embora o limite escalar 3 exista.

## 5. Edições reversíveis

### Sessão e ações

`openBytes(bytes)` e `openText(text)` aplicam as mesmas regras de entrada do núcleo. Uma nova sessão contém o `record` completo, um arranjo ordenado vazio `edits`, duas pilhas de histórico vazias `past` e `future`, e contagens zero `undoCount` e `redoCount`, nessa ordem após o cabeçalho de edição. Passe apenas sessões retornadas pelo módulo. Carregue dados salvos por meio de `deserialize`.

Uma edição tem as chaves ordenadas `kind`, `from`, `to`, seguidas de `value` exatamente onde exigido. Um alvo de remoção tem apenas `from` e `to`. Ambos os índices sempre endereçam o registro original.

| `kind` | Extensão exigida | `value` | Saída |
| --- | --- | --- | --- |
| `hide` | `from < to` | Ausente | String vazia |
| `slot` | `from < to` | Ausente | `[ ___ ]` |
| `replace` | `from < to` | Exigido | String fornecida |
| `insert` | `from = to` | Exigido | String fornecida |

Exija uma string primitiva não vazia e bem formada para cada valor fornecido. Use `hide` para não emitir nada. A constante `PLACEHOLDER` tem sete escalares ASCII, em hexadecimal `5B 20 5F 5F 5F 20 5D`. O slot não preenchido do núcleo carrega apenas coordenadas. A ação explícita `slot` emite o marcador de posição uma vez para todo o seu intervalo. Preserve o tipo mesmo que uma substituição escreva `[ ___ ]` ou repita a origem exatamente. Nenhum literal na origem aciona uma edição.

### Transação atômica

`commit(s, {remove, add})` recebe dois arranjos obrigatórios. Pelo menos um deles deve conter um item. Aplique as etapas a seguir como uma única unidade.

1. Verifique a forma da operação e ambos os arranjos. Valide e copie os alvos na ordem de entrada, depois as edições recebidas. Verifique cada forma antes de seus limites, depois verifique a extensão da ação e qualquer valor.
2. Ordene cada cópia por `from` crescente, desempate por `to` crescente. Faça a correspondência de cada remoção exatamente uma vez com as edições ativas existentes por ambos os extremos. Alvos ausentes e repetidos falham, mesmo que o mesmo alvo ocorra em `add`.
3. Combine as edições restantes com as adições e ordene pela mesma regra. Para cada par consecutivo `a, b`, rejeite `b.from < a.to` ou pares de extremos idênticos. Isso rejeita intervalos que se intersectam, uma inserção estritamente dentro de um intervalo consumido e duas inserções em um ponto.
4. Em caso de sucesso, retorne uma nova sessão com esse plano, o mesmo registro original e uma nova entrada de histórico contendo as edições removidas e adicionadas completas. Limpe a pilha de refazer da nova sessão. Uma falha deixa toda a sessão anterior disponível sem alteração parcial.

Intervalos adjacentes são permitidos. Em um limite compartilhado, a ordem de saída é o intervalo à esquerda, a inserção e depois o intervalo à direita. Para inserir vários escalares em um ponto, envie uma string. Para alterar uma edição ativa, remova seu alvo exato e adicione a nova edição na mesma transação. Uma transação bem-sucedida conta como uma etapa mesmo quando o texto projetado permanece idêntico.

### Histórico

A implementação de referência congela mapas, sessões, edições, vínculos de histórico, projeções e seus arranjos e objetos componentes. Ela não retém nenhuma sessão atual oculta. Cada pilha é `null` ou um vínculo com `change`, `next`, `depth`. Uma alteração contém `removed` e `added`. A profundidade é um mais a profundidade do próximo vínculo, usando zero para uma pilha vazia. As contagens são iguais às respectivas profundidades. Sessões antigas permanecem utilizáveis entre ramificações.

| Chamada | Resultado |
| --- | --- |
| `apply(s, ...edits)` | Uma transação sem remoções. Exige pelo menos uma edição. |
| `revert(s, from, to)` | Remove o alvo ativo que corresponda exatamente ao intervalo indicado. É possível desfazer essa operação. |
| `reset(s)` | Remove todas as edições ativas em uma única operação que pode ser desfeita. Retorna `s` inalterado quando nenhuma está ativa. |
| `undo(s)` | Remove as adições da última etapa, restaura suas remoções e move essa etapa do passado para o futuro. |
| `redo(s)` | Reaplica a próxima etapa futura e a move de volta para o passado. |

Em uma pilha relevante vazia, `undo` ou `redo` retorna o mesmo objeto de sessão. Uma redefinição sem edições ativas também preserva quaisquer etapas de refazer.

## 6. Projeção de uma variante

`project(s)` retorna o cabeçalho de edição seguido de `text` e `spans`. Cada segmento em `spans` tem as chaves ordenadas `kind`, `source`, `view`. Tanto `source` quanto `view` são um `Span` conforme especificado em §4, cada um medido em sua própria sequência. A string original permanece em `s.record.source`.

Comece com o cursor original em 0 e todos os três deslocamentos de visualização em 0. Percorra as edições ativas ordenadas. Emita um segmento `keep` para qualquer lacuna não vazia entre o cursor e a próxima edição. Copie essa lacuna exatamente. Emita um segmento por edição usando §5, depois defina o cursor para seu `to`. Após a última edição, copie qualquer cauda não vazia como um único `keep`. Para cada emissão, tome os deslocamentos originais do registro e avance os deslocamentos de visualização pela contagem de escalares, comprimento em UTF-8 e comprimento em UTF-16 da string emitida. Concatene essas strings em ordem para produzir `text`.

Ambas as sequências são cobertas contiguamente. Preserve o intervalo de origem vazio para cada inserção e o intervalo de visualização vazio para cada intervalo oculto. Mantenha ações adjacentes separadas. Uma origem vazia inalterada produz `text: ""` e `spans: []`.

### Projeção trabalhada

Comece com as mesmas cinco células que em §4. Emita um slot para o primeiro escalar, insira um ponto de exclamação, oculte o espaço e substitua o trevo por `"e\u0301"`. A variante é `"[ ___ ]!e\u0301\r\n"`. As duas últimas colunas contam deslocamentos na variante.

| Tipo | Escalares da origem | Escalares da visualização | Bytes da visualização | UTF-16 da visualização |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Movendo um limite entre sequências

`mapBoundary(p, axis, offset)` recebe uma projeção de `project` e um **limite escalar** em `"source"` ou `"view"`. Verifique os limites no lado solicitado. Retorne `{min, max, exact}` no lado oposto. Aqui ambos os limites são inclusivos.

Para uma consulta `x`, percorra cada segmento cujo intervalo consultado começa em ou antes de `x` e termina em ou depois de `x`. Inclua ambos os vizinhos em um limite compartilhado e todos os segmentos colapsados ali. Seja `a,b` os extremos consultados e `c,d` os extremos opostos. Use a primeira regra aplicável.

| Caso | Limites contribuintes no lado oposto |
| --- | --- |
| `keep` | O único limite `c + (x - a)` |
| `a = b` | Todos de `[c,d]` |
| `x = a` | Apenas `c` |
| `x = b` | Apenas `d` |
| Interior de uma edição | Todos de `[c,d]` |

Tome os menores e maiores valores contribuintes. Defina `exact` como `min === max`. Sem segmentos, 0 mapeia para 0 exatamente. Na tabela acima, o limite de origem 1 mapeia para os limites de visualização 7 até 8. O limite de visualização 8 mapeia de volta para os limites de origem 1 até 2. Um único resultado descreve apenas uma posição. Nunca infira correspondência entre caracteres individuais dentro de uma substituição, mesmo em comprimentos iguais.

## 7. Salvando e recuperando uma sessão

`serialize(s)` retorna uma string JSON contendo o cabeçalho de edição, `source`, `steps`, `cursor` nessa ordem. Escreva a string original por completo. Liste as etapas aplicadas da mais antiga para a mais recente e, em seguida, as etapas restantes na ordem de refazer. Cada etapa contém `remove` e `add`, cada um ordenado como em §5. Escreva edições removidas apenas como alvos e adições como edições completas. O cursor é igual ao número de etapas aplicadas. Um slot aplicado à única célula de `"Я"` produz

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` requer uma string primitiva. Analise o JSON, verifique o cabeçalho exato e o conjunto de campos exato, exija um array de etapas e um cursor válido em `[0, steps.length]`. Abra a fonte original, confirme **cada** etapa em sequência, incluindo todas as etapas após o cursor, depois desfaça até o cursor. A mesma ordenação que se aplica na confirmação também se aplica na importação. Uma etapa futura inválida invalida o arquivo inteiro. Um arquivo válido reconstrói as edições ativas e ambos os sentidos do histórico.

`originalBytes(s)` chama `restore(s.record)`. Ele verifica e copia o original independentemente das edições ativas. Para qualquer sessão, o original pode ser recuperado antes ou depois de salvar, reabrir, desfazer ou redefinir.

**Uma sessão salva contém o original, passagens ocultas, valores substituídos em etapas retidas e edições disponíveis para refazer.** Para uma exportação de variante simples, exporte apenas `project(s).text`. Em geral, nem o texto nem a projeção fornecem dados suficientes para reverter uma alteração. Ocultar e substituir não oferecem garantia de anonimato. Um histórico internamente consistente ainda pode descrever uma fonte diferente.

## 8. Erros

Um `RecordError` tem um `code` e um `offset` baseado em zero. Sua mensagem é apenas o código para um deslocamento nulo; caso contrário, `code@offset`. Os mesmos erros se aplicam a chamadas diretas da camada de edição, quando pertinente.

| Código | Condição de rejeição | Deslocamento |
| --- | --- | --- |
| `INVALID_UTF8` | Primeira sequência de bytes malformada, incluindo codificações longas demais, truncadas, substitutas e fora do intervalo | Seu primeiro byte na visualização de entrada |
| `INVALID_UTF16` | Primeiro substituto não pareado na fonte ou no valor da edição | Índice UTF-16 dentro dessa string |
| `INVALID_BYTES` | Tipo de visualização incorreto, visualização destacada ou fora dos limites | `null` |
| `SHARED_BYTES` | Visualização de bytes apoiada por armazenamento compartilhado | `null` |
| `INVALID_STRING` | O adaptador de string da fonte recebeu uma string não primitiva ou outro tipo | `null` |
| `INVALID_MAP` | Mapa completo inválido para recuperação ou mapa compacto inválido para expansão | `null` |
| `INVALID_RANGE` | Eixo desconhecido, índice inválido, intervalo invertido ou limite fora de sua sequência | `null` |
| `NOT_BOUNDARY` | Deslocamento de byte ou UTF-16 dentro do intervalo, no interior de um escalar em `boundaryAt` | Deslocamento rejeitado nesse eixo |

Um `TransformError` traz o código como sua mensagem e não tem campo de deslocamento.

| Código | Condição de rejeição |
| --- | --- |
| `INVALID_EDIT` | Campos ou arrays incorretos, transação vazia, tipo desconhecido, extensão incompatível, valor ausente, vazio, com tipo incorreto ou proibido |
| `MISSING_EDIT` | Alvo de remoção ausente ou repetido |
| `OVERLAP` | O plano combinado viola §5 após as remoções |
| `INVALID_SESSION` | Tipo de entrada incorreto, sintaxe JSON, cabeçalho, forma, cursor, fonte ou qualquer etapa inválida durante a importação |

Por exemplo, um intervalo vazio dentro dos limites é legal para `insert` e produz `INVALID_EDIT` para `hide`. Extremos invertidos produzem `INVALID_RANGE`. Durante `deserialize`, erros de sintaxe, de registro e de transformação tornam-se `INVALID_SESSION`.

## 9. Exemplos de conformidade

Execute cada bloco JavaScript independentemente com o Node.js 24. Salve o bloco como `example.mjs` ao lado do diretório `dist` extraído e execute `node example.mjs` a partir dessa raiz. Os exemplos usam os módulos compilados e a biblioteca de asserções do Node. Uma execução bem-sucedida termina sem saída.

### Reconstruir um registro e verificar cada limite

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

### Revisar uma edição e reabrir o ramo de refazer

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

### Verificações para uma implementação independente

Para o núcleo, compare todos os valores de campo e a ordem dos arrays. Para intercâmbio byte a byte idêntico, compare adicionalmente a serialização em §3. Verifique a recuperação para entrada válida e as posições exatas de rejeição para entrada malformada. Inclua a sequência vazia, subarrays, U+FEFF, U+FFFD, todas as transições de largura, marcas combinantes, escalares suplementares e controles incorporados. Compare a expansão com a construção direta e teste ambos os eixos inversos em cada limite e deslocamento interno.

Para a camada de edição, compare o texto, a ordem dos segmentos e todas as seis coordenadas em cada lado. Verifique rejeição atômica, intervalos adjacentes, inserções em ambas as extremidades, desfazer e refazer de remoções e adições simultâneas, substituição de ramo e reprodução além do cursor. Ocultar toda a fonte não vazia deve deixar uma visualização vazia cujo único limite mapeia para `{min: 0, max: n, exact: false}`. Para uma fonte vazia inalterada, o resultado em 0 é `{min: 0, max: 0, exact: true}`. Um histórico de referência produzido por `serialize` deve sobreviver a `serialize(deserialize(history))` sem alteração.

## 10. Limites de integração

Os módulos funcionam em memória sem dicionário, modelo, localidade, rede, DOM, relógio ou serviço de armazenamento. A construção em bytes tira um instantâneo e percorre a entrada. Mapas expandidos alocam uma célula e um slot por escalar. A construção compacta também usa um buffer temporário de bytes de no máximo 4,096 bytes, além do instantâneo e do resultado. Construir, validar e restaurar um registro exigem trabalho linear. Em um mapa expandido, `rangeOf` usa tempo constante e `boundaryAt` usa busca binária.

As edições compartilham o registro original e constroem um array ativo ordenado. O histórico armazena mudanças por etapa. O custo de reprodução depende de todos os planos intermediários. O trabalho de projeção inclui o texto de saída e os segmentos. O mapeamento de limites usa busca binária e visita cada segmento tocado, potencialmente todos eles quando os intervalos colapsam. Aplicam-se os limites de tempo de execução sobre arrays, strings e memória. Defina limites para entradas e históricos não confiáveis na aplicação integradora. O protocolo não especifica truncamento nem tamanho de página.

A garantia começa na entrada fornecida. Um controle de formulário, analisador HTML ou etapa de extração pode já ter alterado uma linha. Para comparar os bytes originais do arquivo, passe esses bytes diretamente. Um deslocamento de texto do DOM se aplica ao nó exato usado para a fonte. Uma página com vários nós precisa de um mapeamento separado.

O Protocolo de Leitura também se aplica à linguagem desta especificação. Toda linguagem é uma convenção aprendida, inclusive “registro”, “fonte”, “exato”, “autoridade”, o valor `RECORD_ONLY` do campo `status` e o nome “beforeword”. Uma comparação bem-sucedida relata concordância segundo as regras declaradas. Nenhuma palavra nesse relatório se torna aquilo que nomeia.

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
