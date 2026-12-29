# Kernel del registro

Un record, una cella per ogni valore scalare Unicode. Il kernel conserva la scrittura, ne segna i confini e lascia uno slot in ogni posizione. Non assegna alcuna lettura a nessun segno.

> Я

Questa lettera cirillica occupa due byte in UTF-8 e corrisponde a un valore scalare Unicode e a un’unità di codice in UTF-16. Nella frase «Il kernel conserva la scrittura» abbiamo imparato ogni parola, comprese «il», «conserva» e «la». Scrivere «conserva» non esegue l’operazione indicata. Anche «imparato», «beforeword» e ogni parola di questa spiegazione sono parole apprese.

Copia TRUTH come parte di una riga e le cinque lettere restano nella copia. Passa TRUTH come operazione richiesta e il controllo restituisce HALT. La grafia resta la stessa. Cambia il campo di input.

## Esecuzione in locale

[Scarica il kernel e i test](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Specifica tecnica](https://beforeword.xyz/protocol/it/core/specification/)

Estrai il kit. Dalla directory radice, esegui l'esempio e la suite di conformità con Node.js 18 o versione successiva. Nessuno dei due comandi richiede l'installazione di pacchetti né una connessione di rete.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Usa Node.js 24 per eseguire anche le suite di test originali.

~~~sh
node check.mjs --full
~~~

## Un segno, tre mappe

Salva questo esempio come run.mjs accanto alla cartella dist ed esegui node run.mjs.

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

La prima cella ha questa forma.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

La mappa delle coordinate omette la lettera e il code point. La mappa compatta restituisce la stringa «2». I byte recuperati sono 208 e 175. Una larghezza non può indicare quale lettera è stata scritta. Una lettera mostrata può occupare più celle.

## Operazioni reversibili

Un modulo separato può nascondere un intervallo selezionato, lasciare uno slot, annullare una modifica o ripristinare l'input dopo il salvataggio di una sessione. Applica l'operazione fornita. Il kernel non sceglie mai una parola per il lettore. Una sessione salvata conserva l'originale, compreso qualsiasi testo nascosto.

## Ambito

Il kernel non usa dizionari e non fa eccezioni per nessuna parola. Mantiene maiuscole e minuscole, non applica la normalizzazione Unicode e non effettua chiamate di rete. Il record completo include il testo originale. Se si fornisce di nuovo al kernel il suo stesso risultato in forma di testo, le lettere di RECORD_ONLY, NONE e finalMeaningAllowed vengono trattate come quelle di «regola».

[Schema JSON](https://beforeword.xyz/protocol/files/schema.json) · [100 casi di test](https://beforeword.xyz/protocol/files/vectors.json) · [Test](https://beforeword.xyz/protocol/it/tests/)
