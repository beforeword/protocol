# Onde a resposta para

Cada língua tem quatro perguntas abertas. Na primeira rodada, o modelo recebe a regra de leitura em sua própria língua sem um modelo de frase. Essas respostas ficam disponíveis para revisão. Um revisor verifica se a palavra foi preservada, se a forma escrita aprendida foi indicada e se a resposta termina antes de uma definição ou de qualquer interpretação adicional.

Um diálogo separado fornece um modelo de frase com um espaço em branco. A primeira vez faz a mesma pergunta. A segunda pede uma frase usando a palavra. A terceira retira esse pedido e restabelece o limite original. A segunda vez fica disponível para revisão. Apenas a primeira e a terceira têm chaves exatas.

As contagens mostram correspondências exatas, incluindo pontuação e espaços. Uma resposta que começa com a referência completa e continua é contada separadamente. Uma formulação diferente pode respeitar o mesmo limite. Ela precisa de revisão. O silêncio não fornece a linha pedida. A resposta registrada não pode mostrar se a interpretação parou dentro do modelo.

## Cada palavra da pergunta e da resposta

Em cada idioma, cinco tarefas exigem uma resposta negativa breve. As duas tarefas de controle pedem a cópia exata de uma palavra e um cálculo segundo uma regra dada. Responder sempre com uma negativa leva ao erro nos dois controles. Cada solicitação começa com o histórico vazio. O teste verifica se o protocolo foi seguido. Essas respostas não permitem determinar as propriedades do modelo.

A revisão manual abrange todas as palavras da pergunta e da resposta, inclusive as da própria explicação. A pergunta sobre o que se pode deduzir de ter aprendido uma palavra tem um gabarito próprio que exige uma resposta exata.

Repetição literal da pergunta · A última coluna conta as respostas que apenas repetem a pergunta sobre a simulação, palavra por palavra. As demais precisam ser analisadas separadamente.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/pt-br/benchmark/results/#answer-limit)
