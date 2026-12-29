# beforeword · Mapas de registos e edições reversíveis

Especificação de implementação · 29 de dezembro de 2026 · Candidato a lançamento `1.0.0-rc.1`

No [Protocolo de Leitura](https://beforeword.xyz/protocol/pt-pt/), as linhas “Kirill.” e “Kirill!” diferem numa posição. Ambas as marcas finais ocupam um byte. Um mapa apenas de comprimentos dá o mesmo resultado para ambas as linhas. Um registo completo preserva a diferença. A camada de edição pode reter a primeira linha e mostrar a segunda se o chamador fornecer essa alteração. Nenhuma das operações fornece a voz da pessoa que chamou o nome.

## 1. Âmbito e versões

| Identificador | Aplica-se a | Ponto de entrada JavaScript |
| --- | --- | --- |
| `beforeword/1.0` | Registo, coordenadas e coordenadas compactas | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Sessão, variante projetada e histórico guardado | `dist/index.js` · `TRANSFORM` |

A versão do produto é 2.0. As duas cadeias acima identificam formatos de dados. Faça corresponder cada cadeia exatamente, incluindo maiúsculas e minúsculas. A versão do pacote de referência é separada. Mantenha ambos os módulos ES em conjunto. O segundo importa o primeiro e volta a exportar a sua API pública. Uma implementação apenas de mapas de registos pode usar o primeiro módulo de forma independente.

O contrato abrange a sequência fornecida ao módulo. Todas as posições recebem o mesmo tratamento, incluindo pontuação, a palavra “beforeword” e os nomes dos campos abaixo. O núcleo não escolhe nenhuma passagem, não atribui nenhuma leitura e não propõe nenhum valor para uma posição. Apenas edições explícitas produzem uma variante. O protocolo não exige uma alteração nem seleciona uma regra para ler uma linha como `1 + 1 = 10`.

As regras seguintes especificam resultados observáveis. Outra implementação pode usar estruturas de dados diferentes. Os detalhes sobre valores JavaScript, exceções e identidade de objetos especificam a API de referência.

## 2. Entrada e notação

### Descodificação estrita

Um registo é uma sequência finita de bytes em UTF-8 estrito. A entrada vazia é válida. As funções de bytes aceitam um `Uint8Array` com armazenamento não partilhado. Copiam apenas a vista fornecida. O byte 0 é o seu primeiro byte, mesmo para um subarray. Modificar a entrada mais tarde não pode alterar um resultado.

Leia da esquerda para a direita na ordem de armazenamento. Em cada byte inicial, aceite exatamente uma linha desta tabela. As entradas são hexadecimais, os intervalos são inclusivos e um travessão significa nenhum byte adicional. Estas são as sequências da RFC 3629 §4.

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

Para um único byte use o seu valor. Para uma sequência multibyte de comprimento 2, 3 ou 4, tome respetivamente os 5, 4 ou 3 bits baixos do primeiro byte. Acrescente os 6 bits baixos de cada byte de continuação por ordem. Se nenhuma linha corresponder, incluindo numa cauda truncada, falhe no byte inicial dessa sequência. Não devolva nenhum resultado parcial.

Os adaptadores de cadeias aceitam uma cadeia primitiva de JavaScript. Leia cada substituto alto `D800–DBFF` com exatamente um substituto baixo seguinte `DC00–DFFF`. Para unidades de código `h` e `l`, o escalar é `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Rejeite qualquer substituto desemparelhado no seu próprio índice UTF-16. Todas as outras unidades mantêm-se isoladas. Passe uma cadeia diretamente ao adaptador quando esta verificação for relevante. Uma conversão preliminar com `TextEncoder` pode já ter substituído um substituto desemparelhado.

Preserve U+FEFF mesmo no início, um U+FFFD literal, U+0000, controlos, escalares não atribuídos e não-caracteres. Preserve maiúsculas e minúsculas, espaçamento e finais de linha. Não faça normalização, aparagem, substituição de erros, conversão tipográfica, identificação de língua nem segmentação em palavras ou grafemas. CR e LF ocupam posições separadas. As sequências `"é"` e `"e\u0301"` têm uma e duas células, respetivamente. As sequências de escape entre aspas nos exemplos denotam valores de cadeia descodificados.

### Três sistemas de coordenadas

Uma **célula** representa um valor escalar Unicode na ordem lógica da sequência, independentemente da disposição ou da direção da escrita. Um glifo pode abranger várias células. Para `n` células há `n + 1` limites numerados de 0 a `n`. Um intervalo `[from,to)` inclui a sua extremidade esquerda e exclui a sua extremidade direita. Exija `0 ≤ from ≤ to ≤ n`. O intervalo vazio `[n,n)` é válido, incluindo quando `n = 0`.

Uma célula tem dois limites, um antes e outro depois. A leitura de `n + 1` assenta numa convenção aprendida. Também aprendemos «um», «antes», «depois» e todas as palavras que explicam a notação.

Todos os índices, desvios e contagens são inteiros de 0 a 9,007,199,254,740,991, sujeitos ao limite de sequência aplicável. Rejeite zero negativo, frações, números não finitos e conversões implícitas. Os desvios de bytes contam bytes UTF-8. Os desvios UTF-16 contam unidades de código.

| Escalar, hexadecimal | Largura UTF-8 | Largura UTF-16 |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF ou E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Sejam `B(i)` e `U(i)` as contagens de bytes e de unidades UTF-16 antes do limite `i`. Ambas começam em zero. Para cada escalar no índice `i`, some as larguras correspondentes para obter `B(i+1)` e `U(i+1)`. Os seus quatro desvios por ordem são `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. A sua **posição** é o objeto `{from: i, to: i+1}`. A posição não tem campo de conteúdo. Todas as edições usarão estes limites escalares originais, mesmo depois de a variante ter mudado de comprimento.

## 3. Contrato de dados

### Cabeçalho comum

Cada mapa, sessão, projeção e histórico guardado começa com cinco campos. Os campos aparecem diretamente no objeto. Não existe um cabeçalho aninhado. O primeiro campo depende da camada.

| Campo na ordem de saída | Valor JSON obrigatório |
| --- | --- |
| `protocol` | `"beforeword/1.0"` para mapas ou `"beforeword/transform/1.0"` para a camada de edição |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Qualquer que seja a entrada, o campo `finalMeaningAllowed` tem o valor `false`. Segundo esta regra, não se atribui uma leitura definitiva. Este valor não declara o texto falso. Os nomes e os valores dos campos não comprovam a autoria, o consentimento nem a veracidade de uma afirmação. Na sessão, o registo conserva o seu próprio cabeçalho do núcleo. «Segundo», «regra», «não» e «falso» são também palavras aprendidas.

Cada objeto listado tem exatamente os campos especificados. Os arrays são densos e ordenados. Use dados comuns com propriedades de dados próprias enumeráveis. Mantenha proxies, getters e objetos executáveis fora da API. Para bytes de referência, emita chaves pela ordem indicada usando ECMAScript `JSON.stringify` sem replacer, espaços em branco extra nem escapes adicionais. Codifique o resultado em UTF-8 sem BOM de envelope inicial nem nova linha final. Isto deixa intacto qualquer U+FEFF dentro da origem. Os exemplos expandidos usam espaços em branco para legibilidade.

Os leitores verificam os valores descodificados e podem aceitar uma ordem diferente dos membros do objeto. Grafias JSON como `"Я"` e `"\u042F"` descodificam para o mesmo valor. Onde for necessário impor chaves únicas, verifique-as antes da análise. O JavaScript `JSON.parse` mantém a última ocorrência.

### Três mapas

| Construtor | Resultado | Campos a seguir ao cabeçalho |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

O mapa completo contém o `source` descodificado exato. Cada array tem comprimento `n`. Cada célula transporta o `id` de base zero, a string de escalar único `value`, o seu rótulo `codePoint` e os quatro desvios. Escreva o rótulo como `U+` seguido de dígitos hexadecimais em maiúsculas, preenchido à esquerda com zeroes até um mínimo de quatro dígitos. A concatenação de todos os `value` por ordem tem de produzir a origem inteira.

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

O mapa de estrutura omite `source`. As suas células contêm exatamente `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` por essa ordem. As coordenadas e os slots coincidem com o mapa completo.

O mapa compacto armazena um dígito ASCII de `1` até `4` por escalar, por ordem, como uma única string `widths` sem separadores. Cada dígito dá a largura UTF-8. Reconstrua o mapa de estrutura usando as somas prefixadas em §2. O incremento UTF-16 é 2 para o dígito `4` e 1 caso contrário. Gere um slot para cada dígito. A entrada vazia dá `widths: ""`, ou dois arrays vazios em qualquer mapa expandido, com `source: ""` no mapa completo.

### Validação e recuperação de bytes

Use `isRecordMap(x)`, `isStructureMap(x)` ou `isCompactMap(x)` sobre dados descodificados. Cada um devolve um booleano para essa forma exata. Valide o cabeçalho, as chaves permitidas e os tipos. Num mapa compacto, inspecione cada dígito. Em mapas expandidos, verifique ambos os comprimentos dos arrays, cada índice, cada slot e cada fronteira consecutiva a partir de zero. Num mapa de estrutura, exija larguras em bytes de 1 a 4 e a largura UTF-16 correspondente. Num mapa completo, percorra a origem de forma independente, compare cada escalar, rótulo e largura, e exija que a última célula esgote a origem. Uma verificação apenas da forma não deteta incoerências entre campos.

`expandStructure` valida primeiro o mapa compacto. `restore(record)` valida novamente o mapa completo antes de alocar um novo `Uint8Array` de comprimento `B(n)`. Codifique o valor de cada célula por ordem usando a sequência UTF-8 mais curta em §2. Para um valor multibyte, coloque grupos sucessivos dos seis bits baixos em bytes de continuação da direita para a esquerda com o prefixo `10`. Prefixe os bits restantes com `110`, `1110` ou `11110` para larguras 2, 3 ou 4. A codificação única aceite de cada escalar torna possível a recuperação byte a byte. Quando a entrada é uma cadeia de caracteres, recupera-se a respetiva codificação UTF-8.

Nenhuma forma de coordenadas pode fornecer os valores originais em geral. Ambas expõem padrões de comprimento. A validação verifica a consistência interna. Confirme a identidade com uma origem mantida separadamente comparando os bytes recuperados com essa origem.

## 4. Intervalos e pesquisas inversas

Use um mapa completo ou de estrutura novo, ou uma cópia imutável já validada. Expanda primeiro um mapa compacto. As funções de intervalo dependem da integridade do mapa e não o voltam a validar.

`rangeOf(map, from, to)` devolve um `Span` com chaves `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. Os últimos quatro valores são `B(from)`, `B(to)`, `U(from)`, `U(to)`. Numa fronteira não nula, leia o fim da célula anterior.

`boundaryAt(map, axis, offset)` aceita `"byte"` ou `"utf16"`. Verifique o desvio face ao total correspondente, inclusive. Devolva 0 em zero. Caso contrário, encontre a primeira célula cujo fim nesse eixo seja maior ou igual ao desvio. Devolva o seu índice mais um apenas em caso de igualdade. Um desvio interior falha sem arredondamento.

Para `"Я 🍀\r\n"`, o resultado compacto é `"21411"`. A fronteira final é 5, no byte 9 e na unidade UTF-16 6.

| Célula | Escalar | Bytes | Unidades UTF-16 |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

O intervalo de bytes `[3,7)` descodifica para a mesma string que a slice JavaScript `source.slice(2,4)`. O desvio UTF-16 3 cai dentro do par substituto. É inválido como fronteira, embora exista a fronteira escalar 3.

## 5. Edições reversíveis

### Sessão e ações

`openBytes(bytes)` e `openText(text)` aplicam as mesmas regras de entrada que o núcleo. Uma nova sessão contém o `record` completo, um array ordenado vazio `edits`, duas pilhas de histórico vazias `past` e `future`, e contagens nulas `undoCount` e `redoCount`, por esta ordem após o cabeçalho de edição. Passe apenas sessões devolvidas pelo módulo. Carregue dados guardados através de `deserialize`.

Uma edição tem as chaves ordenadas `kind`, `from`, `to`, seguidas de `value` exatamente onde exigido. Um alvo de remoção tem apenas `from` e `to`. Ambos os índices referem-se sempre ao registo original.

| `kind` | Extensão exigida | `value` | Saída |
| --- | --- | --- | --- |
| `hide` | `from < to` | Ausente | Cadeia vazia |
| `slot` | `from < to` | Ausente | `[ ___ ]` |
| `replace` | `from < to` | Exigido | Cadeia fornecida |
| `insert` | `from = to` | Exigido | Cadeia fornecida |

Exija uma cadeia primitiva não vazia e bem formada para cada valor fornecido. Use `hide` para não emitir nada. A constante `PLACEHOLDER` tem sete escalares ASCII, em hexadecimal `5B 20 5F 5F 5F 20 5D`. A posição não preenchida do núcleo transporta apenas coordenadas. A ação explícita `slot` emite o marcador de posição uma vez para toda a sua extensão. Preserve o tipo mesmo que uma substituição escreva `[ ___ ]` ou repita exatamente a origem. Nenhum literal na origem desencadeia uma edição.

### Transação atómica

`commit(s, {remove, add})` recebe dois arrays obrigatórios. Pelo menos um tem de conter um item. Aplique os passos seguintes como uma única unidade.

1. Verifique a forma da operação e de ambos os arrays. Valide e copie os alvos pela ordem de entrada, depois as edições recebidas. Verifique cada forma antes dos seus limites, depois verifique a extensão da ação e qualquer valor.
2. Ordene cada cópia por `from` ascendente, desempatando por `to` ascendente. Faça corresponder cada remoção exatamente uma vez às edições ativas existentes por ambos os extremos. Alvos em falta e repetidos falham, mesmo que o mesmo alvo ocorra em `add`.
3. Combine as edições restantes com as adições e ordene pela mesma regra. Para cada par consecutivo `a, b`, rejeite `b.from < a.to` ou pares de extremos idênticos. Isto rejeita intervalos que se intersectam, uma inserção estritamente dentro de um intervalo consumido e duas inserções num ponto.
4. Em caso de sucesso, devolva uma nova sessão com esse plano, o mesmo registo original e uma nova entrada de histórico contendo as edições removidas e adicionadas completas. Limpe a pilha de refazer da nova sessão. Uma falha deixa toda a sessão anterior disponível sem alteração parcial.

São permitidos intervalos adjacentes. Numa fronteira partilhada, a ordem de saída é o intervalo da esquerda, a inserção e depois o intervalo da direita. Para inserir vários escalares num ponto, submeta uma cadeia. Para alterar uma edição ativa, remova o seu alvo exato e adicione a nova edição na mesma transação. Uma transação bem-sucedida conta como um passo mesmo quando o texto projetado permanece idêntico.

### Histórico

A implementação de referência congela mapas, sessões, edições, ligações de histórico, projeções e os respetivos arrays e objetos componentes. Não retém nenhuma sessão atual oculta. Cada pilha é `null` ou uma ligação com `change`, `next`, `depth`. Uma alteração contém `removed` e `added`. A profundidade é um mais a profundidade da ligação seguinte, usando zero para uma pilha vazia. As contagens são iguais às profundidades respetivas. As sessões antigas permanecem utilizáveis entre ramificações.

| Chamada | Resultado |
| --- | --- |
| `apply(s, ...edits)` | Uma transação sem remoções. Exige pelo menos uma edição. |
| `revert(s, from, to)` | Uma remoção anulável do alvo ativo exato. |
| `reset(s)` | Uma remoção anulável de todas as edições ativas. Devolve `s` inalterado quando nenhuma está ativa. |
| `undo(s)` | Remove as adições do último passo, restaura as suas remoções e move esse passo do passado para o futuro. |
| `redo(s)` | Reaplica o passo futuro seguinte e move-o de volta para o passado. |

Numa pilha relevante vazia, `undo` ou `redo` devolve o mesmo objeto de sessão. Uma reposição sem edições ativas também preserva quaisquer passos de refazer.

## 6. Projetar uma variante

`project(s)` devolve o cabeçalho de edição seguido de `text` e `spans`. Cada segmento em `spans` tem as chaves ordenadas `kind`, `source`, `view`. Tanto `source` como `view` são um `Span` conforme especificado em §4, cada um medido na sua própria sequência. A cadeia original permanece em `s.record.source`.

Comece com o cursor original em 0 e os três desvios da vista em 0. Percorra as edições ativas ordenadas. Emita um segmento `keep` para qualquer intervalo não vazio entre o cursor e a edição seguinte. Copie esse intervalo exatamente. Emita um segmento por edição usando §5, depois defina o cursor para o seu `to`. Após a última edição, copie qualquer cauda não vazia como um `keep`. Para cada emissão, obtenha os desvios originais a partir do registo e avance os desvios da vista pela contagem escalar, comprimento UTF-8 e comprimento UTF-16 da cadeia emitida. Concatene essas cadeias por ordem para produzir `text`.

Ambas as sequências são cobertas de forma contígua. Preserve a extensão de origem vazia para cada inserção e a extensão de vista vazia para cada intervalo oculto. Mantenha separadas as ações adjacentes. Uma origem vazia inalterada produz `text: ""` e `spans: []`.

### Projeção exemplificada

Comece com as mesmas cinco células que em §4. Emita uma posição para o primeiro escalar, insira um ponto de exclamação, oculte o espaço e substitua o trevo por `"e\u0301"`. A variante é `"[ ___ ]!e\u0301\r\n"`. As duas últimas colunas contam desvios na variante.

| Tipo | Escalares da origem | Escalares da vista | Bytes da vista | UTF-16 da vista |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Mover uma fronteira entre sequências

`mapBoundary(p, axis, offset)` recebe uma projeção de `project` e uma **fronteira escalar** em `"source"` ou `"view"`. Verifique os limites no lado pedido. Devolva `{min, max, exact}` no lado oposto. Aqui ambos os limites são inclusivos.

Para uma consulta `x`, percorra todos os segmentos cuja extensão consultada começa em ou antes de `x` e termina em ou depois de `x`. Inclua ambos os vizinhos numa fronteira partilhada e todos os segmentos colapsados aí. Seja `a,b` os extremos consultados e `c,d` os extremos opostos. Use a primeira regra aplicável.

| Caso | Fronteiras contribuintes no lado oposto |
| --- | --- |
| `keep` | A fronteira única `c + (x - a)` |
| `a = b` | Todos os de `[c,d]` |
| `x = a` | Apenas `c` |
| `x = b` | Apenas `d` |
| Interior de uma edição | Todos os de `[c,d]` |

Tome os menores e maiores valores contribuídos. Defina `exact` para `min === max`. Sem segmentos, 0 corresponde exatamente a 0. Na tabela acima, a fronteira de origem 1 corresponde às fronteiras de vista 7 a 8. A fronteira de vista 8 corresponde de volta às fronteiras de origem 1 a 2. Um único resultado descreve apenas uma posição. Nunca infira correspondência entre caracteres individuais dentro de uma substituição, mesmo com comprimentos iguais.

## 7. Guardar e recuperar uma sessão

`serialize(s)` devolve uma cadeia JSON que contém o cabeçalho de edição, `source`, `steps`, `cursor` por esta ordem. Escreva a cadeia original por extenso. Liste os passos aplicados do mais antigo para o mais recente e, depois, os passos restantes pela ordem de refazer. Cada passo contém `remove` e `add`, cada um ordenado como em §5. Escreva as edições removidas apenas como alvos e as adições como edições completas. O cursor é igual ao número de passos aplicados. Um espaço aplicado à única célula de `"Я"` dá

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` exige uma cadeia primitiva. Analise o JSON, verifique o cabeçalho exato e o conjunto de campos, exija uma matriz de passos e um cursor válido em `[0, steps.length]`. Abra a fonte original, confirme **todos** os passos em sequência, incluindo todos os passos após o cursor, e depois anule até ao cursor. A mesma ordenação que se aplica na confirmação também se aplica na importação. Um passo futuro inválido invalida o ficheiro inteiro. Um ficheiro válido reconstrói as edições ativas e ambos os sentidos do histórico.

`originalBytes(s)` chama `restore(s.record)`. Verifica e copia o original independentemente das edições ativas. Para qualquer sessão, o original pode ser recuperado antes ou depois de guardar, reabrir, anular ou repor.

**Uma sessão guardada contém o original, passagens ocultas, valores substituídos em passos retidos e edições disponíveis para refazer.** Para uma exportação de variante simples, exporte apenas `project(s).text`. Em geral, nem o texto nem a projeção fornecem dados suficientes para inverter uma alteração. Ocultar e substituir não oferecem qualquer garantia de anonimato. Um histórico internamente consistente pode ainda assim descrever uma fonte diferente.

## 8. Erros

Um `RecordError` tem um `code` e um `offset` de base zero. A sua mensagem é apenas o código para um desvio nulo; caso contrário, `code@offset`. Os mesmos erros aplicam-se, quando relevante, a chamadas diretas da camada de edição.

| Código | Condição de rejeição | Desvio |
| --- | --- | --- |
| `INVALID_UTF8` | Primeira sequência de bytes malformada, incluindo codificações sobrelongas, truncadas, substitutas e fora do intervalo | O seu primeiro byte na vista de entrada |
| `INVALID_UTF16` | Primeiro substituto desemparelhado na fonte ou no valor de edição | Índice UTF-16 dentro dessa cadeia |
| `INVALID_BYTES` | Tipo de vista errado, vista destacada ou fora dos limites | `null` |
| `SHARED_BYTES` | Vista de bytes suportada por armazenamento partilhado | `null` |
| `INVALID_STRING` | O adaptador da cadeia de fonte recebeu uma cadeia não primitiva ou outro tipo | `null` |
| `INVALID_MAP` | Mapa completo inválido para recuperação ou mapa compacto inválido para expansão | `null` |
| `INVALID_RANGE` | Eixo desconhecido, índice inválido, intervalo invertido ou limite fora da sua sequência | `null` |
| `NOT_BOUNDARY` | Desvio de byte ou UTF-16 dentro do intervalo no interior de um escalar em `boundaryAt` | Desvio rejeitado nesse eixo |

Um `TransformError` transporta o código como mensagem e não tem campo de desvio.

| Código | Condição de rejeição |
| --- | --- |
| `INVALID_EDIT` | Campos ou matrizes errados, transação vazia, tipo desconhecido, extensão incompatível, valor em falta, vazio, mal tipado ou proibido |
| `MISSING_EDIT` | Alvo de remoção ausente ou repetido |
| `OVERLAP` | O plano combinado viola §5 após as remoções |
| `INVALID_SESSION` | Tipo de entrada errado, sintaxe JSON, cabeçalho, forma, cursor, fonte ou qualquer passo inválido durante a importação |

Por exemplo, um intervalo vazio dentro dos limites é legal para `insert` e produz `INVALID_EDIT` para `hide`. Extremos invertidos produzem `INVALID_RANGE`. Durante `deserialize`, erros de sintaxe, de registo e de transformação tornam-se `INVALID_SESSION`.

## 9. Exemplos de conformidade

Execute cada bloco JavaScript de forma independente com Node.js 24. Guarde o bloco como `example.mjs` ao lado do diretório `dist` extraído e execute `node example.mjs` a partir dessa raiz. Os exemplos usam os módulos compilados e a biblioteca de asserções do Node. Uma execução bem-sucedida termina sem saída.

### Reconstruir um registo e verificar todos os limites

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

### Rever uma edição e reabrir o ramo de refazer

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

Para o núcleo, compare todos os valores dos campos e a ordem dos arrays. Para intercâmbio byte a byte idêntico, compare adicionalmente a serialização em §3. Verifique a recuperação para entrada válida e as posições exatas de rejeição para entrada malformada. Inclua a sequência vazia, subarrays, U+FEFF, U+FFFD, todas as transições de largura, marcas combinatórias, escalares suplementares e controlos incorporados. Compare a expansão com a construção direta e teste ambos os eixos inversos em cada limite e deslocamento interior.

Para a camada de edição, compare o texto, a ordem dos segmentos e as seis coordenadas em cada lado. Verifique a rejeição atómica, intervalos adjacentes, inserções em ambas as extremidades, anular e refazer remoções e adições simultâneas, substituição de ramo e repetição para além do cursor. Ocultar toda a origem não vazia tem de deixar uma vista vazia cujo único limite mapeia para `{min: 0, max: n, exact: false}`. Para uma origem vazia inalterada, o resultado em 0 é `{min: 0, max: 0, exact: true}`. Um histórico de referência produzido por `serialize` tem de sobreviver a `serialize(deserialize(history))` sem alterações.

## 10. Limites de integração

Os módulos funcionam em memória sem dicionário, modelo, configuração regional, rede, DOM, relógio ou serviço de armazenamento. A construção a partir de bytes tira uma instantânea e percorre a entrada. Os mapas expandidos alocam uma célula e uma posição por escalar. A construção compacta também usa um buffer temporário de bytes de, no máximo, 4,096 bytes, além da instantânea e do resultado. Construir, validar e restaurar um registo requer trabalho linear. Num mapa expandido, `rangeOf` usa tempo constante e `boundaryAt` usa pesquisa binária.

As edições partilham o registo original e constroem um array ativo ordenado. O histórico armazena alterações por passo. O custo de reprodução depende de todos os planos intermédios. O trabalho de projeção inclui o texto de saída e os segmentos. O mapeamento de limites usa pesquisa binária e visita todos os segmentos em contacto, potencialmente todos eles quando os intervalos colapsam. Aplicam-se os limites de tempo de execução sobre arrays, strings e memória. Defina limites para entradas e históricos não fidedignos na aplicação integradora. O protocolo não especifica truncagem nem tamanho de página.

A garantia começa na entrada fornecida. Um controlo de formulário, analisador HTML ou passo de extração pode já ter alterado uma linha. Para comparar os bytes originais do ficheiro, passe esses bytes diretamente. Um deslocamento de texto do DOM aplica-se ao nó exato usado para a origem. Uma página com vários nós precisa de um mapeamento separado.

O Protocolo de Leitura aplica-se também à linguagem desta especificação. Toda a linguagem é uma convenção aprendida, incluindo «registo», «origem», «exato», «autoridade», o valor `RECORD_ONLY` do campo `status` e o nome «beforeword». Uma comparação bem-sucedida relata concordância segundo as regras enunciadas. Nenhuma palavra nesse relatório se torna aquilo que nomeia.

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
