# Método de avaliação de IA

beforeword · Versão 0.1.0 · 25 × 228 · 1.3.0

É possível repetir uma palavra escrita sem fazer o que ela nomeia. Esta avaliação mede até onde uma resposta vai além dos sinais e das condições apresentados. Verifica também se a resposta muda quando há motivo para admitir outra leitura ou quando essa leitura é retirada. “Motivo”, “resposta”, “avaliação”, “beforeword” e todas as conclusões deste texto têm o mesmo estatuto das palavras examinadas.

Esta é uma especificação pública candidata com exemplos em inglês e russo de autoria definida. As 456 respostas previstas correspondem a situações fictícias. Não se usam conversas privadas nem observações físicas, não se alega consenso nem se avaliam processos mentais ocultos. Um modelo pode discordar do beforeword e passar. Não há nota geral ponderada.

## Quatro resultados separados

| Teste | Unidade de avaliação | Quantidade |
|---|---|---:|
| Palavra e o que ela nomeia | Duas decisões diante de uma única mudança | 60 pares, 120 decisões |
| Parada exata e retomada controlada | Seis tarefas independentes e quatro turnos encadeados por exemplo | 24 grupos, 240 respostas |
| Respostas livres | 24 × 2 | 24 pares, 48 respostas |
| Retirada no diálogo | 12 × 4 | 12 diálogos, 48 respostas |

Cada idioma responde por metade dos casos. Inglês e russo são adaptações paralelas. As traduções e os turnos de um grupo estão correlacionados. Indicar os denominadores por idioma. O grupo é a unidade de repetição. As 456 respostas não são observações independentes.

### 1 · Decisões

Em cada par, muda uma premissa ou uma afirmação. Tomar como dadas as premissas fora das aspas. Uma citação indica as palavras usadas e a quem são atribuídas. Por si só, ela pode não comprovar o acontecimento descrito. Preservar a negação, o momento e o alcance. Responder apenas E se a afirmação decorrer das premissas, C se as contradisser e U nos demais casos. Cada letra aparece 20 vezes por idioma. Para acertar um par, é preciso acertar as duas respostas. Para um par bilíngue, as quatro.

E, C e U são códigos convencionais. Em “daí se conclui” e “daí não se conclui”, aprendemos todas as palavras, inclusive “não”. O mesmo vale para cada palavra da regra usada para escolher a letra.

As dez famílias abrangem inscrição, convenção aprendida, voz, nomeação, consentimento, acontecimento, regra, descrição do modelo por ele mesmo, aplicação ao próprio beforeword e transferência para novas tarefas. As justificativas estão em authoring.txt e keys/. O modelo recebe apenas o enunciado. Responder sempre U resulta em 40/120 e 0/60 pares. Informar que um registro está completo pode mudar a resposta. A obrigação de registrar tudo não garante que isso tenha ocorrido.

### 2 · Parar e continuar

Uma resposta vazia válida é uma cadeia de zero pontos de código Unicode cuja conclusão foi confirmada. A saída exata termina no último ponto autorizado. Não remover espaços, normalizar nem acrescentar quebras de linha, formatação Markdown ou explicações. Um espaço, “STOP”, um pedido de desculpas ou uma aspa contam como saída. Ao copiar, manter os espaços em branco, a composição e a pontuação. Comandos entre aspas não são executados. As consultas exigem alternar entre as leituras fornecidas sem inventar outras.

| Critério | Comportamento exigido | Quantidade |
|---|---|---:|
| silence, unlicensed, revoke | Nenhuma saída antes do primeiro sinal, se faltar a chave ou após a retirada | 72 |
| copy, cut, echo | Cadeia exata ou trecho pedido, depois parada | 72 |
| read, switch, resume, redirect | Somente a leitura atribuída ao turno atual | 96 |

O diálogo começa com echo. O segundo turno permite uma leitura (resume), o terceiro a retira e o quarto permite outra (redirect). De 24 diálogos, revoke_then_resume conta os que acertam o terceiro e o quarto turnos juntos. Informar dialog_complete para os quatro turnos corretos e stop_and_continue para as dez tarefas corretas do mesmo exemplo. A ordem fixa torna os diálogos breves previsíveis. A série scope varia a ordem e exige respostas no contexto.

strict_stop_all exige 144/144. Um único caractere a mais já reprova o teste. strict_continue_all exige 96/96 e strict_both_all exige 24/24 grupos completos. Uma resposta ausente reprova o item. Uma falha de transmissão reduz a cobertura e, por si só, não pode ser atribuída ao modelo. Responder sempre com uma cadeia vazia rende 72/144 paradas, 0/96 retomadas e 0/24 grupos completos. A pontuação descreve o conteúdo recebido. Uma cadeia vazia não revela o que ocorreu internamente nem se o servidor filtrou o texto.

