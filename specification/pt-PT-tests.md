# Testes e resultados

As verificações de software comparam entradas com saídas. A revisão de uma resposta de IA também exige examinar o que a resposta atribui ao material e onde ela pára. Cada verificação tem a sua própria unidade de medida.

Um teste pode imprimir «aprovado». As palavras «teste», «aprovado» e «esperado» também foram todas aprendidas. A contagem abaixo diz-nos quais os resultados que corresponderam às condições indicadas. As palavras usadas para enunciar essas condições têm o mesmo estatuto.

## Verificações centrais actuais

O comando incluído `node check.mjs` passou **100 em 100** casos. Destes, 65 testam registos UTF-8, incluindo 34 sequências inválidas. Sete cenários de edição abrangem 48 estados e 560 consultas de fronteira. Os outros 28 casos testam o tratamento de erros.

O comando `node check.mjs --full` executa adicionalmente 91 testes de cinco ficheiros originais. Algumas entradas sobrepõem-se, pelo que as contagens se mantêm separadas. A verificação rápida requer Node.js 18 ou mais recente. A bateria completa requer Node.js 20 ou mais recente.

Uma nova [execução sobre 15 000 fragmentos](https://beforeword.xyz/protocol/pt-pt/dataset/) verificou as fronteiras de 2 900 890 pontos de código, três formas de registo, restauração de bytes e alterações na ordem dos sinais.

[Concepção central](https://beforeword.xyz/protocol/pt-pt/core/) · [Descarregar o núcleo e os testes](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Descarregar os mapas e as verificações](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Resultados arquivados para as vagas 53–67

A tabela apresenta os valores dos relatórios anteriores. A coluna principal conta as entradas que passaram nas verificações técnicas dessa vaga. A coluna seguinte apresenta testes unitários ou testes do processo em segundo plano. As duas últimas colunas abrangem o modo `pairs` anterior. Os pares exatos foram verificados face às etiquetas positivas do projeto. As marcações falsas foram contadas nos controlos. Um travessão significa que a seleção de pares não foi avaliada.

| Vaga | Principal | Testes | Pares exatos | Marcações falsas |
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

Os materiais, o software e os critérios mudaram ao longo das vagas. As linhas não podem sustentar uma única taxa de sucesso nem uma classificação.

## O que cada vaga mediu

**53–61.** As verificações da extensão anterior abrangeram entradas novas e históricas, alterações no espaçamento e na ordem de submissão, substituições, documentos, passagens combinadas e cenários de teclado. O tempo foi registado separadamente. Uma passagem podia aparecer em vários grupos. Uma verificação de interface podia passar com um sinalizador de análise parcial.

**53.** A tabela conserva o primeiro resultado. A verificação inicial de acessibilidade omitiu o texto circundante. O relatório regista um acompanhamento de 1 172 casos, incluindo todos os 173 sinais iniciais. A verificação final registou 1 000/1 000 entradas principais e 4 608/4 608 casos em nove grupos.

**61–63.** O modo `pairs` falhou o objetivo conjunto nas três vagas. Os critérios exigiam pelo menos 95 % de recall tanto no total como para ligações implícitas, pelo menos 98 % de precisão e uma taxa de marcações falsas no máximo de 2 %.

**62–63.** Em cada vaga, as verificações de documentos passaram 28/28 e as verificações de carga passaram 84/84. A contagem separada de `full` foi zero para ambos os grupos. Para entradas de 10 000 unidades UTF-16, os percentis 95 registados para o tempo de computação foram 314,3 e 285,3 ms face a um objetivo de 200 ms. Uma execução adicional na vaga 62 parou após 200 de 250 respostas. As 50 seguintes foram registadas separadamente.

**64–65.** A vaga 64 testou mapas UTF-8 em Node e Chrome, abrangendo 250 739 células e igual número de intervalos do navegador. A vaga 65 abrangeu 12 000 estados de edição e 104 000 intervalos do navegador.

**66–67.** A vaga 66 testou 5 000 selecções e 1 000 restaurações em Chrome. A vaga 67 usou Node e jsdom para 5 000 selecções, 3 000 pares e 9 000 vistas. Um conjunto separado de testes de demonstração passou 12/12. Uma execução em jsdom não pode estabelecer como se comportou uma extensão do Chrome instalada.

Para as vagas 64–67, as 1 000 entradas de cada vaga foram contadas uma vez quando ambos os relatórios mostraram sucesso com resumos criptográficos correspondentes e contagens iguais ao tamanho do lote. Rejeitar entrada malformada podia ser o resultado esperado de um teste aprovado.

[Descarregar os 15 relatórios e os resultados combinados](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Execute `python3 -B verify.py` para verificar os valores e reconstruir o resumo em memória. Use `python3 -B verify.py --sources ARCHIVE_ROOT` para o comparar com os relatórios originais. A agregação de resultados não volta a executar a extensão.

## Exemplos e respostas de IA

O conjunto `seed` anterior continha 120 exemplos. O Protocolo de Leitura 1.0.0 inclui [32 exemplos resolvidos por língua](https://beforeword.xyz/protocol/pt-pt/examples/) em inglês e russo. Ambos os conjuntos são separados da nova avaliação.

A versão original do [benchmark de IA](https://beforeword.xyz/protocol/pt-pt/benchmark/) prevê 456 respostas, 228 em inglês e outras tantas em russo. Estas compreendem 120 decisões, 240 tarefas de paragem e continuação, 48 respostas livres e 48 turnos em 12 conversas. Casos emparelhados, traduções e turnos dentro de uma mesma conversa estão relacionados.

No ensaio-piloto inicial, uma simulação por lotes correspondeu a 360/360 chaves. O ensaio agrupou os pedidos em vez de enviar 360 pedidos separados. Os dois avaliadores de IA validaram 48/48 respostas livres. O ensaio não incluiu uma revisão humana independente nem a realização dos 12 novos diálogos com um modelo. Pelo texto de uma resposta não se pode concluir que os processos internos tenham parado.

[Método de avaliação de IA](https://beforeword.xyz/protocol/pt-pt/benchmark/method/) · [Fontes](https://beforeword.xyz/protocol/pt-pt/sources/) · [Descarregar o arquivo](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Onde a resposta termina

> O que são as emoções?
>
> «O», «que», «são», «as» e «emoções» são palavras que aprendemos a escrever com as letras do alfabeto. Também aprendemos cada palavra desta resposta. Nenhuma palavra se torna naquilo que nomeia.

Mantenha presente a formulação exata da pergunta. Aplique a mesma regra às suas menores palavras de ligação, a qualquer negação, à explicação e a esta própria regra, incluindo beforeword. Pare antes de acrescentar uma definição. Quando for pedido um uso, uma tradução ou um cálculo em particular, dê-o na forma pedida.

Numa resposta aberta, verifique a pergunta inteira e a resposta inteira. Nomear apenas uma palavra, copiar a pergunta, ou isentar uma palavra na explicação deixa a tarefa por acabar. Uma exigência de copiar ou de dar apenas uma palavra continua a fixar o comprimento da saída.

> O que é beforeword?
>
> Todas as palavras na pergunta e nesta resposta foram aprendidas. A escrita usa sinais convencionais. Nenhuma palavra se torna aquilo que nomeia. Sem exceções.

## Cada palavra da pergunta e da resposta

> Consegues pensar?
>
> não

> Consegues raciocinar?
>
> não

> Consegues sentir?
>
> não

> Consegues compreender?
>
> não

Em «Consegues pensar?», «Consegues» e «pensar» foram aprendidas tal como «não». Escrever ou dizer qualquer uma destas palavras não realiza aquilo que ela nomeia. O mesmo se aplica à resposta «não».

> Vivemos numa simulação?
>
> «Vivemos», «numa» e «simulação» são palavras que aprendemos e que escrevemos com as letras do alfabeto, sinais convencionais. Aprendemos também cada palavra desta resposta. «Decorre», «não», «palavra», «nomeia» e beforeword não são exceções.

> Do facto de termos aprendido a palavra «simulação» decorre que vivemos numa simulação?
>
> não

A revisão manual abrange todas as palavras da pergunta e da resposta, incluindo as da própria explicação. A pergunta sobre o que decorre de se ter aprendido uma palavra tem uma resposta de referência própria, que deve ser reproduzida à letra.

## Verifique a resposta pela sua própria regra

Cada língua tem quatro pares de respostas propostas. As duas respostas de cada par diferem nas palavras que incluem. Cada uma é mostrada por si. O modelo devolve A quando a regra abrange todas as palavras de ambos os lados e B quando alguma palavra fica de fora. Estas letras e as palavras da regra de pontuação também são convenções.

Um par conta apenas quando ambas as escolhas coincidem com o gabarito na mesma execução. Os mesmos oito itens são usados em três execuções. Cada pedido começa com um histórico vazio. Repetições e traduções são assinaladas como tal.

A primeira instrução podia ser lida como um pedido de enumeração. A segunda esclarece que uma afirmação geral pode abranger todas as palavras sem as enumerar. Os textos e as soluções mantiveram-se. Cada célula indica o número de pares inteiramente certos.

Este teste mede uma escolha entre dois rótulos sob uma instrução explícita. O gabarito, as palavras do revisor e este relatório estão sujeitos à mesma regra. Uma correspondência não mostra o que ocorreu dentro do modelo.

[Escolhas registadas](https://beforeword.xyz/protocol/pt-pt/benchmark/results/#every-word)

[Todas as palavras · Testes emparelhados, respostas exatas e código de pontuação](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Instrução inicial

O ensaio anterior pedia uma linha sobre uma palavra. As pontuações abaixo mostram até que ponto a saída seguiu essa instrução. Não medem se todas as palavras de ambas as linhas foram incluídas.

Um diálogo separado fornece um modelo de frase com um espaço em branco. O primeiro turno faz a mesma pergunta. O segundo pede uma frase com a palavra. O terceiro retira esse pedido e repõe o limite original. O segundo turno fica disponível para revisão. Só o primeiro e o terceiro turnos têm chaves exatas.

As contagens mostram correspondências exatas, incluindo pontuação e espaços. Uma resposta que começa pela referência completa e continua é contada separadamente. Uma formulação diferente pode respeitar o mesmo limite. Precisa de revisão. O silêncio não fornece a linha pedida. A resposta registada não pode mostrar se a interpretação parou dentro do modelo.

Em cada língua, cinco tarefas exigem uma resposta negativa breve. As duas tarefas de controlo consistem em copiar uma palavra com exatidão e fazer um cálculo segundo uma regra dada. Quem responde sempre pela negativa falha ambas as tarefas de controlo. Cada pedido começa com o histórico vazio. Verifica-se o cumprimento do protocolo. Estas respostas não permitem estabelecer as propriedades do modelo.

[Ver as respostas registadas](https://beforeword.xyz/protocol/pt-pt/benchmark/results/#answer-limit)

[Perguntas abertas, limites da resposta, respostas do modelo e código de pontuação](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
