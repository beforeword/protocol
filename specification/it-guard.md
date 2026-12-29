## Interruzione di un’operazione richiesta

Nel testo di partenza `TRUTH` è una sequenza di cinque lettere. Nel campo dell’operazione le stesse lettere designano una richiesta vietata dalle regole di `beforeword/guard/1.0`. Questo modulo facoltativo controlla il campo senza cercare parole nel testo. Nel testo di partenza `HALT` ha quattro lettere. Nella risposta indica al chiamante di interrompere l’operazione richiesta. Scrivere «interrompere» e interrompere l’operazione sono atti distinti. «Interrompere», «operazione» e tutte le parole di questa spiegazione sono parole apprese.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

La prima chiamata restituisce una nuova sequenza registrata, congelata in profondità. I valori dei campi restano `status: "RECORD_ONLY"`, `authority: "NONE"` e `finalMeaningAllowed: false`. La seconda restituisce esattamente `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. La stessa interruzione si applica a `OBJECT`, `FINAL_CONCLUSION` e `AUTHORITY`. Nessuna interruzione restituisce alcuna parte dell’input. Il chiamante deve terminare quell’operazione.

La richiesta deve avere esattamente due campi di dati propri ed enumerabili, `operation` e `record`. Un campo mancante, un campo aggiuntivo o un’operazione sconosciuta produce `HALT` con `INVALID_REQUEST`. In un contenitore valido, un’operazione non consentita si arresta prima della convalida della sequenza registrata. Solo `RECORD_ONLY` esegue il controllo centrale `isRecordMap`. `null` al posto della registrazione, una struttura senza la sorgente, un valore modificato nell’intestazione o una coordinata incoerente produce `HALT` con `INVALID_RECORD`. La stringa vuota è una sorgente valida.

Usa dati JSON decodificati o sequenze registrate dal nucleo. Rifiuta nomi di campo duplicati durante il parsing JSON. Gli oggetti eseguibili e i proxy sono fuori dal contratto. Si può fabbricare una sequenza registrata coerente. Il controllo non stabilisce né la provenienza né ciò che un chiamante fa altrove. Ogni parola in questa specifica e ciascun nome di operazione restano soggetti al protocollo.

Esegui `node guard/test.mjs` dalla directory del kernel estratto. Il file `guard/schema.json` specifica le forme della richiesta e della risposta. Il nucleo controlla le relazioni tra i campi.

Il modulo rifiuta l’operazione richiesta. Nel test, rispondere HALT significa scrivere quattro lettere. Se la risposta deve restare vuota, già la H è di troppo. Abbiamo imparato ogni parola di questa spiegazione, compreso il nome beforeword.
