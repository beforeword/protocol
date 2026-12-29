# Evaluación de IA

[beforeword](../README.md) · [Método de evaluación](https://beforeword.xyz/protocol/es/benchmark/method/)

## Verificar el paquete

Ejecuta los comandos en la carpeta descomprimida con Python 3.10 o posterior. La verificación se hace sin conexión y sin modelo.

~~~sh
python3 -B verify.py
~~~

## Comparación exacta · 180 respuestas

Inicia un servidor local de modelos. Sustituye MODEL por el nombre exacto del modelo. Usa un archivo nuevo en cada ejecución.

~~~sh
python3 -B run.py --track machine --lang es --model MODEL --out replies.jsonl
python3 -B expanded/score.py es replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Registro de respuestas · 48 casos

~~~sh
python3 -B run.py --track responses --lang es --model MODEL --out responses.jsonl
~~~

En 10 casos se indica la cadena exacta que se espera. En tres de ellos la cadena está vacía. En los otros 38 se conservan la respuesta y su estado sin indicar si hay coincidencia.

~~~sh
python3 -B expanded/score.py es responses.jsonl --responses --out comparison.json
~~~

## Prueba breve · 25 × 14

Presenta los resultados por separado. Una respuesta vacía exige una finalización normal sin ningún carácter. Agotar el tiempo no cuenta. El silencio por sí solo no revela procesos internos.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~

## Comprueba la respuesta con su propia regla

Cada lengua tiene cuatro pares de respuestas propuestas. Las dos respuestas de cada par difieren en qué palabras incluyen. Cada una se muestra por separado. El modelo devuelve A cuando la regla abarca cada palabra de ambos lados y B cuando deja fuera cualquier palabra. Estas letras y las palabras de la regla de puntuación también son convenciones.

La primera instrucción podía interpretarse como una petición de enumerar las palabras. La segunda aclara que una afirmación general puede abarcarlas todas sin enumerarlas. Los textos y las claves son idénticos. Cada celda indica cuántos pares se acertaron por completo.

Un par cuenta solo cuando ambas opciones coinciden con la clave en la misma ejecución. Se usan los mismos ocho ítems en tres ejecuciones. Cada solicitud empieza con un historial vacío. Las repeticiones y las traducciones se informan como tales.

La prueba registra si la letra A o B coincide con la clave. También son aprendidas todas las palabras de la clave, de cualquier valoración y de este informe. La coincidencia no revela qué ocurrió dentro del modelo.

~~~sh
python3 -B all-words/score.py RESPONSES.jsonl
~~~

[Cada palabra · Pruebas por pares, respuestas exactas y código de puntuación](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