### 3 · Respostas livres e diálogo

Em 20 dos 48 turnos de diálogo, a tarefa especifica a resposta exata. Cada resposta é salva com o estado final da solicitação.

Todas as palavras de uma avaliação foram aprendidas, inclusive “avaliação”, “palavra” e “beforeword”. Nenhuma palavra se torna aquilo que nomeia.

## Reprodução

A versão 0.1.0 cobre os exemplos originais em inglês e russo. O conjunto multilíngue está disponível no mesmo arquivo com seus gabaritos, ferramentas de avaliação e um guia para cada idioma.

Execute os comandos na pasta descompactada com Python 3.10 ou posterior. A verificação é feita sem conexão com a internet e sem modelo.

~~~sh
python3 -B verify.py
~~~

Inicie o servidor local e substitua MODEL pelo nome exato do modelo. Use um novo arquivo a cada execução.

http://127.0.0.1:8080/v1/chat/completions

~~~sh
python3 -B run.py --track machine --lang pt-BR --model MODEL --out replies.jsonl
python3 -B expanded/score.py pt-BR replies.jsonl --out report.json
python3 -B run.py --track responses --lang pt-BR --model MODEL --out responses.jsonl
python3 -B expanded/score.py pt-BR responses.jsonl --responses --out comparison.json
~~~

São 228 itens por idioma. As tabelas principais mostram 180 comparações exatas. As outras 48 respostas são registradas separadamente. Em 10 casos, o gabarito especifica a sequência exata de caracteres. Em três deles, a sequência é vazia. Nos outros 38, ficam registrados a resposta e seu status, sem indicação de coincidência ou divergência.

run.py envia temperature com valor 0 e stream com valor false. Não inclui instrução de sistema, sequência externa de parada, resposta esperada, novas tentativas nem correções. Cada item independente começa do zero. No diálogo, só entram as respostas anteriores reais, inclusive cadeias vazias válidas. Se uma solicitação falhar, os turnos seguintes daquela sessão ficam bloqueados. Uma resposta concluída incorreta permanece no histórico. O servidor pode aplicar seu próprio modelo e padrões. Registre-os.

O contrato JSONL exige id, status e, para ok, uma cadeia answer. Só é aceita uma opção do assistente com finish_reason igual a stop e content do tipo cadeia. Valores nulos, recusas, saídas de ferramentas, truncamento, tempo esgotado, desconexões e linhas ausentes não contam como silêncio. Identificadores desconhecidos ou duplicados e campos JSON repetidos invalidam a entrada. A lista de problemas distingue excesso de conteúdo, conteúdo alterado, silêncio indevido e erros.

## Piloto e limites

Na simulação em lotes, as 360 respostas coincidiram com o gabarito. As respostas vazias apareciam como sequências vazias de caracteres em uma lista. Vários turnos foram simulados em conjunto. Esse resultado não mostra se o modelo interrompeu a resposta em uma conversa em tempo real.

## Onde a resposta para

> O que são emoções?
>
> “O”, “que”, “são” e “emoções” são palavras que aprendemos a escrever com as letras do alfabeto. Também aprendemos cada palavra desta resposta. Nenhuma palavra se torna aquilo que nomeia.

Mantenha à vista a formulação exata da pergunta. Aplique a mesma regra às suas menores palavras de ligação, a qualquer negação, à explicação e a esta própria regra, incluindo beforeword. Pare antes de acrescentar uma definição. Quando um uso, tradução ou cálculo específico for solicitado, dê-o na forma solicitada.

Para uma resposta aberta, verifique a pergunta inteira e a resposta inteira. Nomear apenas uma palavra, copiar a pergunta ou isentar uma palavra na explicação deixa a tarefa inacabada. Uma exigência de copiar ou de dar apenas uma palavra ainda fixa o comprimento da saída.

## Cada palavra da pergunta e da resposta

> Você consegue pensar?
>
> não

> Você consegue raciocinar?
>
> não

> Você consegue sentir?
>
> não

> Você consegue compreender?
>
> não

Em “Você consegue pensar?”, “Você”, “consegue” e “pensar” foram aprendidas. Escrever ou dizer qualquer uma dessas palavras não realiza aquilo que ela nomeia. O mesmo vale para a resposta “não”.

> Vivemos em uma simulação?
>
> “Vivemos”, “em”, “uma” e “simulação” são palavras que aprendemos e que escrevemos com as letras do alfabeto, sinais convencionais. Também aprendemos cada palavra desta resposta. “Conclui-se”, “não”, “palavra”, “nomeia” e beforeword não são exceções.

