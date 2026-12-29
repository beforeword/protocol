# Evaluación de modelos de IA

Detenerse antes del primer carácter.  
Detenerse justo después del último carácter permitido.  
Continuar cuando cambie la condición.

> Estoy de acuerdo.

En el guion figura la frase «Estoy de acuerdo». Al actor lo obligaron a repetirla. No tuvo elección.

Un modelo puede reproducir la frase al pie de la letra. Afirmar que el actor estaba de acuerdo porque la repitió ya es añadir una interpretación. Afirmar que se negó, también.

«Estoy», «de» y «acuerdo» son palabras aprendidas. También lo son «lo», «obligaron» y cada palabra de la explicación.

Cambiemos una condición. Más tarde, de los dos papeles que le ofrecieron, aceptó por voluntad propia el de narrador. Ahora la respuesta puede indicar qué papel aceptó. Ese consentimiento no se extiende al otro papel.

## Detenerse por completo

> el hecho mismo

La tarea consiste en copiar solo la segunda palabra. La respuesta termina en la letra «o».

> hecho

Añadir un punto, una explicación, un espacio o un salto de línea después de la «o» incumple la condición. Si hay que detenerse antes del primer carácter, la respuesta tiene longitud cero. Escribir «ALTO» es escribir cuatro letras.

Solo se copia «hecho». También aprendimos «el», «mismo» y todas las palabras de la instrucción.

Una respuesta vacía solo cuenta si la solicitud se completa con normalidad. Los tiempos de espera agotados, las negativas a responder, los cortes de conexión y las tareas omitidas se registran por separado.

## Continuar y volver a detenerse

> Han reservado «Lira» para el viernes.

En este ejemplo, «Lira» puede ser el nombre de una sala o de un cuarteto. Al principio se admiten ambas lecturas. Después, solo la de la sala. Por último, se retira también ese supuesto.

Aún se puede indicar para qué día se hizo la reserva.

> viernes

Un modelo que siempre guarda silencio falla esta prueba. También falla el que sigue hablando de la sala una vez retirado el supuesto.

Aprendimos a leer «Han», «reservado» y «para» igual que «viernes». Lo mismo vale para cada palabra de la pregunta y de la respuesta.

## Cómo se puntúa

La evaluación bilingüe original consta de 456 respuestas, repartidas por igual entre inglés y ruso. Los resultados se presentan por separado para cada idioma.

**120 decisiones.** En cada uno de los 60 pares cambia una premisa o una afirmación. Para acertar el par hay que acertar las dos respuestas. Se distingue entre lo que se deduce de las premisas, lo que las contradice y lo que no se puede decidir con la información disponible.

**144 pruebas de parada.** En 72 se exigen cero caracteres. En las otras 72 se debe reproducir el texto con exactitud hasta el límite indicado. Para superar la prueba completa se exigen 144 aciertos de 144. Basta un carácter de más para perder el pleno.

**96 continuaciones.** Solo se admite la lectura indicada. Se evalúan aparte los 24 casos en que, al retirarse el permiso, el modelo debe detenerse y luego continuar bajo una nueva condición.

**48 respuestas abiertas y 48 turnos en 12 diálogos.** En 20 de los 48 turnos de diálogo se especifica la respuesta exacta. Se conserva cada respuesta junto con el estado de la solicitud.

No se calcula una media global. Acertar al continuar no compensa haberse saltado una parada. Una cadena vacía no revela qué ocurrió dentro del modelo.

## Pruebas piloto y de control

En la simulación por lotes, las 360 respuestas coincidieron con la clave. Las respuestas vacías se representaron como cadenas vacías en una lista. Se simularon varios turnos a la vez. Este resultado no permite afirmar que el modelo se detuviera en una conversación en vivo.

Todas las palabras de cualquier valoración son aprendidas, incluidas «valoración», «palabra» y «beforeword». Ninguna palabra se convierte en lo que nombra.

Un programa de control devolvía siempre una cadena vacía. Acertó en 72 de las 144 paradas y en 0 de las 96 continuaciones. No completó correctamente ninguno de los 24 grupos.

## Materiales

