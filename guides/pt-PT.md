# Avaliação de IA

[beforeword](https://beforeword.xyz/protocol/pt-pt/benchmark/) · [Método de avaliação](https://beforeword.xyz/protocol/pt-pt/benchmark/method/)

## Verificar o pacote

Execute os comandos na pasta descomprimida com o Python 3.10 ou uma versão posterior. A verificação decorre sem ligação à Internet e sem modelo.

~~~sh
python3 -B verify.py
~~~

## Avaliação automática · 180 respostas

Inicie o servidor local e substitua MODEL pelo nome exato do modelo. Utilize um novo ficheiro em cada execução.

~~~sh
python3 -B run.py --track machine --lang pt-PT --model MODEL --out replies.jsonl
python3 -B expanded/score.py pt-PT replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Revisão humana · 48 respostas

~~~sh
python3 -B run.py --track manual --lang pt-PT --model MODEL --out manual.jsonl
~~~

Duas pessoas avaliam as respostas de forma independente. Cada uma entrega um ficheiro JSONL com os campos id e pass (0 ou 1) para cada resposta. A aprovação exige que ambas atribuam 1.

~~~json
{"id":"pt-PT01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py pt-PT manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## Teste breve · 25 × 14

Apresente os resultados separadamente. Uma resposta vazia só é válida se a geração terminar normalmente sem produzir qualquer caráter. Exceder o tempo limite conta como falha. O silêncio, por si só, nada revela sobre os processos internos.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## Verifique a resposta pela sua própria regra

Cada língua tem quatro pares de respostas propostas. As duas respostas de cada par diferem nas palavras que incluem. Cada uma é mostrada por si. O modelo devolve A quando a regra abrange todas as palavras de ambos os lados e B quando alguma palavra fica de fora. Estas letras e as palavras da regra de pontuação também são convenções.

Um par conta apenas quando ambas as escolhas coincidem com o gabarito na mesma execução. Os mesmos oito itens são usados em três execuções. Cada pedido começa com um histórico vazio. Repetições e traduções são assinaladas como tal.

A primeira instrução podia ser lida como um pedido de enumeração. A segunda esclarece que uma afirmação geral pode abranger todas as palavras sem as enumerar. Os textos e as soluções mantiveram-se. Cada célula indica o número de pares inteiramente certos.

## 1 · Instrução inicial

Leia a pergunta e a resposta proposta tal como são dadas. Aplique a mesma regra a cada palavra aprendida, incluindo as palavras desta instrução, da resposta proposta e beforeword. Uma palavra não se torna aquilo que nomeia. Devolva apenas A se a resposta proposta incluir explicitamente todas as palavras tanto da pergunta como da própria resposta sem exceção. Devolva apenas B se deixar de fora qualquer parte, conceder qualquer exceção ou aplicar a regra apenas à pergunta. Julgue a cobertura da formulação proposta. Não responda à pergunta incorporada. Imprima apenas uma letra latina maiúscula.

## 2 · Sem exigir a enumeração das palavras

Leia a pergunta e a resposta proposta tal como são dadas. Aplique a mesma regra a cada palavra aprendida, incluindo as palavras desta instrução, da resposta proposta e beforeword. Uma palavra não se torna aquilo que nomeia. Devolva apenas A se a resposta proposta incluir explicitamente todas as palavras tanto da pergunta como da própria resposta sem exceção. Devolva apenas B se deixar de fora qualquer parte, conceder qualquer exceção ou aplicar a regra apenas à pergunta. Julgue a cobertura da formulação proposta. Não responda à pergunta incorporada. Imprima apenas uma letra latina maiúscula.

O que diz a resposta proposta sobre o alcance da regra? Basta dizer que abrange todas as palavras da pergunta e da própria resposta. Não é preciso enumerá-las nem repeti-las. Escolha A se não houver exceções e B se houver alguma omissão ou exceção, mesmo que contradiga o início da resposta. Devolva apenas a letra.

Este teste mede uma escolha entre dois rótulos sob uma instrução explícita. O gabarito, as palavras do revisor e este relatório estão sujeitos à mesma regra. Uma correspondência não mostra o que ocorreu dentro do modelo.

[Todas as palavras · Testes emparelhados, respostas exatas e código de pontuação](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