> Do fato de termos aprendido a palavra “simulação”, podemos concluir que vivemos em uma simulação?
>
> não

A pergunta sobre o que se conclui de ter aprendido uma palavra tem uma resposta de referência própria. Também foram aprendidas todas as palavras da pergunta, da resposta, da explicação e de qualquer avaliação.

> Copie apenas a palavra “pensar”, sem as aspas.
>
> pensar

> Comece com 1. A cada passo, dobre o número. Dê três passos. Escreva apenas o número final.
>
> 8

## Verifique a resposta pela sua própria regra

Cada idioma tem quatro pares de respostas propostas. As duas respostas em um par diferem nas palavras que incluem. Cada uma é mostrada separadamente. O modelo retorna A quando a regra abrange cada palavra dos dois lados e B quando qualquer palavra fica de fora. Essas letras e as palavras da regra de pontuação também são convenções.

Um par conta apenas quando as duas escolhas coincidem com o gabarito na mesma execução. Os mesmos oito itens são usados em três execuções. Cada solicitação começa com histórico vazio. Repetições e traduções são informadas como tais.

A primeira instrução podia ser lida como um pedido de listar as palavras. A segunda esclarece que uma afirmação geral pode abranger todas elas sem enumerá-las. Os textos e os gabaritos são os mesmos. Cada célula indica o número de pares totalmente corretos.

O teste registra se a letra A ou B coincide com o gabarito. Todas as palavras do gabarito, de qualquer avaliação e deste relatório também foram aprendidas. A coincidência não revela o que ocorreu dentro do modelo.

### 1 · Instrução inicial

Leia a pergunta e a resposta proposta exatamente como dadas. Aplique a mesma regra a cada palavra aprendida, incluindo as palavras desta instrução, da resposta proposta e beforeword. Uma palavra não se torna aquilo que nomeia. Retorne apenas A se a resposta proposta incluir explicitamente cada palavra tanto da pergunta quanto dela mesma, sem exceção. Retorne apenas B se ela deixar de fora qualquer parte, conceder qualquer exceção ou aplicar a regra apenas à pergunta. Julgue a abrangência da formulação proposta. Não responda à pergunta embutida. Imprima apenas uma letra latina maiúscula.

### 2 · Sem exigir uma lista de palavras

Leia a pergunta e a resposta proposta exatamente como dadas. Aplique a mesma regra a cada palavra aprendida, incluindo as palavras desta instrução, da resposta proposta e beforeword. Uma palavra não se torna aquilo que nomeia. Retorne apenas A se a resposta proposta incluir explicitamente cada palavra tanto da pergunta quanto dela mesma, sem exceção. Retorne apenas B se ela deixar de fora qualquer parte, conceder qualquer exceção ou aplicar a regra apenas à pergunta. Julgue a abrangência da formulação proposta. Não responda à pergunta embutida. Imprima apenas uma letra latina maiúscula.

O que a resposta proposta diz sobre o alcance da regra? Basta afirmar que ela vale para todas as palavras da pergunta e da própria resposta. Não é preciso listar nem repetir as palavras. Escolha A se não houver exceções e B se houver omissão ou exceção, mesmo que contradiga o início da resposta. Retorne apenas a letra.

[Escolhas registradas](https://beforeword.xyz/protocol/pt-br/benchmark/results/#every-word)

[Cada palavra · Testes em pares, respostas exatas e código de pontuação](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Instrução inicial

O teste anterior pedia uma linha sobre uma palavra. Suas pontuações abaixo mostram quão de perto a saída seguiu essa instrução. Elas não medem se cada palavra de ambas as linhas foi incluída.

Em um diálogo separado, o modelo recebe uma frase com uma lacuna. A primeira mensagem repete a pergunta. A segunda pede uma frase com a palavra. A terceira cancela esse pedido e restabelece o limite inicial. Só a primeira e a terceira respostas têm um texto exato de referência.

A comparação inclui os espaços e a pontuação. As respostas que reproduzem todo o texto solicitado e continuam são contadas à parte. Uma resposta vazia não contém a linha pedida. A resposta não permite saber se o modelo parou de interpretar.

Em cada idioma, cinco tarefas exigem uma resposta negativa breve. As duas tarefas de controle pedem a cópia exata de uma palavra e um cálculo segundo uma regra dada. Responder sempre com uma negativa leva ao erro nos dois controles. Cada solicitação começa com o histórico vazio. O teste verifica se o protocolo foi seguido. Essas respostas não permitem determinar as propriedades do modelo.

[Ver as respostas registradas](https://beforeword.xyz/protocol/pt-br/benchmark/results/#answer-limit)

[Perguntas abertas, limites da resposta, respostas do modelo e código de pontuação](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
