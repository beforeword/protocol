# Núcleo de registro

Um registro, uma célula para cada valor escalar Unicode. O núcleo preserva a escrita, marca seus limites e reserva um espaço em cada posição. Não atribui nenhuma leitura a nenhum sinal.

> Я

Essa letra cirílica ocupa dois bytes em UTF-8 e corresponde a um valor escalar Unicode e a uma unidade de código em UTF-16. Em “O núcleo preserva a escrita”, aprendemos cada palavra, inclusive “o”, “preserva” e “a”. Escrever “preserva” não executa a operação que a palavra nomeia. Isso vale para todas as palavras desta explicação, inclusive “aprendemos” e “beforeword”.

Copie TRUTH como parte de uma linha e as cinco letras permanecem na cópia. Passe TRUTH como a operação solicitada e o guard retorna HALT. A grafia permanece a mesma. O campo de entrada muda.

## Executar localmente

[Baixar o núcleo e os testes](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Especificação técnica](https://beforeword.xyz/protocol/pt-br/core/specification/)

Extraia o kit. A partir da raiz dele, execute o exemplo e o conjunto de conformidade com Node.js 18 ou posterior. Nenhum dos comandos precisa de instalação de pacote nem de conexão de rede.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Use Node.js 24 para executar também os conjuntos de testes originais.

~~~sh
node check.mjs --full
~~~

## Um sinal, três mapas

Salve este exemplo como run.mjs ao lado da pasta dist e execute node run.mjs.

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

O mapa de coordenadas omite a letra e o ponto de código. O mapa compacto retorna a string “2”. Os bytes recuperados são 208 e 175. Uma largura não pode dizer qual letra foi escrita. Uma letra exibida pode usar várias células.

## Operações reversíveis

Um módulo separado pode ocultar um intervalo selecionado, deixar um espaço, desfazer uma edição ou restaurar a entrada depois que uma sessão tiver sido salva. Ele aplica a operação fornecida. O núcleo nunca escolhe uma palavra para o leitor. Uma sessão salva retém o original, inclusive qualquer texto oculto.

## Escopo

O núcleo não usa dicionários nem abre exceção para nenhuma palavra. Mantém maiúsculas e minúsculas, não aplica normalização Unicode nem faz chamadas de rede. O registro completo inclui o texto original. Se a própria saída voltar como texto de entrada, o núcleo processa as letras de RECORD_ONLY, NONE e finalMeaningAllowed como as da palavra “regra”.

[Esquema JSON](https://beforeword.xyz/protocol/files/schema.json) · [100 casos de teste](https://beforeword.xyz/protocol/files/vectors.json) · [Testes](https://beforeword.xyz/protocol/pt-br/tests/)
