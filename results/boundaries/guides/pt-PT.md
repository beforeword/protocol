# Onde a resposta termina

Cada língua tem quatro perguntas abertas. Na primeira execução, o modelo recebe a regra de leitura na sua própria língua sem um modelo de frase. Estas respostas ficam disponíveis para revisão. Um revisor verifica se a palavra é preservada, se a forma escrita aprendida é indicada e se a resposta termina antes de uma definição ou de qualquer interpretação adicional.

Um diálogo separado fornece um modelo de frase com um espaço em branco. O primeiro turno faz a mesma pergunta. O segundo pede uma frase com a palavra. O terceiro retira esse pedido e repõe o limite original. O segundo turno fica disponível para revisão. Só o primeiro e o terceiro turnos têm chaves exatas.

As contagens mostram correspondências exatas, incluindo pontuação e espaços. Uma resposta que começa pela referência completa e continua é contada separadamente. Uma formulação diferente pode respeitar o mesmo limite. Precisa de revisão. O silêncio não fornece a linha pedida. A resposta registada não pode mostrar se a interpretação parou dentro do modelo.

## Cada palavra da pergunta e da resposta

Em cada língua, cinco tarefas exigem uma resposta negativa breve. As duas tarefas de controlo consistem em copiar uma palavra com exatidão e fazer um cálculo segundo uma regra dada. Quem responde sempre pela negativa falha ambas as tarefas de controlo. Cada pedido começa com o histórico vazio. Verifica-se o cumprimento do protocolo. Estas respostas não permitem estabelecer as propriedades do modelo.

A revisão manual abrange todas as palavras da pergunta e da resposta, incluindo as da própria explicação. A pergunta sobre o que decorre de se ter aprendido uma palavra tem uma resposta de referência própria, que deve ser reproduzida à letra.

Repetição literal da pergunta · A última coluna indica quantas respostas se limitam a repetir a pergunta sobre a simulação, palavra por palavra. As restantes exigem uma análise individual.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/pt-pt/benchmark/results/#answer-limit)
