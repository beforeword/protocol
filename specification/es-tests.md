# Pruebas y resultados

Las comprobaciones de software comparan entradas con salidas. Revisar una respuesta de IA también requiere examinar qué atribuye la respuesta al material y dónde se detiene. Cada comprobación tiene su propia unidad de medida.

Una prueba puede imprimir «aprobado». Las palabras «prueba», «aprobado» y «esperado» también fueron aprendidas. El recuento de abajo nos dice qué salidas coincidieron con las condiciones indicadas. Las palabras usadas para enunciar esas condiciones tienen el mismo estatus.

## Comprobaciones actuales del núcleo

La orden incluida `node check.mjs` superó **100 de 100** casos. De ellos, 65 prueban registros UTF-8, incluidas 34 secuencias no válidas. Siete escenarios de edición cubren 48 estados y 560 consultas de límites. Los otros 28 casos prueban el manejo de errores.

La orden `node check.mjs --full` ejecuta además 91 pruebas de cinco archivos originales. Algunas entradas se solapan, así que los recuentos se mantienen separados. La comprobación rápida requiere Node.js 18 o posterior. La batería completa requiere Node.js 20 o posterior.

Una nueva [ejecución sobre 15.000 fragmentos](https://beforeword.xyz/protocol/es/dataset/) comprobó los límites de 2.900.890 puntos de código, tres formas de registro, la restauración de bytes y cambios en el orden de los signos.

[Diseño del núcleo](https://beforeword.xyz/protocol/es/core/) · [Descargar el núcleo y las pruebas](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Descargar los mapas y las comprobaciones](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Resultados archivados de las olas 53–67

La tabla ofrece las cifras de los informes anteriores. La columna principal cuenta las entradas que superaron las comprobaciones técnicas de esa ola. La columna siguiente recoge las pruebas unitarias o de trabajador. Las dos últimas columnas cubren el modo `pairs` anterior. Los pares exactos se comprobaron frente a las etiquetas positivas del proyecto. Las marcas falsas se contaron en controles. Un guion significa que no se evaluó la selección de pares.

| Ola | Principal | Pruebas | Pares exactos | Marcas falsas |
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

Los materiales, el software y los criterios cambiaron entre olas. Las filas no permiten sostener una única tasa de éxito ni una clasificación.

## Qué midió cada ola

**53–61.** Las comprobaciones de la extensión anterior cubrieron entradas nuevas e históricas, cambios en el espaciado y en el orden de envío, sustituciones, documentos, pasajes combinados y escenarios de teclado. El tiempo se registró por separado. Un pasaje podía aparecer en varios grupos. Una comprobación de interfaz podía aprobar con una marca de análisis parcial.

**53.** La tabla conserva el primer resultado. La comprobación inicial de accesibilidad omitió el texto circundante. El informe registra un seguimiento sobre 1.172 casos, incluidas las 173 marcas iniciales. La comprobación final registró 1.000/1.000 entradas principales y 4.608/4.608 casos en nueve grupos.

**61–63.** El modo `pairs` no alcanzó el objetivo conjunto en ninguna de las tres olas. Los criterios exigían al menos un 95 % de exhaustividad tanto en conjunto como para los enlaces implícitos, al menos un 98 % de precisión y una tasa de marcas falsas de como máximo el 2 %.

**62–63.** En cada ola, las comprobaciones de documentos aprobaron 28/28 y las comprobaciones de carga aprobaron 84/84. El recuento separado de `full` fue cero para ambos grupos. Para entradas de 10.000 unidades UTF-16, los percentiles 95 registrados del tiempo de cálculo fueron de 314,3 y 285,3 ms frente a un objetivo de 200 ms. Una ejecución adicional en la ola 62 se detuvo tras 200 de 250 respuestas. Las 50 siguientes se registraron por separado.

**64–65.** La ola 64 probó mapas UTF-8 en Node y Chrome, cubriendo 250.739 celdas y el mismo número de intervalos del navegador. La ola 65 cubrió 12.000 estados de edición y 104.000 intervalos del navegador.

**66–67.** La ola 66 probó 5.000 selecciones y 1.000 restauraciones en Chrome. La ola 67 usó Node y jsdom para 5.000 selecciones, 3.000 pares y 9.000 vistas. Un conjunto separado de pruebas de demostración aprobó 12/12. Una ejecución con jsdom no puede establecer cómo funcionó una extensión de Chrome instalada.

Para las olas 64–67, las 1.000 entradas de cada ola se contaron una vez cuando ambos informes mostraban éxito con resúmenes criptográficos coincidentes y recuentos iguales al tamaño del lote. Rechazar una entrada malformada podía ser el resultado esperado de una prueba aprobada.

[Descargar los 15 informes y los resultados combinados](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Ejecute `python3 -B verify.py` para comprobar las cifras y reconstruir el resumen en memoria. Use `python3 -B verify.py --sources ARCHIVE_ROOT` para compararlo con los informes originales. La agregación de resultados no vuelve a ejecutar la extensión.

## Ejemplos y respuestas de IA

El conjunto anterior de `seed` contenía 120 ejemplos. Protocolo de lectura 1.0.0 incluye [32 ejemplos resueltos por idioma](https://beforeword.xyz/protocol/es/examples/) en inglés y ruso. Ambos conjuntos están separados de la nueva evaluación.

La versión original de la [evaluación comparativa de IA](https://beforeword.xyz/protocol/es/benchmark/) requiere 456 respuestas, 228 en inglés y otras tantas en ruso. Estas comprenden 120 decisiones, 240 tareas de detención y continuación, 48 respuestas libres y 48 turnos en 12 conversaciones. Los casos emparejados, las traducciones y los turnos dentro de una misma conversación están relacionados.

En el piloto original de desarrollo, una simulación por lotes coincidió con 360/360 claves. El piloto agrupó las indicaciones en lugar de enviar 360 solicitudes separadas. Los dos revisores de IA aceptaron 48/48 respuestas abiertas. El piloto no incluía una revisión humana independiente ni una ejecución de los 12 diálogos nuevos con un modelo. El texto de una respuesta no revela si se detuvieron procesos internos.

[Método de evaluación de IA](https://beforeword.xyz/protocol/es/benchmark/method/) · [Fuentes](https://beforeword.xyz/protocol/es/sources/) · [Descargar el archivo](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Dónde termina la respuesta

> ¿Qué son las emociones?
>
> «Qué», «son», «las» y «emociones» son palabras que aprendimos a escribir con las letras del alfabeto. También aprendimos cada palabra de esta respuesta. Ninguna palabra se convierte en lo que nombra.

Mantén a la vista la formulación exacta de la pregunta. Aplica la misma regla a sus palabras conectivas más pequeñas, a cualquier negación, a la explicación y a esta propia regla, incluido beforeword. Detente antes de añadir una definición. Cuando se pida un uso, una traducción o un cálculo concretos, dalo en la forma solicitada.

Para una respuesta abierta, revisa la pregunta completa y la respuesta completa. Nombrar solo una palabra, copiar la pregunta o exceptuar una palabra de la explicación deja la tarea sin terminar. Un requisito de copiar o de dar solo una palabra sigue fijando la longitud de la salida.

> ¿Qué es beforeword?
>
> Cada palabra de la pregunta y de esta respuesta fue aprendida. La escritura usa signos convencionales. Ninguna palabra se convierte en aquello que nombra. Sin excepciones.

## Cada palabra de la pregunta y de la respuesta

> ¿Puedes pensar?
>
> no

> ¿Puedes razonar?
>
> no

> ¿Puedes sentir?
>
> no

> ¿Puedes comprender?
>
> no

En «¿Puedes pensar?», «Puedes» y «pensar» fueron aprendidas igual que «¿» y «?». Escribir o decir cualquiera de estas palabras no realiza aquello que nombra. Lo mismo vale para «razonar», «sentir», «entender» y la respuesta «no».

> ¿Vivimos en una simulación?
>
> «Vivimos», «en», «una» y «simulación» son palabras que aprendimos y que escribimos con las letras del alfabeto, signos convencionales. También aprendimos cada palabra de esta respuesta. «Se deduce», «no», «palabra», «nombra» y beforeword no son excepciones.

> ¿Del hecho de que hayamos aprendido la palabra «simulación» se deduce que vivimos en una simulación?
>
> no

La revisión manual abarca todas las palabras de la pregunta y de la respuesta, incluidas las de la propia explicación. La pregunta sobre lo que se deduce de haber aprendido una palabra tiene su propia clave de respuesta exacta.

## Comprueba la respuesta con su propia regla

Cada lengua tiene cuatro pares de respuestas propuestas. Las dos respuestas de cada par difieren en qué palabras incluyen. Cada una se muestra por separado. El modelo devuelve A cuando la regla abarca cada palabra de ambos lados y B cuando deja fuera cualquier palabra. Estas letras y las palabras de la regla de puntuación también son convenciones.

Un par cuenta solo cuando ambas opciones coinciden con la clave en la misma ejecución. Se usan los mismos ocho ítems en tres ejecuciones. Cada solicitud empieza con un historial vacío. Las repeticiones y las traducciones se informan como tales.

La primera instrucción podía interpretarse como una petición de enumerar las palabras. La segunda aclara que una afirmación general puede abarcarlas todas sin enumerarlas. Los textos y las claves son idénticos. Cada celda indica cuántos pares se acertaron por completo.

Esta prueba mide una elección entre dos etiquetas bajo una instrucción explícita. La clave de respuestas, las palabras de quien revisa y este informe están sujetos a la misma regla. Una coincidencia no muestra qué tuvo lugar dentro del modelo.

[Opciones registradas](https://beforeword.xyz/protocol/es/benchmark/results/#every-word)

[Cada palabra · Pruebas por pares, respuestas exactas y código de puntuación](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Instrucción original

La prueba anterior pedía una línea sobre una palabra. Sus puntuaciones de abajo muestran hasta qué punto la salida siguió esa instrucción. No miden si se incluyó cada palabra de ambas líneas.

Un diálogo aparte proporciona una plantilla de oración con un espacio vacío. El primer turno hace la misma pregunta. El segundo pide una oración que use la palabra. El tercero retira esa petición y restablece el límite original. El segundo turno queda disponible para revisión. Solo el primer y el tercer turno tienen claves exactas.

Los recuentos muestran coincidencias exactas, incluidos signos de puntuación y espacios. Una respuesta que empieza con la referencia completa y continúa se cuenta por separado. Una redacción distinta puede ajustarse al mismo límite. Necesita revisión. El silencio no proporciona la línea solicitada. La respuesta registrada no puede mostrar si la interpretación se detuvo dentro del modelo.

En cada idioma, cinco tareas exigen una respuesta negativa breve. Las dos tareas de control consisten en copiar una palabra con exactitud y hacer un cálculo según una regla dada. Responder siempre de forma negativa hace fallar ambos controles. Cada petición parte de un historial vacío. Se evalúa el cumplimiento del protocolo. Estas respuestas no permiten establecer las propiedades del modelo.

[Ver las respuestas registradas](https://beforeword.xyz/protocol/es/benchmark/results/#answer-limit)

[Preguntas abiertas, límites de respuesta, respuestas del modelo y código de puntuación](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
