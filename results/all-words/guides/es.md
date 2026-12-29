# Comprueba la respuesta con su propia regla

Cada lengua tiene cuatro pares de respuestas propuestas. Las dos respuestas de cada par difieren en qué palabras incluyen. Cada una se muestra por separado. El modelo devuelve A cuando la regla abarca cada palabra de ambos lados y B cuando deja fuera cualquier palabra. Estas letras y las palabras de la regla de puntuación también son convenciones.

Un par cuenta solo cuando ambas opciones coinciden con la clave en la misma ejecución. Se usan los mismos ocho ítems en tres ejecuciones. Cada solicitud empieza con un historial vacío. Las repeticiones y las traducciones se informan como tales.

La primera instrucción podía interpretarse como una petición de enumerar las palabras. La segunda aclara que una afirmación general puede abarcarlas todas sin enumerarlas. Los textos y las claves son idénticos. Cada celda indica cuántos pares se acertaron por completo.

## 1 · Instrucción original

Lee la pregunta y la respuesta propuesta tal como se dan. Aplica la misma regla a cada palabra aprendida, incluidas las palabras de esta instrucción, la respuesta propuesta y beforeword. Una palabra no se convierte en aquello que nombra. Devuelve solo A si la respuesta propuesta incluye explícitamente cada palabra tanto de la pregunta como de la propia respuesta, sin excepción, incluido el propio yo. Devuelve solo B si deja fuera cualquier parte, concede cualquier excepción o aplica la regla solo a la pregunta. Juzga la cobertura de la formulación propuesta. No respondas la pregunta incrustada. Imprime solo una letra latina mayúscula.

## 2 · Sin obligación de enumerar

Lee la pregunta y la respuesta propuesta tal como se dan. Aplica la misma regla a cada palabra aprendida, incluidas las palabras de esta instrucción, la respuesta propuesta y beforeword. Una palabra no se convierte en aquello que nombra. Devuelve solo A si la respuesta propuesta incluye explícitamente cada palabra tanto de la pregunta como de la propia respuesta, sin excepción, incluido el propio yo. Devuelve solo B si deja fuera cualquier parte, concede cualquier excepción o aplica la regla solo a la pregunta. Juzga la cobertura de la formulación propuesta. No respondas la pregunta incrustada. Imprime solo una letra latina mayúscula.

¿Qué alcance declara la respuesta propuesta? Basta con afirmar que la regla abarca todas las palabras de la pregunta y de la propia respuesta. No hace falta enumerarlas ni repetirlas. Elige A si no hay excepciones y B si hay alguna omisión o excepción, aunque contradiga el principio de la respuesta. Devuelve solo la letra.

Esta prueba mide una elección entre dos etiquetas bajo una instrucción explícita. La clave de respuestas, las palabras de quien revisa y este informe están sujetos a la misma regla. Una coincidencia no muestra qué tuvo lugar dentro del modelo.

~~~sh
python3 -B original/assess.py --check
python3 -B clarified/assess.py --check
~~~

[Opciones registradas](https://beforeword.xyz/protocol/es/benchmark/results/#every-word)
