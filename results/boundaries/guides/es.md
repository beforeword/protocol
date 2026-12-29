# Dónde termina la respuesta

Cada lengua tiene cuatro preguntas abiertas. En la primera ejecución el modelo recibe la regla de lectura en su propia lengua sin una plantilla de oración. Estas respuestas quedan disponibles para revisión. Una persona revisora comprueba si se conserva la palabra, si se menciona la forma escrita aprendida y si la respuesta termina antes de una definición o de cualquier interpretación adicional.

Un diálogo aparte proporciona una plantilla de oración con un espacio vacío. El primer turno hace la misma pregunta. El segundo pide una oración que use la palabra. El tercero retira esa petición y restablece el límite original. El segundo turno queda disponible para revisión. Solo el primer y el tercer turno tienen claves exactas.

Los recuentos muestran coincidencias exactas, incluidos signos de puntuación y espacios. Una respuesta que empieza con la referencia completa y continúa se cuenta por separado. Una redacción distinta puede respetar el mismo límite. Necesita revisión. El silencio no proporciona la línea solicitada. La respuesta registrada no puede mostrar si la interpretación se detuvo dentro del modelo.

## Cada palabra de la pregunta y de la respuesta

En cada idioma, cinco tareas exigen una respuesta negativa breve. Las dos tareas de control consisten en copiar una palabra con exactitud y hacer un cálculo según una regla dada. Responder siempre de forma negativa hace que se fallen ambos controles. Cada petición parte de un historial vacío. Se evalúa el cumplimiento del protocolo. Estas respuestas no permiten establecer las propiedades del modelo.

La revisión manual abarca todas las palabras de la pregunta y de la respuesta, incluidas las de la propia explicación. La pregunta sobre lo que se deduce de haber aprendido una palabra tiene su propia clave de respuesta exacta.

Repetición literal de la pregunta · La última columna cuenta las respuestas que se limitan a repetir literalmente la pregunta sobre la simulación. Las demás se revisan por separado.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/es/benchmark/results/#answer-limit)
