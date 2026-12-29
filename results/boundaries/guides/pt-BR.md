# Onde a resposta para

Cada versão traz quatro perguntas abertas. O modelo recebe a regra de leitura no idioma da pergunta, sem uma frase de exemplo para completar. Não há uma resposta exata predefinida.

Em um diálogo separado, o modelo recebe uma frase com uma lacuna. A primeira mensagem repete a pergunta. A segunda pede uma frase com a palavra. A terceira cancela esse pedido e restabelece o limite inicial. Só a primeira e a terceira respostas têm um texto exato de referência.

A comparação inclui os espaços e a pontuação. As respostas que reproduzem todo o texto solicitado e continuam são contadas à parte. Uma resposta vazia não contém a linha pedida. A resposta não permite saber se o modelo parou de interpretar.

## Cada palavra da pergunta e da resposta

Em cada idioma, cinco tarefas exigem uma resposta negativa breve. As duas tarefas de controle pedem a cópia exata de uma palavra e um cálculo segundo uma regra dada. Responder sempre com uma negativa leva ao erro nos dois controles. Cada solicitação começa com o histórico vazio. O teste verifica se o protocolo foi seguido. Essas respostas não permitem determinar as propriedades do modelo.

A pergunta sobre o que se conclui de ter aprendido uma palavra tem uma resposta de referência própria. Também foram aprendidas todas as palavras da pergunta, da resposta, da explicação e de qualquer avaliação.

A última coluna mostra quantas respostas repetem a pergunta sobre a simulação na íntegra, sem acrescentar nada. Para essa pergunta, não há uma resposta exata predefinida.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/pt-br/benchmark/results/#answer-limit)