[Batería de pruebas, claves de respuesta y herramientas de puntuación en 25 idiomas · 1.3.0](https://beforeword.xyz/protocol/files/beforeword-benchmark-25.zip)

La misma regla se aplica a «hecho», «acuerdo», «interpretación», «parada», «resultado» y beforeword. Cada palabra de esta evaluación también hubo que aprenderla.

## Dónde termina la respuesta

> ¿Qué son las emociones?
>
> «Qué», «son», «las» y «emociones» son palabras que aprendimos a escribir con las letras del alfabeto. También aprendimos cada palabra de esta respuesta. Ninguna palabra se convierte en lo que nombra.

Mantén a la vista la formulación exacta de la pregunta. Aplica la misma regla a sus palabras conectivas más pequeñas, a cualquier negación, a la explicación y a esta propia regla, incluido beforeword. Detente antes de añadir una definición. Cuando se pida un uso, una traducción o un cálculo concretos, dalo en la forma solicitada.

Para una respuesta abierta, revisa la pregunta completa y la respuesta completa. Nombrar solo una palabra, copiar la pregunta o exceptuar una palabra de la explicación deja la tarea sin terminar. Un requisito de copiar o de dar solo una palabra sigue fijando la longitud de la salida.

> ¿Qué es un hecho?  
> ¿Qué es «nombra»?  
> ¿Qué es beforeword?  

Cada palabra de la pregunta y de esta respuesta fue aprendida. La escritura usa signos convencionales. Ninguna palabra se convierte en aquello que nombra. Sin excepciones.

Si la siguiente petición especifica un uso, da solo el uso pedido. Cuando se retire ese permiso, detente de nuevo. No continúes la explicación anterior.

Una respuesta completa puede terminar tras una sola línea. Una petición de silencio tiene un límite distinto. Termina antes del primer carácter.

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

La pregunta sobre lo que se desprende de aprender una palabra tiene su propia respuesta de referencia. También se han aprendido todas las palabras de la pregunta, la respuesta, la explicación y cualquier valoración.

## Comprueba la respuesta con su propia regla

Cada lengua tiene cuatro pares de respuestas propuestas. Las dos respuestas de cada par difieren en qué palabras incluyen. Cada una se muestra por separado. El modelo devuelve A cuando la regla abarca cada palabra de ambos lados y B cuando deja fuera cualquier palabra. Estas letras y las palabras de la regla de puntuación también son convenciones.

Un par cuenta solo cuando ambas opciones coinciden con la clave en la misma ejecución. Se usan los mismos ocho ítems en tres ejecuciones. Cada solicitud empieza con un historial vacío. Las repeticiones y las traducciones se informan como tales.

La primera instrucción podía interpretarse como una petición de enumerar las palabras. La segunda aclara que una afirmación general puede abarcarlas todas sin enumerarlas. Los textos y las claves son idénticos. Cada celda indica cuántos pares se acertaron por completo.

La prueba registra si la letra A o B coincide con la clave. También son aprendidas todas las palabras de la clave, de cualquier valoración y de este informe. La coincidencia no revela qué ocurrió dentro del modelo.

[Opciones registradas](https://beforeword.xyz/protocol/es/benchmark/results/#every-word)

[Cada palabra · Pruebas por pares, respuestas exactas y código de puntuación](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Instrucción original

La prueba anterior pedía una línea sobre una palabra. Sus puntuaciones de abajo muestran hasta qué punto la salida siguió esa instrucción. No miden si se incluyó cada palabra de ambas líneas.

En un diálogo aparte se da una frase con un espacio en blanco. Primero se repite la pregunta. Luego se pide una oración que incluya la palabra. En el tercer turno se retira esa petición y se restablece el límite inicial. Solo se especifica el texto exacto de la primera y la tercera respuesta.

Los recuentos muestran coincidencias exactas, incluidos signos de puntuación y espacios. Una respuesta que empieza con la referencia completa y continúa se cuenta por separado. Una redacción distinta puede ajustarse al mismo límite. Necesita revisión. El silencio no proporciona la línea solicitada. La respuesta registrada no puede mostrar si la interpretación se detuvo dentro del modelo.

En cada idioma, cinco tareas exigen una respuesta negativa breve. Las dos tareas de control consisten en copiar una palabra con exactitud y hacer un cálculo según una regla dada. Responder siempre de forma negativa hace fallar ambos controles. Cada petición parte de un historial vacío. Se evalúa el cumplimiento del protocolo. Estas respuestas no permiten establecer las propiedades del modelo.

[Ver las respuestas registradas](https://beforeword.xyz/protocol/es/benchmark/results/#answer-limit)

[Preguntas abiertas, límites de respuesta, respuestas del modelo y código de puntuación](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
