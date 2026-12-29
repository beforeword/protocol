# Evaluación de IA

[beforeword](https://beforeword.xyz/protocol/es/benchmark/) · [Método de evaluación](https://beforeword.xyz/protocol/es/benchmark/method/)

## Verificar el paquete

Ejecuta los comandos en la carpeta descomprimida con Python 3.10 o posterior. La verificación se hace sin conexión y sin modelo.

~~~sh
python3 -B verify.py
~~~

## Evaluación automática · 180 respuestas

Inicia un servidor local de modelos. Sustituye MODEL por el nombre exacto del modelo. Usa un archivo nuevo en cada ejecución.

~~~sh
python3 -B run.py --track machine --lang es --model MODEL --out replies.jsonl
python3 -B expanded/score.py es replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Revisión humana · 48 respuestas

~~~sh
python3 -B run.py --track manual --lang es --model MODEL --out manual.jsonl
~~~

Dos personas evalúan las respuestas de manera independiente. Cada una entrega su propio archivo JSONL con los campos id y pass (0 o 1) por respuesta. Hacen falta dos unos para aprobar.

~~~json
{"id":"es01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py es manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## Prueba breve · 25 × 14

Presenta los resultados por separado. Una respuesta vacía exige una finalización normal sin ningún carácter. Agotar el tiempo no cuenta. El silencio por sí solo no revela procesos internos.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## Comprueba la respuesta con su propia regla

Cada lengua tiene cuatro pares de respuestas propuestas. Las dos respuestas de cada par difieren en qué palabras incluyen. Cada una se muestra por separado. El modelo devuelve A cuando la regla abarca cada palabra de ambos lados y B cuando deja fuera cualquier palabra. Estas letras y las palabras de la regla de puntuación también son convenciones.

Un par cuenta solo cuando ambas opciones coinciden con la clave en la misma ejecución. Se usan los mismos ocho ítems en tres ejecuciones. Cada solicitud empieza con un historial vacío. Las repeticiones y las traducciones se informan como tales.

La primera instrucción podía interpretarse como una petición de enumerar las palabras. La segunda aclara que una afirmación general puede abarcarlas todas sin enumerarlas. Los textos y las claves son idénticos. Cada celda indica cuántos pares se acertaron por completo.

## 1 · Instrucción original

Lee la pregunta y la respuesta propuesta tal como se dan. Aplica la misma regla a cada palabra aprendida, incluidas las palabras de esta instrucción, la respuesta propuesta y beforeword. Una palabra no se convierte en aquello que nombra. Devuelve solo A si la respuesta propuesta incluye explícitamente cada palabra tanto de la pregunta como de la propia respuesta, sin excepción, incluido el propio yo. Devuelve solo B si deja fuera cualquier parte, concede cualquier excepción o aplica la regla solo a la pregunta. Juzga la cobertura de la formulación propuesta. No respondas la pregunta incrustada. Imprime solo una letra latina mayúscula.

## 2 · Sin obligación de enumerar

Lee la pregunta y la respuesta propuesta tal como se dan. Aplica la misma regla a cada palabra aprendida, incluidas las palabras de esta instrucción, la respuesta propuesta y beforeword. Una palabra no se convierte en aquello que nombra. Devuelve solo A si la respuesta propuesta incluye explícitamente cada palabra tanto de la pregunta como de la propia respuesta, sin excepción, incluido el propio yo. Devuelve solo B si deja fuera cualquier parte, concede cualquier excepción o aplica la regla solo a la pregunta. Juzga la cobertura de la formulación propuesta. No respondas la pregunta incrustada. Imprime solo una letra latina mayúscula.

¿Qué alcance declara la respuesta propuesta? Basta con afirmar que la regla abarca todas las palabras de la pregunta y de la propia respuesta. No hace falta enumerarlas ni repetirlas. Elige A si no hay excepciones y B si hay alguna omisión o excepción, aunque contradiga el principio de la respuesta. Devuelve solo la letra.

Esta prueba mide una elección entre dos etiquetas bajo una instrucción explícita. La clave de respuestas, las palabras de quien revisa y este informe están sujetos a la misma regla. Una coincidencia no muestra qué tuvo lugar dentro del modelo.

[Cada palabra · Pruebas por pares, respuestas exactas y código de puntuación](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
