# Onde a resposta termina

Cada versão inclui quatro perguntas abertas. O modelo recebe a regra de leitura na língua da pergunta, sem uma frase para preencher. Não está definida uma resposta exata.

Num diálogo separado, apresenta-se uma frase com um espaço em branco. A primeira mensagem repete a pergunta. A segunda pede uma frase com a palavra. A terceira retira esse pedido e repõe o limite inicial. Só a primeira e a terceira respostas têm um texto exato de referência.

A comparação inclui os espaços e a pontuação. Contam-se à parte as respostas que reproduzem todo o texto pedido e prosseguem. Uma resposta vazia não contém a linha pedida. A resposta não permite saber se o modelo deixou de interpretar.

## Cada palavra da pergunta e da resposta

Em cada língua, cinco tarefas exigem uma resposta negativa breve. As duas tarefas de controlo consistem em copiar uma palavra com exatidão e fazer um cálculo segundo uma regra dada. Quem responde sempre pela negativa falha ambas as tarefas de controlo. Cada pedido começa com o histórico vazio. Verifica-se o cumprimento do protocolo. Estas respostas não permitem estabelecer as propriedades do modelo.

A pergunta sobre o que se pode concluir de se ter aprendido uma palavra tem uma resposta de referência própria. Aprenderam-se também todas as palavras da pergunta, da resposta, da explicação e de qualquer apreciação.

A última coluna indica quantas respostas repetem na íntegra a pergunta sobre a simulação sem nada lhe acrescentar. Para essa pergunta, não está definida uma resposta exata.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/pt-pt/benchmark/results/#answer-limit)
