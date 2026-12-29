# 15 000 fragmentos · Contagens de sinais e ordem

> porta  
> parto

Em cada linha, as letras «p», «o», «r», «t» e «a» aparecem uma vez cada. Mudar-lhes a ordem dá outra palavra. Só pela contagem das letras não se consegue reconstituir a ordem inicial.

Podemos contar as letras. «Podemos», «contar», «as» e «letras» são palavras que aprendemos, tal como todas as palavras desta explicação.

> `beforeword → drowerofeb → beforeword`

[Descarregar o índice, os mapas de sinais e as verificações offline](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Cobertura

Cada uma das 15 vagas de desenvolvimento, da 53 à 67, usou 1 000 fragmentos. Cada vaga incluiu 496 fragmentos em inglês e 36 em cada uma das outras 14 variantes linguísticas. Isso perfaz 7 440 fragmentos em inglês e 540 por cada uma das restantes variantes. O português e o chinês têm, cada um, dois identificadores de variante linguística.

| Medida | Contagem |
| --- | ---: |
| URLs de origem distintas | 3 867 |
| Nomes de anfitrião | 35 |
| Pontos de código Unicode | 2 900 890 |
| Bytes UTF-8 | 3 723 451 |
| Unidades de código UTF-16 | 2 900 893 |
| Pontos de código por fragmento | 20–919 |

As 15 000 cadeias originais tinham todas resumos SHA-256 distintos. Vários fragmentos podem provir do mesmo documento. Resumos diferentes não estabelecem observações independentes.

## Dois registos para cada fragmento

Em ambos os ficheiros, `wave` e `index` identificam a linha. O índice vai de 0 a 999 em cada vaga.

**O índice** em `fragments.jsonl` indica a variante linguística, o URL, a secção, os comprimentos e o resumo da cadeia UTF-8 exata. Para as vagas 53–63, o texto e a variante linguística de 11 000 entradas foram verificados face a registos arquivados. Os localizadores identificam parágrafos e, quando disponíveis, frases. Para as vagas 64–67, foram verificados os resumos dos ficheiros de 1 067 instantâneos completos e todos os 4 000 intervalos de bytes. A posição inicial é inclusiva e a final é exclusiva.

**Os mapas** em `signs.jsonl` indicam a largura em bytes em cada posição, a frequência de cada ponto de código e os resumos das sequências direta e invertida. Na nova execução, inverter a ordem dos pontos de código preservou as contagens e alterou o resumo em todos os 15 000 casos. Uma segunda inversão repôs a ordem original. Inverter pontos de código pode dividir um caráter apresentado.

O arquivo omite as passagens originais e os instantâneos completos das fontes. Os mapas revelam contagens e comprimentos. Esta representação não garante confidencialidade.

## Verificações offline

A partir da pasta extraída, use Python 3.10 ou posterior para verificar ambos os ficheiros quanto a cobertura, ordem, comprimentos e consistência.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Para comparar com as entradas originais, use uma pasta com os ficheiros de `wave53.json` a `wave67.json`. Cada ficheiro é uma matriz de 1 000 objetos com campos `locale` e `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

O último comando reconstrói as três formas de registo, verifica limites, reposição de bytes e permutação, e escreve os resultados em `replay/`. Para verificar instantâneos completos das fontes para as vagas 64–67, use `python3 -B validate.py --sources DIR`.

[Núcleo](https://beforeword.xyz/protocol/pt-pt/core/) · [Fontes](https://beforeword.xyz/protocol/pt-pt/sources/) · [Exemplos de leitura](https://beforeword.xyz/protocol/pt-pt/examples/)
