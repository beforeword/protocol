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
