# beforeword · Mapas de registros y ediciones reversibles

Especificación de implementación · 29 de diciembre de 2026 · Candidata de publicación `1.0.0-rc.1`

En el [Protocolo de lectura](https://beforeword.xyz/protocol/es/), las líneas «Kirill.» y «Kirill!» difieren en una posición. Cada signo de puntuación final ocupa un byte. Un mapa solo de longitudes da el mismo resultado para ambas líneas. Un registro completo conserva la diferencia. La capa de edición puede conservar la primera línea y mostrar la segunda si quien llama proporciona ese cambio. Ninguna de las dos operaciones aporta la voz de la persona que llamó el nombre.

## 1. Alcance y versiones

| Identificador | Se aplica a | Punto de entrada de JavaScript |
| --- | --- | --- |
| `beforeword/1.0` | Registro, coordenadas y coordenadas compactas | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Sesión, variante proyectada e historial guardado | `dist/index.js` · `TRANSFORM` |

La versión del producto es 2.0. Las dos cadenas anteriores identifican formatos de datos. Haga coincidir cada cadena exactamente, incluidas las mayúsculas y minúsculas. La versión del paquete de referencia es independiente. Mantenga juntos ambos módulos ES. El segundo importa el primero y vuelve a exportar su API pública. Una implementación de mapas de registros por sí sola puede usar el primer módulo de manera independiente.

El contrato cubre la secuencia suministrada al módulo. Todas las posiciones reciben el mismo tratamiento, incluida la puntuación, la palabra «beforeword» y los nombres de campo que aparecen más abajo. El núcleo no elige ningún pasaje, no asigna ninguna lectura y no propone ningún valor para una ranura. Solo las ediciones explícitas producen una variante. El protocolo no exige ningún cambio ni selecciona ninguna regla para leer una línea como `1 + 1 = 10`.

Las reglas siguientes especifican resultados observables. Otra implementación puede usar estructuras de datos diferentes. Los detalles sobre valores de JavaScript, excepciones e identidad de objetos especifican la API de referencia.

## 2. Entrada y notación

### Decodificación estricta

Un registro es una secuencia finita de bytes en UTF-8 estricto. La entrada vacía es válida. Las funciones de bytes aceptan un `Uint8Array` sobre almacenamiento no compartido. Copian solo la vista suministrada. El byte 0 es su primer byte, incluso para una submatriz. Modificar la entrada más tarde no puede cambiar un resultado.

Lea de izquierda a derecha en el orden del almacenamiento. En cada byte inicial, acepte exactamente una fila de esta tabla. Las entradas son hexadecimales, los intervalos son inclusivos y un guion significa que no hay más bytes. Estas son las secuencias de RFC 3629 §4.

| Primero | Segundo | Tercero | Cuarto |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC o EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

Para un solo byte, use su valor. Para una secuencia multibyte de longitud 2, 3 o 4, tome respectivamente los 5, 4 o 3 bits bajos del primer byte. Añada los 6 bits bajos de cada byte de continuación en orden. Si ninguna fila coincide, incluso en una cola truncada, falle en el byte inicial de esa secuencia. No devuelva ningún resultado parcial.

Los adaptadores de cadenas aceptan una cadena primitiva de JavaScript. Lea cada sustituto alto `D800–DBFF` con exactamente un sustituto bajo siguiente `DC00–DFFF`. Para las unidades de código `h` y `l`, el escalar es `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Rechace cualquier sustituto no emparejado en su propio índice UTF-16. Todas las demás unidades se mantienen por sí solas. Pase una cadena directamente al adaptador cuando esta comprobación importe. Una conversión preliminar con `TextEncoder` ya puede haber sustituido un sustituto no emparejado.

Conserve U+FEFF incluso al principio, un U+FFFD literal, U+0000, controles, escalares no asignados y no caracteres. Conserve mayúsculas y minúsculas, espaciado y finales de línea. No haga normalización, recorte, sustitución de errores, conversión tipográfica, identificación de idioma ni segmentación en palabras o grafemas. CR y LF ocupan posiciones separadas. Las secuencias `"é"` y `"e\u0301"` tienen una y dos celdas respectivamente. Las secuencias de escape entre comillas en los ejemplos denotan valores de cadena ya decodificados.

### Tres sistemas de coordenadas

Una **celda** representa un valor escalar Unicode en el orden lógico de la secuencia, con independencia de la disposición o de la dirección de escritura. Un glifo puede abarcar varias celdas. Para `n` celdas hay `n + 1` límites numerados de 0 a `n`. Un intervalo `[from,to)` incluye su extremo izquierdo y excluye su extremo derecho. Exija `0 ≤ from ≤ to ≤ n`. El intervalo vacío `[n,n)` es válido, incluso cuando `n = 0`.

Una celda tiene dos límites, uno antes y otro después. Aprendimos a leer `n + 1` según una convención. También aprendimos «uno», «antes», «después» y todas las palabras que explican la notación.

Todos los índices, desplazamientos y recuentos son enteros de 0 a 9,007,199,254,740,991, sujetos al límite de secuencia aplicable. Rechace el cero negativo, las fracciones, los números no finitos y las conversiones implícitas. Los desplazamientos de bytes cuentan bytes UTF-8. Los desplazamientos UTF-16 cuentan unidades de código.

| Escalar, hexadecimal | Anchura UTF-8 | Anchura UTF-16 |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF o E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Sean `B(i)` y `U(i)` los recuentos de bytes y de unidades UTF-16 antes del límite `i`. Ambos empiezan en cero. Para cada escalar en el índice `i`, sume las anchuras correspondientes para obtener `B(i+1)` y `U(i+1)`. Sus cuatro desplazamientos, en orden, son `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. Su **ranura** es el objeto `{from: i, to: i+1}`. La ranura no tiene campo de contenido. Todas las ediciones usarán estos límites escalares originales, incluso después de que la variante haya cambiado de longitud.

## 3. Contrato de datos

### Cabecera común

Cada mapa, sesión, proyección e historial guardado comienza con cinco campos. Los campos aparecen directamente en el objeto. No hay una cabecera anidada. El primer campo depende de la capa.

| Campo en el orden de salida | Valor JSON requerido |
| --- | --- |
| `protocol` | `"beforeword/1.0"` para mapas o `"beforeword/transform/1.0"` para la capa de edición |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Para cualquier entrada, el campo `finalMeaningAllowed` tiene el valor `false`. Según esta regla no se asigna una lectura definitiva. Ese valor no declara falso el texto. Los nombres y valores de los campos no acreditan la autoría, el consentimiento ni la veracidad de una afirmación. El registro conserva su propia cabecera de núcleo dentro de la sesión. «Según», «regla», «no» y «falso» también son palabras aprendidas.

Cada objeto listado tiene exactamente los campos especificados. Las matrices son densas y ordenadas. Use datos ordinarios con propiedades de datos propias y enumerables. Mantenga los proxies, getters y objetos ejecutables fuera de la API. Para bytes de referencia, emita las claves en el orden dado usando ECMAScript `JSON.stringify` sin un replacer, espacios en blanco adicionales ni escapes adicionales. Codifique el resultado en UTF-8 sin BOM inicial ni salto de línea final. Esto deja intacto cualquier U+FEFF dentro de la fuente. Los ejemplos ampliados usan espacios en blanco para facilitar la lectura.

Los lectores comprueban los valores decodificados y pueden aceptar un orden distinto de los miembros del objeto. Grafías JSON como `"Я"` y `"\u042F"` se decodifican al mismo valor. Cuando deban imponerse claves únicas, compruébelas antes del análisis. JavaScript `JSON.parse` conserva la última aparición.

### Tres mapas

| Constructor | Resultado | Campos que siguen a la cabecera |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

El mapa completo contiene el `source` decodificado exacto. Cada matriz tiene longitud `n`. Cada celda lleva el `id` basado en cero, la cadena de un solo escalar `value`, su etiqueta `codePoint` y los cuatro desplazamientos. Escriba la etiqueta como `U+` seguida de dígitos hexadecimales en mayúsculas, rellenada a la izquierda con ceros hasta un mínimo de cuatro dígitos. La concatenación de cada `value` en orden debe producir la fuente completa.

Para bytes `D0 AF`, el mapa completo es

```json
{
  "protocol": "beforeword/1.0",
  "status": "RECORD_ONLY",
  "authority": "NONE",
  "finalMeaningAllowed": false,
  "encoding": "UTF-8",
  "source": "Я",
  "cells": [
    {
      "id": 0, "value": "Я", "codePoint": "U+042F",
      "byteStart": 0, "byteEnd": 2, "utf16Start": 0, "utf16End": 1
    }
  ],
  "slots": [{"from": 0, "to": 1}]
}
```

El mapa de estructura omite `source`. Sus celdas contienen exactamente `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` en ese orden. Las coordenadas y las ranuras coinciden con el mapa completo.

El mapa compacto almacena un dígito ASCII de `1` a `4` por escalar, en orden, como una sola cadena `widths` sin separadores. Cada dígito da la anchura UTF-8. Reconstruya el mapa de estructura usando las sumas prefijas de §2. El incremento UTF-16 es 2 para el dígito `4` y 1 en caso contrario. Genere una ranura por cada dígito. La entrada vacía da `widths: ""`, o dos matrices vacías en cualquiera de los mapas ampliados, con `source: ""` en el mapa completo.

### Validación y recuperación de bytes

Use `isRecordMap(x)`, `isStructureMap(x)` o `isCompactMap(x)` sobre datos decodificados. Cada uno devuelve un booleano para esa forma exacta. Valide la cabecera, las claves permitidas y los tipos. En un mapa compacto inspeccione cada dígito. En mapas ampliados verifique ambas longitudes de matriz, cada índice, cada posición y cada límite consecutivo desde cero. En un mapa de estructura exija anchuras de byte de 1 a 4 y la anchura UTF-16 correspondiente. En un mapa completo recorra la fuente de manera independiente, compare cada escalar, etiqueta y anchura, y exija que la última celda agote la fuente. Una comprobación solo de forma no detecta incoherencias entre campos.

`expandStructure` valida primero el mapa compacto. `restore(record)` vuelve a validar el mapa completo antes de asignar un `Uint8Array` nuevo de longitud `B(n)`. Codifique el valor de cada celda en orden usando la secuencia UTF-8 más corta de §2. Para un valor multibyte, coloque grupos sucesivos de seis bits bajos en bytes de continuación de derecha a izquierda con el prefijo `10`. Anteponga a los bits restantes `110`, `1110` o `11110` para anchuras 2, 3 o 4. La codificación única aceptada de cada escalar hace posible la recuperación byte por byte. Una entrada de cadena recupera la codificación UTF-8 de esa cadena.

Ninguna de las dos formas de coordenadas puede suministrar en general los valores originales. Ambas exponen patrones de longitud. La validación comprueba la coherencia interna. Confirme la identidad con una fuente conservada por separado comparando los bytes recuperados con esa fuente.

## 4. Rangos y búsquedas inversas

Use un mapa completo o de estructura nuevo, o una copia inmutable ya validada. Primero amplíe un mapa compacto. Las funciones de rango dependen de la integridad del mapa y no lo vuelven a validar.

`rangeOf(map, from, to)` devuelve un `Span` con claves `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. Los últimos cuatro valores son `B(from)`, `B(to)`, `U(from)`, `U(to)`. En un límite distinto de cero, lea el final de la celda anterior.

`boundaryAt(map, axis, offset)` toma `"byte"` o `"utf16"`. Compruebe el desplazamiento con respecto al total correspondiente, inclusive. Devuelva 0 en cero. En caso contrario, encuentre la primera celda cuyo final en ese eje sea mayor que o igual al desplazamiento. Devuelva su índice más uno solo en caso de igualdad. Un desplazamiento interior falla sin redondeo.

Para `"Я 🍀\r\n"`, el resultado compacto es `"21411"`. El límite final es 5, en el byte 9 y la unidad UTF-16 6.

| Celda | Escalar | Bytes | Unidades UTF-16 |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

El intervalo de bytes `[3,7)` se decodifica en la misma cadena que el slice de JavaScript `source.slice(2,4)`. El desplazamiento UTF-16 3 cae dentro del par sustituto. No es válido como límite aunque exista el límite escalar 3.

## 5. Ediciones reversibles

### Sesión y acciones

`openBytes(bytes)` y `openText(text)` aplican las mismas reglas de entrada que el núcleo. Una sesión nueva contiene el `record` completo, un array ordenado vacío `edits`, dos pilas de historial vacías `past` y `future`, y los contadores en cero `undoCount` y `redoCount`, en ese orden después de la cabecera de edición. Pase solo sesiones devueltas por el módulo. Cargue los datos guardados mediante `deserialize`.

Una edición tiene las claves ordenadas `kind`, `from`, `to`, seguidas de `value` exactamente donde se requiera. Un destino de eliminación solo tiene `from` y `to`. Ambos índices siempre señalan el registro original.

| `kind` | Extensión requerida | `value` | Salida |
| --- | --- | --- | --- |
| `hide` | `from < to` | Ausente | Cadena vacía |
| `slot` | `from < to` | Ausente | `[ ___ ]` |
| `replace` | `from < to` | Obligatorio | Cadena proporcionada |
| `insert` | `from = to` | Obligatorio | Cadena proporcionada |

Exija una cadena primitiva no vacía y bien formada para cada valor proporcionado. Use `hide` para no emitir nada. La constante `PLACEHOLDER` consta de siete escalares ASCII, en hexadecimal `5B 20 5F 5F 5F 20 5D`. La ranura no rellenada del núcleo solo lleva coordenadas. La acción explícita `slot` emite el marcador de posición una vez para todo su intervalo. Conserve el tipo aunque un reemplazo escriba `[ ___ ]` o repita exactamente la fuente. Ningún literal de la fuente activa una edición.

### Transacción atómica

`commit(s, {remove, add})` toma dos arrays obligatorios. Al menos uno debe contener un elemento. Aplique los pasos siguientes como una sola unidad.

1. Compruebe la forma de la operación y ambos arrays. Valide y copie los destinos en el orden de entrada, y después las ediciones entrantes. Compruebe cada forma antes de sus límites, y después compruebe la extensión de la acción y cualquier valor.
2. Ordene cada copia por `from` ascendente, deshaciendo empates por `to` ascendente. Haga corresponder cada eliminación exactamente una vez con las ediciones activas existentes por ambos extremos. Los destinos ausentes y repetidos fallan, aunque el mismo destino aparezca en `add`.
3. Combine las ediciones restantes con las adiciones y ordénelas con la misma regla. Para cada par consecutivo `a, b`, rechace `b.from < a.to` o pares de extremos idénticos. Esto rechaza intervalos que se intersecan, una inserción estrictamente dentro de un intervalo consumido y dos inserciones en un mismo punto.
4. Si tiene éxito, devuelva una sesión nueva con ese plan, el mismo registro original y una nueva entrada de historial que contenga las ediciones completas eliminadas y añadidas. Vacíe la pila de rehacer de la nueva sesión. Un fallo deja disponible la sesión anterior completa sin cambio parcial.

Se permiten intervalos adyacentes. En un límite compartido, el orden de salida es el intervalo izquierdo, la inserción y luego el intervalo derecho. Para insertar varios escalares en un punto, envíe una sola cadena. Para cambiar una edición activa, elimine su destino exacto y añada la nueva edición en la misma transacción. Una transacción correcta cuenta como un paso incluso cuando el texto proyectado permanece idéntico.

### Historial

La implementación de referencia inmoviliza mapas, sesiones, ediciones, enlaces de historial, proyecciones y sus arrays y objetos componentes. No conserva ninguna sesión actual oculta. Cada pila es `null` o un enlace con `change`, `next`, `depth`. Un cambio contiene `removed` y `added`. La profundidad es uno más la profundidad del enlace siguiente, usando cero para una pila vacía. Los contadores son iguales a las profundidades respectivas. Las sesiones antiguas siguen siendo utilizables entre ramas.

| Llamada | Resultado |
| --- | --- |
| `apply(s, ...edits)` | Una transacción sin eliminaciones. Requiere al menos una edición. |
| `revert(s, from, to)` | Una eliminación deshacible del destino activo exacto. |
| `reset(s)` | Una eliminación deshacible de todas las ediciones activas. Devuelve `s` sin cambios cuando no hay ninguna activa. |
| `undo(s)` | Elimina las adiciones del último paso, restaura sus eliminaciones y mueve ese paso del pasado al futuro. |
| `redo(s)` | Reaplica el siguiente paso futuro y lo devuelve al pasado. |

Con la pila pertinente vacía, `undo` o `redo` devuelve el mismo objeto de sesión. Un restablecimiento sin ediciones activas también conserva cualquier paso de rehacer.

## 6. Proyección de una variante

`project(s)` devuelve la cabecera de edición seguida de `text` y `spans`. Cada segmento de `spans` tiene las claves ordenadas `kind`, `source`, `view`. Tanto `source` como `view` son un `Span` según se especifica en §4, cada uno medido sobre su propia secuencia. La cadena original permanece en `s.record.source`.

Empiece con el cursor original en 0 y los tres desplazamientos de vista en 0. Recorra las ediciones activas ordenadas. Emita un segmento `keep` para cualquier hueco no vacío entre el cursor y la edición siguiente. Copie ese hueco exactamente. Emita un segmento por edición usando §5, y luego establezca el cursor en su `to`. Después de la última edición, copie cualquier cola no vacía como un solo `keep`. Para cada emisión, tome los desplazamientos originales del registro y avance los desplazamientos de vista por el recuento escalar, la longitud UTF-8 y la longitud UTF-16 de la cadena emitida. Concatene esas cadenas en orden para producir `text`.

Ambas secuencias quedan cubiertas de forma contigua. Conserve el tramo vacío de la fuente para cada inserción y el tramo vacío de la vista para cada intervalo oculto. Mantenga separadas las acciones adyacentes. Una fuente vacía sin cambios produce `text: ""` y `spans: []`.

### Proyección desarrollada

Empiece con las mismas cinco celdas que en §4. Emita una ranura para el primer escalar, inserte un signo de exclamación, oculte el espacio y sustituya el trébol por `"e\u0301"`. La variante es `"[ ___ ]!e\u0301\r\n"`. Las dos últimas columnas cuentan desplazamientos en la variante.

| Tipo | Escalares de la fuente | Escalares de la vista | Bytes de la vista | UTF-16 de la vista |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Mover un límite entre secuencias

`mapBoundary(p, axis, offset)` toma una proyección de `project` y un **límite escalar** en `"source"` o `"view"`. Compruebe los límites en el lado solicitado. Devuelva `{min, max, exact}` en el lado opuesto. Aquí ambos límites son inclusivos.

Para una consulta `x`, recorra cada segmento cuyo tramo consultado empiece en o antes de `x` y termine en o después de `x`. Incluya ambos vecinos en un límite compartido y todos los segmentos colapsados allí. Sea `a,b` los extremos consultados y `c,d` los extremos opuestos. Use la primera regla aplicable.

| Caso | Límites contribuyentes en el lado opuesto |
| --- | --- |
| `keep` | El único límite `c + (x - a)` |
| `a = b` | Todos los de `[c,d]` |
| `x = a` | Solo `c` |
| `x = b` | Solo `d` |
| Interior de una edición | Todos los de `[c,d]` |

Tome el menor y el mayor de los valores aportados. Establezca `exact` en `min === max`. Sin segmentos, 0 se corresponde exactamente con 0. En la tabla anterior, el límite de fuente 1 se corresponde con los límites de vista 7 a 8. El límite de vista 8 se corresponde de vuelta con los límites de fuente 1 a 2. Un único resultado describe solo una posición. Nunca infiera correspondencia entre caracteres individuales dentro de un reemplazo, ni siquiera con longitudes iguales.

## 7. Guardar y recuperar una sesión

`serialize(s)` devuelve una cadena JSON que contiene la cabecera de edición, `source`, `steps`, `cursor` en ese orden. Escriba la cadena original completa. Enumere los pasos aplicados del más antiguo al más reciente, y después los pasos restantes en orden de rehacer. Cada paso contiene `remove` y `add`, cada uno ordenado como en §5. Escriba las ediciones eliminadas solo como destinos y las adiciones como ediciones completas. El cursor equivale al número de pasos aplicados. Una ranura aplicada a la única celda de `"Я"` da

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` requiere una cadena primitiva. Analice el JSON, verifique la cabecera exacta y el conjunto de campos exacto, exija una matriz de pasos y un cursor válido en `[0, steps.length]`. Abra la fuente original, confirme **todos** los pasos en secuencia, incluidos todos los pasos posteriores al cursor, y luego deshaga hasta el cursor. La misma ordenación que se aplica al confirmar también se aplica al importar. Un paso futuro incorrecto invalida el archivo completo. Un archivo válido reconstruye las ediciones activas y ambos sentidos del historial.

`originalBytes(s)` llama a `restore(s.record)`. Comprueba y copia el original con independencia de las ediciones activas. Para cualquier sesión, el original puede recuperarse antes o después de guardar, reabrir, deshacer o restablecer.

**Una sesión guardada contiene el original, pasajes ocultos, valores sustituidos en pasos conservados y ediciones disponibles para rehacer.** Para una exportación de variante simple, exporte solo `project(s).text`. En general, ni el texto ni la proyección proporcionan datos suficientes para revertir un cambio. Ocultar y sustituir no ofrecen ninguna garantía de anonimato. Un historial internamente coherente aún puede describir una fuente distinta.

## 8. Errores

Un `RecordError` tiene un `code` y un `offset` de base cero. Su mensaje es solo el código cuando el desplazamiento es nulo; en caso contrario, `code@offset`. Los mismos errores se aplican, cuando corresponda, a las llamadas directas a la capa de edición.

| Código | Condición de rechazo | Desplazamiento |
| --- | --- | --- |
| `INVALID_UTF8` | Primera secuencia de bytes mal formada, incluidas codificaciones sobrelargas, truncadas, sustitutas y fuera de rango | Su primer byte en la vista de entrada |
| `INVALID_UTF16` | Primer sustituto no emparejado en la fuente o en el valor de edición | Índice UTF-16 dentro de esa cadena |
| `INVALID_BYTES` | Tipo de vista incorrecto, vista desacoplada o fuera de límites | `null` |
| `SHARED_BYTES` | Vista de bytes respaldada por almacenamiento compartido | `null` |
| `INVALID_STRING` | El adaptador de cadena fuente recibió una cadena no primitiva u otro tipo | `null` |
| `INVALID_MAP` | Mapa completo no válido para recuperación o mapa compacto no válido para expansión | `null` |
| `INVALID_RANGE` | Eje desconocido, índice no válido, intervalo invertido o límite fuera de su secuencia | `null` |
| `NOT_BOUNDARY` | Desplazamiento de bytes o UTF-16 dentro de rango dentro de un escalar en `boundaryAt` | Desplazamiento rechazado en ese eje |

Un `TransformError` tiene el código como mensaje y no tiene campo de desplazamiento.

| Código | Condición de rechazo |
| --- | --- |
| `INVALID_EDIT` | Campos o matrices incorrectos, transacción vacía, tipo desconocido, extensión incompatible, valor ausente, vacío, mal tipado o prohibido |
| `MISSING_EDIT` | Destino de eliminación ausente o repetido |
| `OVERLAP` | El plan combinado infringe §5 después de las eliminaciones |
| `INVALID_SESSION` | Tipo de entrada incorrecto, sintaxis JSON, cabecera, forma, cursor, fuente o cualquier paso no válido durante la importación |

Por ejemplo, un intervalo vacío dentro de los límites es legal para `insert` y produce `INVALID_EDIT` para `hide`. Los extremos invertidos producen `INVALID_RANGE`. Durante `deserialize`, los errores de sintaxis, de registro y de transformación pasan a ser `INVALID_SESSION`.

## 9. Ejemplos de conformidad

Ejecute cada bloque de JavaScript de forma independiente con Node.js 24. Guarde el bloque como `example.mjs` junto al directorio `dist` extraído y ejecute `node example.mjs` desde esa raíz. Los ejemplos usan los módulos compilados y la biblioteca de aserciones de Node. Una ejecución correcta termina sin salida.

### Reconstruir un registro y comprobar cada límite

```js
import assert from "node:assert/strict";
import {
  beforeword, fromString, restore, isRecordMap,
  structureOnly, compactStructure, expandStructure,
  rangeOf, boundaryAt
} from "./dist/record.js";

const bytes = Uint8Array.of(0xd0, 0xaf, 32, 0xf0, 0x9f, 0x8d, 0x80, 13, 10);
const m = beforeword(bytes);
assert.deepEqual(m, fromString("Я 🍀\r\n"));
const copy = JSON.parse(JSON.stringify(m));
assert.ok(isRecordMap(copy));
assert.deepEqual(restore(copy), bytes);
const compact = compactStructure(bytes);
assert.equal(compact.widths, "21411");
const geometry = expandStructure(compact);
assert.deepEqual(geometry, structureOnly(bytes));
assert.deepEqual(rangeOf(m, 2, 3), {
  from: 2, to: 3, byteStart: 3, byteEnd: 7, utf16Start: 2, utf16End: 4
});
for (let i = 0; i <= m.cells.length; i++) {
  const edge = rangeOf(geometry, i, i);
  assert.equal(boundaryAt(m, "byte", edge.byteStart), i);
  assert.equal(boundaryAt(m, "utf16", edge.utf16End), i);
}
assert.throws(() => boundaryAt(m, "utf16", 3),
  {code: "NOT_BOUNDARY", offset: 3});
assert.throws(() => beforeword(Uint8Array.of(65, 0xe1, 0x80, 32)),
  {code: "INVALID_UTF8", offset: 1});
assert.throws(() => fromString("🍀\ud800"),
  {code: "INVALID_UTF16", offset: 2});
copy.cells[0].codePoint = "U+42F";
assert.equal(isRecordMap(copy), false);
assert.throws(() => restore(copy), {code: "INVALID_MAP", offset: null});
```

### Revisar una edición y reabrir la rama de rehacer

```js
import assert from "node:assert/strict";
import {
  openText, apply, commit, undo, redo, reset, revert,
  project, mapBoundary, serialize, deserialize, originalBytes
} from "./dist/index.js";

const source = "Я 🍀\r\n";
const start = openText(source);
const a = apply(start,
  {kind: "replace", from: 2, to: 3, value: "e\u0301"},
  {kind: "hide", from: 1, to: 2},
  {kind: "insert", from: 1, to: 1, value: "!"},
  {kind: "slot", from: 0, to: 1}
);
const p = project(a);
assert.equal(p.text, "[ ___ ]!e\u0301\r\n");
assert.deepEqual(p.spans.map(x => x.kind),
  ["slot", "insert", "hide", "replace", "keep"]);
assert.deepEqual(mapBoundary(p, "source", 1), {min: 7, max: 8, exact: false});
assert.deepEqual(mapBoundary(p, "view", 8), {min: 1, max: 2, exact: false});
assert.throws(() => apply(a, {kind: "insert", from: 1, to: 1, value: "!"}),
  {code: "OVERLAP"});
const b = commit(a, {
  remove: [{from: 0, to: 1}],
  add: [{kind: "replace", from: 0, to: 1, value: "[ ___ ]"}]
});
assert.equal(project(b).text, p.text);
assert.equal(project(b).spans[0].kind, "replace");
const saved = serialize(undo(b));
const c = deserialize(saved);
assert.equal(c.redoCount, 1);
assert.equal(serialize(redo(c)), serialize(b));
assert.deepEqual(originalBytes(c), new TextEncoder().encode(source));
assert.equal(project(reset(c)).text, source);
assert.equal(revert(c, 1, 1).redoCount, 0);
assert.equal(project(start).text, source);
const bad = JSON.parse(saved);
bad.steps[1].add[0].value = "";
assert.throws(() => deserialize(JSON.stringify(bad)), {code: "INVALID_SESSION"});
```

### Comprobaciones para una implementación independiente

Para el núcleo, compare todos los valores de los campos y el orden de los arrays. Para un intercambio idéntico byte por byte, compare además la serialización de §3. Verifique la recuperación para entradas válidas y las posiciones exactas de rechazo para entradas malformadas. Incluya la secuencia vacía, subarrays, U+FEFF, U+FFFD, todas las transiciones de ancho, marcas combinatorias, escalares suplementarios y controles incrustados. Compare la expansión con la construcción directa y pruebe ambos ejes inversos en cada límite y desplazamiento interior.

Para la capa de edición, compare el texto, el orden de los segmentos y las seis coordenadas de cada lado. Verifique el rechazo atómico, los rangos adyacentes, las inserciones en ambos extremos, deshacer y rehacer eliminaciones y adiciones simultáneas, la sustitución de ramas y la reproducción más allá del cursor. Ocultar por completo la fuente no vacía debe dejar una vista vacía cuyo único límite se asigna a `{min: 0, max: n, exact: false}`. Para una fuente vacía sin cambios, el resultado en 0 es `{min: 0, max: 0, exact: true}`. Un historial de referencia producido por `serialize` debe sobrevivir a `serialize(deserialize(history))` sin cambios.

## 10. Límites de integración

Los módulos funcionan en memoria sin diccionario, modelo, configuración regional, red, DOM, reloj ni servicio de almacenamiento. La construcción de bytes toma una instantánea y recorre la entrada. Los mapas expandidos asignan una celda y una ranura por escalar. La construcción compacta también usa un búfer temporal de bytes de como máximo 4,096 bytes, además de la instantánea y el resultado. Construir, validar y restaurar un registro requieren trabajo lineal. En un mapa expandido, `rangeOf` usa tiempo constante y `boundaryAt` usa búsqueda binaria.

Las ediciones comparten el registro original y construyen un array activo ordenado. El historial almacena cambios por paso. El coste de reproducción depende de todos los planes intermedios. El trabajo de proyección incluye el texto de salida y los segmentos. La asignación de límites usa búsqueda binaria y visita cada segmento en contacto, potencialmente todos cuando los rangos colapsan. Se aplican los límites de tiempo de ejecución sobre arrays, cadenas y memoria. Establezca límites para entradas e historiales no confiables en la aplicación integradora. El protocolo no especifica truncamiento ni tamaño de página.

La garantía comienza en la entrada suministrada. Un control de formulario, un analizador HTML o un paso de extracción pueden haber cambiado ya una línea. Para comparar los bytes originales del archivo, pase esos bytes directamente. Un desplazamiento de texto del DOM se aplica al nodo exacto usado para la fuente. Una página con varios nodos necesita una asignación independiente.

El Protocolo de lectura también se aplica al lenguaje de esta especificación. Todo lenguaje es una convención aprendida, incluidos «registro», «fuente», «exacto», «autoridad», el valor `RECORD_ONLY` del campo `status` y el nombre «beforeword». Una comparación correcta informa concordancia según las reglas indicadas. Ninguna palabra de ese informe se convierte en lo que nombra.

## Detener una operación solicitada

En el texto de entrada, `TRUTH` son cinco letras. En el campo de la operación, esas mismas letras designan una solicitud prohibida por las reglas de `beforeword/guard/1.0`. Este módulo opcional comprueba ese campo sin buscar palabras en el texto. En la entrada, `HALT` son cuatro letras. En la respuesta, indica que se debe detener la operación solicitada. Escribir «detener» y detener la operación son actos distintos. «Detener», «operación», «indica» y todas las palabras de esta explicación se aprenden.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

La primera llamada devuelve un registro nuevo, profundamente congelado. Los valores de los campos siguen siendo `status: "RECORD_ONLY"`, `authority: "NONE"` y `finalMeaningAllowed: false`. La segunda devuelve exactamente `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. La misma detención se aplica a `OBJECT`, `FINAL_CONCLUSION` y `AUTHORITY`. Ninguna detención devuelve parte alguna de la entrada. Quien llama debe detener esa operación.

La solicitud debe tener exactamente dos campos de datos propios y enumerables, `operation` y `record`. La ausencia de un campo, un campo adicional o una operación desconocida produce `HALT` con `INVALID_REQUEST`. En una envoltura válida, una operación no permitida se detiene antes de la validación del registro. Solo `RECORD_ONLY` ejecuta la comprobación central `isRecordMap`. `null` en lugar del registro, una estructura sin la fuente, un valor modificado en la cabecera o una coordenada incoherente produce `HALT` con `INVALID_RECORD`. La cadena vacía es una fuente válida.

Use datos JSON decodificados o registros del núcleo. Rechace nombres de campo duplicados durante el análisis de JSON. Los objetos ejecutables y los proxies quedan fuera del contrato. Puede fabricarse un registro coherente. La comprobación no establece ni la procedencia ni lo que quien llama haga en otro lugar. Toda palabra de esta especificación y cada nombre de operación siguen sujetos al protocolo.

Ejecute `node guard/test.mjs` desde el directorio del núcleo extraído. El archivo `guard/schema.json` especifica las formas de solicitud y respuesta. El núcleo comprueba las relaciones entre los campos.

El módulo rechaza la operación solicitada. En la prueba, responder HALT es escribir cuatro letras. Si la respuesta debe quedar vacía, ya sobra la primera letra, la H. Tuvimos que aprender cada palabra de esta explicación, incluido el nombre beforeword.
