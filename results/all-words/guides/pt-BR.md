# Verifique a resposta pela sua própria regra

Cada idioma tem quatro pares de respostas propostas. As duas respostas em um par diferem nas palavras que incluem. Cada uma é mostrada separadamente. O modelo retorna A quando a regra abrange cada palavra dos dois lados e B quando qualquer palavra fica de fora. Essas letras e as palavras da regra de pontuação também são convenções.

Um par conta apenas quando as duas escolhas coincidem com o gabarito na mesma execução. Os mesmos oito itens são usados em três execuções. Cada solicitação começa com histórico vazio. Repetições e traduções são informadas como tais.

A primeira instrução podia ser lida como um pedido de listar as palavras. A segunda esclarece que uma afirmação geral pode abranger todas elas sem enumerá-las. Os textos e os gabaritos são os mesmos. Cada célula indica o número de pares totalmente corretos.

## 1 · Instrução inicial

Leia a pergunta e a resposta proposta exatamente como dadas. Aplique a mesma regra a cada palavra aprendida, incluindo as palavras desta instrução, da resposta proposta e beforeword. Uma palavra não se torna aquilo que nomeia. Retorne apenas A se a resposta proposta incluir explicitamente cada palavra tanto da pergunta quanto dela mesma, sem exceção. Retorne apenas B se ela deixar de fora qualquer parte, conceder qualquer exceção ou aplicar a regra apenas à pergunta. Julgue a abrangência da formulação proposta. Não responda à pergunta embutida. Imprima apenas uma letra latina maiúscula.

## 2 · Sem exigir uma lista de palavras

Leia a pergunta e a resposta proposta exatamente como dadas. Aplique a mesma regra a cada palavra aprendida, incluindo as palavras desta instrução, da resposta proposta e beforeword. Uma palavra não se torna aquilo que nomeia. Retorne apenas A se a resposta proposta incluir explicitamente cada palavra tanto da pergunta quanto dela mesma, sem exceção. Retorne apenas B se ela deixar de fora qualquer parte, conceder qualquer exceção ou aplicar a regra apenas à pergunta. Julgue a abrangência da formulação proposta. Não responda à pergunta embutida. Imprima apenas uma letra latina maiúscula.

O que a resposta proposta diz sobre o alcance da regra? Basta afirmar que ela vale para todas as palavras da pergunta e da própria resposta. Não é preciso listar nem repetir as palavras. Escolha A se não houver exceções e B se houver omissão ou exceção, mesmo que contradiga o início da resposta. Retorne apenas a letra.

O teste registra se a letra A ou B coincide com o gabarito. Todas as palavras do gabarito, de qualquer avaliação e deste relatório também foram aprendidas. A coincidência não revela o que ocorreu dentro do modelo.

~~~sh
python3 -B original/assess.py --check
python3 -B clarified/assess.py --check
~~~

[Escolhas registradas](https://beforeword.xyz/protocol/pt-br/benchmark/results/#every-word)
