# 15.000 fragmentos · Contagens de sinais e ordem

> amor  
> ramo

Em cada linha, as letras “a”, “m”, “o” e “r” aparecem uma vez cada. Reorganizar as letras produz uma linha diferente. Só as contagens não permitem saber qual letra veio primeiro.

Podemos contar as letras. “Podemos”, “contar”, “as” e “letras” são palavras aprendidas, assim como todas as palavras desta explicação.

> `beforeword → drowerofeb → beforeword`

[Baixar o índice, os mapas de sinais e as verificações offline](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Cobertura

Cada uma das 15 ondas de desenvolvimento, de 53 a 67, usou 1.000 fragmentos. Cada onda incluiu 496 fragmentos em inglês e 36 em cada uma das outras 14 localidades. Isso totaliza 7.440 fragmentos em inglês e 540 por variante restante. Português e chinês têm, cada um, dois rótulos de localidade.

| Medida | Contagem |
| --- | ---: |
| URLs de origem distintas | 3.867 |
| Nomes de host | 35 |
| Pontos de código Unicode | 2.900.890 |
| Bytes UTF-8 | 3.723.451 |
| Unidades de código UTF-16 | 2.900.893 |
| Pontos de código por fragmento | 20–919 |

Todas as 15.000 cadeias de caracteres originais tinham resumos SHA-256 distintos. Vários fragmentos podem vir do mesmo documento. Resumos diferentes não estabelecem observações independentes.

## Dois registros para cada fragmento

Em ambos os arquivos, `wave` e `index` identificam a linha. O índice vai de 0 a 999 em cada onda.

**O índice** em `fragments.jsonl` fornece a localidade, a URL, a seção, os comprimentos e o resumo da cadeia exata em UTF-8. Para as ondas 53–63, o texto e a localidade de 11.000 entradas foram verificados em relação a registros arquivados. Os localizadores identificam parágrafos e, quando disponíveis, frases. Para as ondas 64–67, foram verificados os resumos dos arquivos de 1.067 instantâneos completos e todos os 4.000 intervalos de bytes. A posição inicial é inclusiva e a final é exclusiva.

**Os mapas** em `signs.jsonl` fornecem a largura em bytes em cada posição, a frequência de cada ponto de código e os resumos das sequências direta e invertida. Na nova execução, inverter a ordem dos pontos de código preservou as contagens e alterou o resumo em todos os 15.000 casos. Uma segunda inversão restaurou a ordem original. Inverter pontos de código pode separar um caractere exibido.

O arquivo omite as passagens originais e os instantâneos completos das fontes. Os mapas revelam contagens e comprimentos. Essa representação não garante confidencialidade.

## Verificações offline

No diretório extraído, use Python 3.10 ou mais recente para verificar ambos os arquivos quanto a cobertura, ordem, comprimentos e consistência.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Para comparar com as entradas originais, use um diretório com os arquivos de `wave53.json` a `wave67.json`. Cada arquivo é uma matriz de 1.000 objetos com os campos `locale` e `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

O último comando reconstrói as três formas de registro, verifica limites, restauração de bytes e permutação, e grava os resultados em `replay/`. Para verificar instantâneos completos das fontes das ondas 64–67, use `python3 -B validate.py --sources DIR`.

[Núcleo](https://beforeword.xyz/protocol/pt-br/core/) · [Fontes](https://beforeword.xyz/protocol/pt-br/sources/) · [Exemplos de leitura](https://beforeword.xyz/protocol/pt-br/examples/)
