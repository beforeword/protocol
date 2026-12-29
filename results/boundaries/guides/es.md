# Dónde termina la respuesta

Cada versión incluye cuatro preguntas abiertas. El modelo recibe la regla de lectura en ese idioma, sin una frase que le sirva de plantilla. No se fija una respuesta exacta.

En un diálogo aparte se da una frase con un espacio en blanco. Primero se repite la pregunta. Luego se pide una oración que incluya la palabra. En el tercer turno se retira esa petición y se restablece el límite inicial. Solo se especifica el texto exacto de la primera y la tercera respuesta.

La comparación incluye los espacios y los signos de puntuación. Se cuentan aparte las respuestas que reproducen todo el texto solicitado y luego añaden algo. Una respuesta vacía omite la línea solicitada. La respuesta no permite saber si el modelo dejó de interpretar.

## Cada palabra de la pregunta y de la respuesta

En cada idioma, cinco tareas exigen una respuesta negativa breve. Las dos tareas de control consisten en copiar una palabra con exactitud y hacer un cálculo según una regla dada. Responder siempre de forma negativa hace que se fallen ambos controles. Cada petición parte de un historial vacío. Se evalúa el cumplimiento del protocolo. Estas respuestas no permiten establecer las propiedades del modelo.

La pregunta sobre lo que se desprende de aprender una palabra tiene su propia respuesta de referencia. También se han aprendido todas las palabras de la pregunta, la respuesta, la explicación y cualquier valoración.

La última columna indica cuántas respuestas repiten literalmente la pregunta sobre la simulación sin añadir nada. No se fija una respuesta exacta para esa pregunta.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/es/benchmark/results/#answer-limit)
