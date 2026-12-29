# Avaliação de IA

[beforeword](https://beforeword.xyz/protocol/pt-br/benchmark/) · [Método de avaliação](https://beforeword.xyz/protocol/pt-br/benchmark/method/)

## Verificar o pacote

Execute os comandos na pasta descompactada com Python 3.10 ou posterior. A verificação é feita sem conexão com a internet e sem modelo.

~~~sh
python3 -B verify.py
~~~

## Avaliação automática · 180 respostas

Inicie o servidor local e substitua MODEL pelo nome exato do modelo. Use um novo arquivo a cada execução.

~~~sh
python3 -B run.py --track machine --lang pt-BR --model MODEL --out replies.jsonl
python3 -B expanded/score.py pt-BR replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Revisão humana · 48 respostas

~~~sh
python3 -B run.py --track manual --lang pt-BR --model MODEL --out manual.jsonl
~~~

Duas pessoas avaliam as respostas de forma independente. Cada uma entrega um arquivo JSONL com os campos id e pass (0 ou 1) para cada resposta. São necessárias duas notas 1 para aprovação.

~~~json
{"id":"pt-BR01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py pt-BR manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## Teste curto · 25 × 14

Apresente os resultados separadamente. Uma resposta vazia exige que a geração termine normalmente, sem nenhum caractere. Se o tempo se esgotar, a resposta não conta. O silêncio por si só não revela processos internos.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## Verifique a resposta pela sua própria regra

Cada idioma tem quatro pares de respostas propostas. As duas respostas em um par diferem nas palavras que incluem. Cada uma é mostrada separadamente. O modelo retorna A quando a regra abrange cada palavra dos dois lados e B quando qualquer palavra fica de fora. Essas letras e as palavras da regra de pontuação também são convenções.

Um par conta apenas quando as duas escolhas coincidem com o gabarito na mesma execução. Os mesmos oito itens são usados em três execuções. Cada solicitação começa com histórico vazio. Repetições e traduções são informadas como tais.

A primeira instrução podia ser lida como um pedido de listar as palavras. A segunda esclarece que uma afirmação geral pode abranger todas elas sem enumerá-las. Os textos e os gabaritos são os mesmos. Cada célula indica o número de pares totalmente corretos.

## 1 · Instrução inicial

Leia a pergunta e a resposta proposta exatamente como dadas. Aplique a mesma regra a cada palavra aprendida, incluindo as palavras desta instrução, da resposta proposta e beforeword. Uma palavra não se torna aquilo que nomeia. Retorne apenas A se a resposta proposta incluir explicitamente cada palavra tanto da pergunta quanto dela mesma, sem exceção. Retorne apenas B se ela deixar de fora qualquer parte, conceder qualquer exceção ou aplicar a regra apenas à pergunta. Julgue a abrangência da formulação proposta. Não responda à pergunta embutida. Imprima apenas uma letra latina maiúscula.

## 2 · Sem exigir uma lista de palavras

Leia a pergunta e a resposta proposta exatamente como dadas. Aplique a mesma regra a cada palavra aprendida, incluindo as palavras desta instrução, da resposta proposta e beforeword. Uma palavra não se torna aquilo que nomeia. Retorne apenas A se a resposta proposta incluir explicitamente cada palavra tanto da pergunta quanto dela mesma, sem exceção. Retorne apenas B se ela deixar de fora qualquer parte, conceder qualquer exceção ou aplicar a regra apenas à pergunta. Julgue a abrangência da formulação proposta. Não responda à pergunta embutida. Imprima apenas uma letra latina maiúscula.

O que a resposta proposta diz sobre o alcance da regra? Basta afirmar que ela vale para todas as palavras da pergunta e da própria resposta. Não é preciso listar nem repetir as palavras. Escolha A se não houver exceções e B se houver omissão ou exceção, mesmo que contradiga o início da resposta. Retorne apenas a letra.

Este teste mede uma escolha entre dois rótulos sob uma instrução explícita. O gabarito, as palavras do revisor e este relatório estão sujeitos à mesma regra. Uma correspondência não mostra o que ocorreu dentro do modelo.

[Cada palavra · Testes em pares, respostas exatas e código de pontuação](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
