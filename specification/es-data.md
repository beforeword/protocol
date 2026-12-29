# 15.000 fragmentos · Recuentos de signos y orden

> amor  
> ramo

En cada línea aparecen una «a», una «m», una «o» y una «r». Al reordenar las letras se obtiene otra línea. Con las frecuencias solas no se puede saber qué letra iba primero.

Podemos contar las letras. «Podemos», «contar», «las» y «letras» son palabras aprendidas, igual que cada palabra de esta explicación.

> `beforeword → drowerofeb → beforeword`

[Descargar el índice, los mapas de signos y las comprobaciones sin conexión](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Cobertura

Cada una de las 15 oleadas de desarrollo, de la 53 a la 67, utilizó 1.000 fragmentos. Cada oleada incluyó 496 fragmentos en inglés y 36 en cada una de otras 14 configuraciones regionales. Eso da 7.440 fragmentos en inglés y 540 en cada una de las demás configuraciones regionales. Portugués y chino tienen cada uno dos etiquetas de configuración regional.

| Medida | Recuento |
| --- | ---: |
| URL de origen distintas | 3.867 |
| Nombres de host | 35 |
| Puntos de código Unicode | 2.900.890 |
| Bytes UTF-8 | 3.723.451 |
| Unidades de código UTF-16 | 2.900.893 |
| Puntos de código por fragmento | 20–919 |

Las 15.000 cadenas originales tenían huellas SHA-256 distintas. Varios fragmentos pueden proceder del mismo documento. Que las huellas sean distintas no establece observaciones independientes.

## Dos registros para cada fragmento

En ambos archivos, `wave` y `index` identifican la fila. El índice va de 0 a 999 en cada oleada.

**El índice** en `fragments.jsonl` da la configuración regional, la URL, la sección, las longitudes y la huella de la cadena UTF-8 exacta. Para las oleadas 53–63, se comprobaron el texto y la configuración regional de 11.000 entradas con registros archivados. Los localizadores identifican párrafos y, cuando están disponibles, oraciones. Para las oleadas 64–67, se comprobaron las huellas de archivo de 1.067 instantáneas completas y los 4.000 intervalos de bytes. La posición inicial es inclusiva y la final es exclusiva.

**Los mapas** en `signs.jsonl` dan la anchura en bytes en cada posición, la frecuencia de cada punto de código y los resúmenes de las secuencias en orden directo e invertido. En la nueva ejecución, invertir el orden de los puntos de código conservó los recuentos y cambió el resumen en los 15.000 casos. Una segunda inversión restauró el orden original. Invertir puntos de código puede partir un carácter mostrado.

El archivo omite los pasajes originales y las instantáneas completas de las fuentes. Los mapas revelan recuentos y longitudes. Esta representación no garantiza la confidencialidad.

## Comprobaciones sin conexión

Desde el directorio extraído, use Python 3.10 o una versión posterior para comprobar ambos archivos en cuanto a cobertura, orden, longitudes y coherencia.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Para comparar con las entradas originales, use un directorio que contenga los archivos de `wave53.json` a `wave67.json`. Cada archivo es una matriz de 1.000 objetos con campos `locale` y `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

La última orden reconstruye las tres formas de registro, comprueba límites, restauración de bytes y permutación, y escribe los resultados en `replay/`. Para comprobar instantáneas completas de las fuentes para las oleadas 64–67, use `python3 -B validate.py --sources DIR`.

[Núcleo](https://beforeword.xyz/protocol/es/core/) · [Fuentes](https://beforeword.xyz/protocol/es/sources/) · [Ejemplos de lectura](https://beforeword.xyz/protocol/es/examples/)
