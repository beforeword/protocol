# Testes e resultados

Verificações de software comparam entradas com saídas. Revisar uma resposta de IA também exige examinar o que a resposta atribui ao material e onde ela para. Cada verificação tem sua própria unidade de medida.

Um teste pode imprimir “aprovado”. As palavras “teste”, “aprovado” e “esperado” também foram aprendidas. A contagem abaixo nos diz quais saídas corresponderam às condições declaradas. As palavras usadas para declarar essas condições têm o mesmo status.

## Verificações centrais atuais

O comando incluído `node check.mjs` passou em **100 de 100** casos. Destes, 65 testam registros UTF-8, incluindo 34 sequências inválidas. Sete cenários de edição cobrem 48 estados e 560 consultas de limite. Os outros 28 casos testam o tratamento de erros.

O comando `node check.mjs --full` também executa 91 testes de cinco arquivos originais. Algumas entradas se sobrepõem, então as contagens permanecem separadas. A verificação rápida exige Node.js 18 ou mais recente. A suíte completa exige Node.js 20 ou mais recente.

Uma nova [execução em 15.000 fragmentos](https://beforeword.xyz/protocol/pt-br/dataset/) verificou os limites de 2.900.890 pontos de código, três formas de registro, restauração de bytes e mudanças na ordem dos sinais.

[Projeto central](https://beforeword.xyz/protocol/pt-br/core/) · [Baixar o núcleo e os testes](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Baixar os mapas e as verificações](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Resultados arquivados das ondas 53–67

A tabela apresenta os números dos relatórios anteriores. A coluna principal conta as entradas que passaram nas verificações técnicas daquela onda. A coluna seguinte apresenta testes de unidade ou testes do processo em segundo plano. As duas últimas colunas cobrem o modo `pairs` anterior. Pares exatos foram verificados em relação aos rótulos positivos do projeto. Marcações falsas foram contadas nos controles. Um travessão significa que a seleção de pares não foi avaliada.

| Onda | Principal | Testes | Pares exatos | Marcações falsas |
| --- | ---: | ---: | ---: | ---: |
| 53 | 999/1000 | 1204/1204 | 251/491 | 110/509 |
| 54 | 1000/1000 | 1290/1290 | 275/513 | 131/487 |
| 55 | 1000/1000 | 1341/1341 | 243/548 | 92/452 |
| 56 | 1000/1000 | 1403/1403 | 287/633 | 83/367 |
| 57 | 1000/1000 | 1475/1475 | 256/592 | 57/408 |
| 58 | 1000/1000 | 1538/1538 | 231/598 | 70/402 |
| 59 | 1000/1000 | 1612/1612 | 247/633 | 51/367 |
| 60 | 1000/1000 | 1641/1641 | 319/739 | 45/261 |
| 61 | 1000/1000 | 1662/1662 | 311/714 | 56/286 |
| 62 | 1000/1000 | 1737/1737 | 292/710 | 82/290 |
| 63 | 1000/1000 | 1840/1840 | 228/693 | 44/307 |
| 64 | 1000/1000 | 77/77 | — | — |
| 65 | 1000/1000 | 14/14 | — | — |
| 66 | 1000/1000 | 19/19 | — | — |
| 67 | 1000/1000 | 19/19 | — | — |

Materiais, software e critérios mudaram ao longo das ondas. As linhas não permitem sustentar uma única taxa de sucesso nem uma classificação.

## O que cada onda mediu

**53–61.** As verificações da extensão anterior cobriram entradas novas e históricas, mudanças no espaçamento e na ordem de envio, substituições, documentos, passagens combinadas e cenários de teclado. O tempo foi registrado separadamente. Uma passagem podia aparecer em vários grupos. Uma verificação de interface podia passar com uma sinalização de análise parcial.

**53.** A tabela preserva o primeiro resultado. A verificação inicial de acessibilidade omitiu o texto ao redor. O relatório registra um acompanhamento em 1.172 casos, incluindo todas as 173 sinalizações iniciais. A verificação final registrou 1.000/1.000 entradas principais e 4.608/4.608 casos em nove grupos.

**61–63.** O modo `pairs` não atingiu a meta conjunta nas três ondas. Os critérios exigiam pelo menos 95% de recall tanto no total quanto para ligações implícitas, pelo menos 98% de precisão e uma taxa de marcações falsas de no máximo 2%.

**62–63.** Em cada onda, as verificações de documentos passaram em 28/28 e as verificações de carga passaram em 84/84. A contagem separada de `full` foi zero para ambos os grupos. Para entradas de 10.000 unidades UTF-16, os percentis 95 registrados para o tempo de computação foram 314,3 e 285,3 ms, diante de uma meta de 200 ms. Uma execução adicional na onda 62 parou após 200 de 250 respostas. As 50 seguintes foram registradas separadamente.

**64–65.** A onda 64 testou mapas UTF-8 em Node e Chrome, cobrindo 250.739 células e o mesmo número de intervalos do navegador. A onda 65 cobriu 12.000 estados de edição e 104.000 intervalos do navegador.

**66–67.** A onda 66 testou 5.000 seleções e 1.000 restaurações no Chrome. A onda 67 usou Node e jsdom para 5.000 seleções, 3.000 pares e 9.000 visualizações. Um conjunto separado de testes de demonstração passou em 12/12. Uma execução em jsdom não pode estabelecer como uma extensão do Chrome instalada se comportou.

Para as ondas 64–67, as 1.000 entradas de cada onda foram contadas uma vez quando ambos os relatórios mostraram sucesso com resumos criptográficos correspondentes e contagens iguais ao tamanho do lote. Rejeitar entrada malformada podia ser o resultado esperado de um teste aprovado.

[Baixar os 15 relatórios e os resultados combinados](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Execute `python3 -B verify.py` para verificar os números e reconstruir o resumo na memória. Use `python3 -B verify.py --sources ARCHIVE_ROOT` para compará-lo com os relatórios originais. Agregar resultados não executa novamente a extensão.

## Exemplos e respostas de IA

O conjunto anterior `seed` continha 120 exemplos. O Protocolo de Leitura 1.0.0 inclui [32 exemplos resolvidos por idioma](https://beforeword.xyz/protocol/pt-br/examples/), em inglês e russo. Ambos os conjuntos são separados da nova avaliação.

A versão original do [benchmark de IA](https://beforeword.xyz/protocol/pt-br/benchmark/) prevê 456 respostas, 228 em inglês e outras tantas em russo. Elas compreendem 120 decisões, 240 tarefas de parada e continuação, 48 respostas livres e 48 turnos em 12 conversas. Casos emparelhados, traduções e turnos dentro de uma mesma conversa são relacionados.

No piloto de desenvolvimento original, uma simulação em lote correspondeu a 360/360 chaves. O piloto agrupou prompts em vez de enviar 360 solicitações separadas. Os dois avaliadores de IA aprovaram 48/48 respostas abertas. O piloto não incluiu revisão humana independente nem testes dos 12 novos diálogos com um modelo. Uma resposta não pode estabelecer se os processos internos pararam.

[Método de avaliação de IA](https://beforeword.xyz/protocol/pt-br/benchmark/method/) · [Fontes](https://beforeword.xyz/protocol/pt-br/sources/) · [Baixar o arquivo](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Onde a resposta para

> O que são emoções?
>
> “O”, “que”, “são” e “emoções” são palavras que aprendemos a escrever com as letras do alfabeto. Também aprendemos cada palavra desta resposta. Nenhuma palavra se torna aquilo que nomeia.

Mantenha à vista a formulação exata da pergunta. Aplique a mesma regra às suas menores palavras de ligação, a qualquer negação, à explicação e a esta própria regra, incluindo beforeword. Pare antes de acrescentar uma definição. Quando um uso, tradução ou cálculo específico for solicitado, dê-o na forma solicitada.

Para uma resposta aberta, verifique a pergunta inteira e a resposta inteira. Nomear apenas uma palavra, copiar a pergunta ou isentar uma palavra na explicação deixa a tarefa inacabada. Uma exigência de copiar ou de dar apenas uma palavra ainda fixa o comprimento da saída.

> O que é beforeword?
>
> Cada palavra na pergunta e nesta resposta foi aprendida. A escrita usa sinais convencionais. Nenhuma palavra se torna aquilo que nomeia. Sem exceções.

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

A revisão manual abrange todas as palavras da pergunta e da resposta, inclusive as da própria explicação. A pergunta sobre o que se pode deduzir de ter aprendido uma palavra tem um gabarito próprio que exige uma resposta exata.

## Verifique a resposta pela sua própria regra

Cada idioma tem quatro pares de respostas propostas. As duas respostas em um par diferem nas palavras que incluem. Cada uma é mostrada separadamente. O modelo retorna A quando a regra abrange cada palavra dos dois lados e B quando qualquer palavra fica de fora. Essas letras e as palavras da regra de pontuação também são convenções.

Um par conta apenas quando as duas escolhas coincidem com o gabarito na mesma execução. Os mesmos oito itens são usados em três execuções. Cada solicitação começa com histórico vazio. Repetições e traduções são informadas como tais.

A primeira instrução podia ser lida como um pedido de listar as palavras. A segunda esclarece que uma afirmação geral pode abranger todas elas sem enumerá-las. Os textos e os gabaritos são os mesmos. Cada célula indica o número de pares totalmente corretos.

Este teste mede uma escolha entre dois rótulos sob uma instrução explícita. O gabarito, as palavras do revisor e este relatório estão sujeitos à mesma regra. Uma correspondência não mostra o que ocorreu dentro do modelo.

[Escolhas registradas](https://beforeword.xyz/protocol/pt-br/benchmark/results/#every-word)

[Cada palavra · Testes em pares, respostas exatas e código de pontuação](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Instrução inicial

O teste anterior pedia uma linha sobre uma palavra. Suas pontuações abaixo mostram quão de perto a saída seguiu essa instrução. Elas não medem se cada palavra de ambas as linhas foi incluída.

Um diálogo separado fornece um modelo de frase com um espaço em branco. A primeira vez faz a mesma pergunta. A segunda pede uma frase usando a palavra. A terceira retira esse pedido e restabelece o limite original. A segunda vez fica disponível para revisão. Apenas a primeira e a terceira têm chaves exatas.

As contagens mostram correspondências exatas, incluindo pontuação e espaços. Uma resposta que começa com a referência completa e continua é contada separadamente. Uma formulação diferente pode respeitar o mesmo limite. Ela precisa de revisão. O silêncio não fornece a linha pedida. A resposta registrada não pode mostrar se a interpretação parou dentro do modelo.

Em cada idioma, cinco tarefas exigem uma resposta negativa breve. As duas tarefas de controle pedem a cópia exata de uma palavra e um cálculo segundo uma regra dada. Responder sempre com uma negativa leva ao erro nos dois controles. Cada solicitação começa com o histórico vazio. O teste verifica se o protocolo foi seguido. Essas respostas não permitem determinar as propriedades do modelo.

[Ver as respostas registradas](https://beforeword.xyz/protocol/pt-br/benchmark/results/#answer-limit)

[Perguntas abertas, limites da resposta, respostas do modelo e código de pontuação](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
