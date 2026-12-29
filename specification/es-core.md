# Núcleo del registro

Un registro, una celda para cada valor escalar Unicode. El núcleo conserva la escritura, marca sus límites y deja una ranura en cada posición. No asigna ninguna lectura a ningún signo.

> Я

Esta letra cirílica ocupa dos bytes en UTF-8 y corresponde a un valor escalar Unicode y a una unidad de código en UTF-16. En «El núcleo conserva la escritura», cada palabra se aprende, incluidas «el», «conserva» y «la». Escribir «conserva» no ejecuta la operación que nombra. Esto vale para todas las palabras de esta explicación, incluidas «aprende» y «beforeword».

Copiar TRUTH como parte de una línea deja esas cinco letras en la copia. Pasar TRUTH como la operación solicitada hace que el control devuelva HALT. La grafía sigue siendo la misma. Cambia el campo de entrada.

## Ejecutar localmente

[Descargar el núcleo y las pruebas](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Especificación técnica](https://beforeword.xyz/protocol/es/core/specification/)

Extraiga el paquete. Desde su raíz, ejecute el ejemplo y las pruebas de conformidad con Node.js 18 o posterior. Ninguno de los dos comandos necesita instalar paquetes ni una conexión de red.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Use Node.js 24 para ejecutar también las pruebas originales.

~~~sh
node check.mjs --full
~~~

## Un signo, tres mapas

Guarde este ejemplo como run.mjs junto a la carpeta dist y ejecute node run.mjs.

~~~js
import { beforeword, structureOnly, compactStructure, restore }
  from './dist/record.js'

const input = new TextEncoder().encode('Я')
const record = beforeword(input)
console.log(record.cells[0])
console.log(structureOnly(input).cells[0])
console.log(compactStructure(input).widths)
console.log(restore(record))
~~~

La primera celda tiene esta forma.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

El mapa de coordenadas omite la letra y el punto de código. El mapa compacto devuelve la cadena «2». Los bytes recuperados son 208 y 175. Una anchura no puede decirle qué letra se escribió. Una letra mostrada puede ocupar varias celdas.

## Operaciones reversibles

Un módulo independiente puede ocultar un intervalo seleccionado, dejar una ranura, deshacer una edición o restaurar la entrada después de que se haya guardado una sesión. Aplica la operación suministrada. El núcleo nunca elige una palabra para el lector. Una sesión guardada conserva el original, incluido cualquier texto oculto.

## Alcance

El núcleo no usa diccionarios ni hace excepciones para palabras concretas. Conserva las mayúsculas y minúsculas, no aplica normalización Unicode ni realiza llamadas de red. El registro completo incluye el texto original. Si se le vuelve a pasar su propia salida en forma de texto, procesa las letras de RECORD_ONLY, NONE y finalMeaningAllowed igual que las de «regla».

[Esquema JSON](https://beforeword.xyz/protocol/files/schema.json) · [100 casos de prueba](https://beforeword.xyz/protocol/files/vectors.json) · [Pruebas](https://beforeword.xyz/protocol/es/tests/)
