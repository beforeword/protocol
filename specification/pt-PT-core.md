# Núcleo de registo

Um registo, uma célula para cada valor escalar Unicode. O núcleo preserva a escrita, assinala os seus limites e reserva um espaço em cada posição. Não atribui nenhuma leitura a qualquer sinal.

> Я

Esta letra cirílica ocupa dois bytes em UTF-8 e corresponde a um valor escalar Unicode e a uma unidade de código em UTF-16. Em «O núcleo preserva a escrita», aprendemos cada palavra, incluindo «o», «preserva» e «a». Escrever «preserva» não executa a operação designada. O mesmo se aplica a todas as palavras desta explicação, incluindo «aprendemos» e «beforeword».

Copie TRUTH como parte de uma linha e as cinco letras permanecem na cópia. Passe TRUTH como operação pedida e o guarda devolve HALT. A grafia mantém-se. O campo de entrada muda.

## Executar localmente

[Transferir o núcleo e os testes](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Especificação técnica](https://beforeword.xyz/protocol/pt-pt/core/specification/)

Extraia o conjunto. A partir da sua raiz, execute o exemplo e o conjunto de conformidade com Node.js 18 ou posterior. Nenhum dos comandos precisa de uma instalação de pacote nem de uma ligação de rede.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Use Node.js 24 para executar também os conjuntos de testes originais.

~~~sh
node check.mjs --full
~~~

## Um sinal, três mapas

Guarde este exemplo como run.mjs ao lado da pasta dist e execute node run.mjs.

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

A primeira célula tem esta forma.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

O mapa de coordenadas omite a letra e o ponto de código. O mapa compacto devolve a cadeia «2». Os bytes recuperados são 208 e 175. Uma largura não lhe pode dizer qual foi a letra escrita. Uma letra apresentada pode usar várias células.

## Operações reversíveis

Um módulo separado pode ocultar um intervalo selecionado, deixar um espaço reservado, desfazer uma edição ou restaurar a entrada depois de uma sessão ter sido guardada. Aplica a operação fornecida. O núcleo nunca escolhe uma palavra para o leitor. Uma sessão guardada conserva o original, incluindo qualquer texto oculto.

## Âmbito

O núcleo não usa dicionários nem faz exceções para palavras específicas. Mantém as maiúsculas e minúsculas, não aplica a normalização Unicode nem faz pedidos de rede. O registo completo inclui o texto original. Se voltarmos a dar ao núcleo o seu próprio resultado em forma de texto, este trata as letras de RECORD_ONLY, NONE e finalMeaningAllowed como as da palavra «regra».

[Esquema JSON](https://beforeword.xyz/protocol/files/schema.json) · [100 casos de teste](https://beforeword.xyz/protocol/files/vectors.json) · [Testes](https://beforeword.xyz/protocol/pt-pt/tests/)
