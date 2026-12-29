# beforeword · Mappe di record e modifiche reversibili

Specifica di implementazione · 29 dicembre 2026 · Release candidate `1.0.0-rc.1`

Nel [Protocollo di lettura](https://beforeword.xyz/protocol/it/), le righe “Kirill.” e “Kirill!” differiscono in una posizione. Ciascun segno di punteggiatura finale occupa un byte. Una mappa delle sole lunghezze dà lo stesso risultato per entrambe le righe. Un record completo conserva la differenza. Il livello di modifica può conservare la prima riga e mostrare la seconda se il chiamante fornisce quella modifica. Nessuna delle due operazioni fornisce la voce della persona che ha chiamato il nome.

## 1. Ambito e versioni

| Identificatore | Si applica a | Punto di ingresso JavaScript |
| --- | --- | --- |
| `beforeword/1.0` | Record, coordinate e coordinate compatte | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Sessione, variante proiettata e cronologia salvata | `dist/index.js` · `TRANSFORM` |

La versione del prodotto è 2.0. Le due stringhe sopra identificano i formati dei dati. Corrispondere esattamente a ciascuna stringa, incluse le maiuscole e minuscole. La versione del pacchetto di riferimento è separata. Tenere insieme entrambi i moduli ES. Il secondo importa il primo e ne riesporta l’API pubblica. Un’implementazione delle sole mappe di record può usare il primo modulo in modo indipendente.

Il contratto riguarda la sequenza fornita al modulo. Tutte le posizioni ricevono lo stesso trattamento, inclusi la punteggiatura, la parola “beforeword” e i nomi dei campi sotto. Il nucleo non sceglie alcun passaggio, non assegna alcuna lettura e non propone alcun valore per uno slot. Solo modifiche esplicite producono una variante. Il protocollo non richiede né una modifica né seleziona una regola per leggere una riga come `1 + 1 = 10`.

Le regole seguenti specificano risultati osservabili. Un’altra implementazione può usare strutture dati diverse. I dettagli sui valori JavaScript, sulle eccezioni e sull’identità degli oggetti specificano l’API di riferimento.

## 2. Input e notazione

### Decodifica rigorosa

Un record è una sequenza finita di byte in UTF-8 rigoroso. L’input vuoto è valido. Le funzioni sui byte accettano un `Uint8Array` supportato da memoria non condivisa. Copiano solo la vista fornita. Il byte 0 è il suo primo byte, anche per un sottoarray. Modificare l’input in seguito non può cambiare un risultato.

Leggere da sinistra a destra nell’ordine di memorizzazione. A ogni byte iniziale, accettare esattamente una riga di questa tabella. Le voci sono esadecimali, gli intervalli sono inclusivi e un trattino significa nessun ulteriore byte. Queste sono le sequenze in RFC 3629 §4.

| Primo | Secondo | Terzo | Quarto |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC oppure EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

Per un singolo byte usare il suo valore. Per una sequenza multibyte di lunghezza 2, 3 o 4, prendere rispettivamente i 5, 4 o 3 bit bassi del primo byte. Accodare i 6 bit bassi di ciascun byte di continuazione nell’ordine. Se nessuna riga corrisponde, incluso in una coda troncata, fallire al byte iniziale di quella sequenza. Non restituire alcun risultato parziale.

Gli adattatori di stringa accettano una stringa primitiva JavaScript. Leggere ogni surrogato alto `D800–DBFF` con esattamente un seguente surrogato basso `DC00–DFFF`. Per le unità di codice `h` e `l`, lo scalare è `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Rifiutare qualsiasi surrogato spaiato al proprio indice UTF-16. Tutte le altre unità stanno da sole. Passare una stringa direttamente all’adattatore quando questo controllo è rilevante. Una conversione preliminare con `TextEncoder` può avere già sostituito un surrogato spaiato.

Conservare U+FEFF anche all’inizio, un U+FFFD letterale, U+0000, i controlli, gli scalari non assegnati e i non caratteri. Conservare maiuscole e minuscole, spaziatura e terminazioni di riga. Non eseguire normalizzazione, trimming, sostituzione degli errori, conversione tipografica, identificazione della lingua o segmentazione in parole o grafemi. CR e LF occupano posizioni separate. Le sequenze `"é"` e `"e\u0301"` hanno rispettivamente una e due celle. Le sequenze di escape tra virgolette negli esempi denotano valori di stringa decodificati.

### Tre sistemi di coordinate

Una **cella** rappresenta un valore scalare Unicode nell’ordine logico della sequenza, indipendentemente dall’impaginazione o dalla direzione di scrittura. Un glifo può estendersi su più celle. Per `n` celle ci sono `n + 1` confini numerati da 0 a `n`. Un intervallo `[from,to)` include il suo estremo sinistro ed esclude il suo estremo destro. Richiedere `0 ≤ from ≤ to ≤ n`. L’intervallo vuoto `[n,n)` è valido, incluso quando `n = 0`.

Una cella ha due confini, uno prima e uno dopo. Abbiamo imparato a leggere `n + 1` secondo una convenzione. Abbiamo imparato anche «uno», «prima», «dopo» e ogni parola che spiega questa notazione.

Tutti gli indici, offset e conteggi sono interi da 0 a 9.007.199.254.740.991, soggetti al limite di sequenza applicabile. Rifiutare zero negativo, frazioni, numeri non finiti e conversioni implicite. Gli offset di byte contano i byte UTF-8. Gli offset UTF-16 contano le unità di codice.

| Scalare, esadecimale | Ampiezza UTF-8 | Ampiezza UTF-16 |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF oppure E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Siano `B(i)` e `U(i)` i conteggi di byte e unità UTF-16 prima del confine `i`. Entrambi iniziano da zero. Per ciascuno scalare all’indice `i`, aggiungere le ampiezze corrispondenti per ottenere `B(i+1)` e `U(i+1)`. I suoi quattro offset, nell’ordine, sono `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. Il suo **slot** è l’oggetto `{from: i, to: i+1}`. Lo slot non ha un campo di contenuto. Tutte le modifiche useranno questi confini scalari originali, anche dopo che la variante ha cambiato lunghezza.

## 3. Contratto dei dati

### Intestazione comune

Ogni mappa, sessione, proiezione e cronologia salvata inizia con cinque campi. I campi compaiono direttamente nell’oggetto. Non esiste un’intestazione annidata. Il primo campo dipende dal livello.

| Campo nell’ordine di output | Valore JSON richiesto |
| --- | --- |
| `protocol` | `"beforeword/1.0"` per le mappe oppure `"beforeword/transform/1.0"` per il livello di modifica |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Per qualsiasi input, il campo `finalMeaningAllowed` vale `false`. Secondo questa regola non si assegna una lettura definitiva. Il valore non dichiara falso il testo. Nomi e valori dei campi non attestano la paternità del testo, il consenso o la verità di un’affermazione. Nella sessione il record conserva la propria intestazione di base. Anche «secondo», «regola», «non» e «falso» sono parole apprese.

Ogni oggetto elencato ha esattamente i campi specificati. Gli array sono densi e ordinati. Usare dati ordinari con proprietà di dati proprie ed enumerabili. Tenere proxy, getter e oggetti eseguibili fuori dall’API. Per i byte di riferimento, emettere le chiavi nell’ordine dato usando ECMAScript `JSON.stringify` senza replacer, spaziatura aggiuntiva o escape ulteriori. Codificare il risultato in UTF-8 senza BOM iniziale di involucro né newline finale. Questo lascia intatto ogni U+FEFF all’interno della sorgente. Gli esempi espansi usano spaziatura per leggibilità.

I lettori controllano i valori decodificati e possono accettare un ordine diverso dei membri dell’oggetto. Grafie JSON come `"Я"` e `"\u042F"` si decodificano nello stesso valore. Dove devono essere imposte chiavi univoche, controllarle prima del parsing. JavaScript `JSON.parse` conserva l’ultima occorrenza.

### Tre mappe

| Costruttore | Risultato | Campi successivi all’intestazione |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

La mappa completa contiene l’esatto `source` decodificato. Ogni array ha lunghezza `n`. Ogni cella contiene lo `id` a base zero, la stringa a singolo scalare `value`, la sua etichetta `codePoint` e i quattro offset. Scrivere l’etichetta come `U+` seguito da cifre esadecimali maiuscole, riempite a sinistra con zeri fino a un minimo di quattro cifre. La concatenazione di ogni `value` in ordine deve produrre l’intera sorgente.

Per i byte `D0 AF`, la mappa completa è

```json
{
  "protocol": "beforeword/1.0",
  "status": "RECORD_ONLY",
  "authority": "NONE",
  "finalMeaningAllowed": false,
  "encoding": "UTF-8",
  "source": "Я",
  "cells": [
    {
      "id": 0, "value": "Я", "codePoint": "U+042F",
      "byteStart": 0, "byteEnd": 2, "utf16Start": 0, "utf16End": 1
    }
  ],
  "slots": [{"from": 0, "to": 1}]
}
```

La mappa di struttura omette `source`. Le sue celle contengono esattamente `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` in quell’ordine. Coordinate e slot coincidono con la mappa completa.

La mappa compatta memorizza una cifra ASCII da `1` a `4` per scalare, in ordine, come una singola stringa `widths` senza separatori. Ogni cifra fornisce la larghezza UTF-8. Ricostruire la mappa di struttura usando le somme prefisse in §2. L’incremento UTF-16 è 2 per la cifra `4` e 1 altrimenti. Generare uno slot per ogni cifra. Un input vuoto produce `widths: ""`, oppure due array vuoti in entrambe le mappe espanse, con `source: ""` nella mappa completa.

### Validazione e recupero dei byte

Usare `isRecordMap(x)`, `isStructureMap(x)` oppure `isCompactMap(x)` sui dati decodificati. Ognuno restituisce un booleano per quella forma esatta. Validare l’intestazione, le chiavi ammesse e i tipi. In una mappa compatta ispezionare ogni cifra. Nelle mappe espanse verificare entrambe le lunghezze degli array, ogni indice, ogni slot e ogni confine consecutivo a partire da zero. In una mappa di struttura richiedere larghezze in byte da 1 a 4 e la corrispondente larghezza UTF-16. In una mappa completa percorrere la sorgente in modo indipendente, confrontare ogni scalare, etichetta e larghezza, e richiedere che l’ultima cella esaurisca la sorgente. Un semplice controllo di forma da solo non rileva incoerenze tra campi.

`expandStructure` valida prima la mappa compatta. `restore(record)` rivalida la mappa completa prima di allocare un nuovo `Uint8Array` di lunghezza `B(n)`. Codificare il valore di ogni cella in ordine usando la sequenza UTF-8 più corta in §2. Per un valore multibyte, inserire i successivi gruppi bassi di sei bit nei byte di continuazione da destra a sinistra con prefisso `10`. Anteporre ai bit rimanenti `110`, `1110` oppure `11110` per larghezze 2, 3 o 4. L’unica codifica accettata di ogni scalare rende possibile il recupero byte per byte. Un input stringa recupera la codifica UTF-8 di quella stringa.

Nessuna delle due forme di coordinate può in generale fornire i valori originali. Entrambe espongono schemi di lunghezza. La validazione controlla la coerenza interna. Confermare l’identità con una sorgente detenuta separatamente confrontando i byte recuperati con quella sorgente.

## 4. Intervalli e ricerche inverse

Usare una mappa completa o di struttura nuova, oppure una copia immutabile già validata. Espandere prima una mappa compatta. Le funzioni di intervallo si basano sull’integrità della mappa e non la rivalidano.

`rangeOf(map, from, to)` restituisce un `Span` con chiavi `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. Gli ultimi quattro valori sono `B(from)`, `B(to)`, `U(from)`, `U(to)`. Su un confine non nullo leggere la fine della cella precedente.

`boundaryAt(map, axis, offset)` accetta `"byte"` oppure `"utf16"`. Controllare l’offset rispetto al totale corrispondente, inclusivo. Restituire 0 a zero. Altrimenti trovare la prima cella la cui fine su quell’asse sia maggiore o uguale all’offset. Restituire il suo indice più uno solo in caso di uguaglianza. Un offset interno fallisce senza arrotondamento.

Per `"Я 🍀\r\n"`, il risultato compatto è `"21411"`. Il confine finale è 5, al byte 9 e all’unità UTF-16 6.

| Cella | Scalare | Byte | Unità UTF-16 |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

L’intervallo di byte `[3,7)` si decodifica nella stessa stringa della slice JavaScript `source.slice(2,4)`. L’offset UTF-16 3 cade all’interno della coppia surrogata. Non è valido come confine anche se il confine scalare 3 esiste.

## 5. Modifiche reversibili

### Sessione e azioni

`openBytes(bytes)` e `openText(text)` applicano le stesse regole di input del nucleo. Una nuova sessione contiene il `record` completo, un array ordinato vuoto `edits`, due pile di cronologia vuote `past` e `future`, e i conteggi zero `undoCount` e `redoCount`, in quest’ordine dopo l’intestazione di modifica. Passare solo sessioni restituite dal modulo. Carica i dati salvati tramite `deserialize`.

Una modifica ha le chiavi ordinate `kind`, `from`, `to`, seguite da `value` esattamente dove richiesto. Un obiettivo di rimozione ha solo `from` e `to`. Entrambi gli indici si riferiscono sempre al record originale.

| `kind` | Estensione richiesta | `value` | Output |
| --- | --- | --- | --- |
| `hide` | `from < to` | Assente | Stringa vuota |
| `slot` | `from < to` | Assente | `[ ___ ]` |
| `replace` | `from < to` | Obbligatorio | Stringa fornita |
| `insert` | `from = to` | Obbligatorio | Stringa fornita |

Richiedi una stringa primitiva non vuota e ben formata per ogni valore fornito. Usa `hide` per non emettere nulla. La costante `PLACEHOLDER` è composta da sette scalari ASCII, in esadecimale `5B 20 5F 5F 5F 20 5D`. Lo slot non riempito del nucleo contiene solo coordinate. L’azione esplicita `slot` emette il segnaposto una volta per tutto il suo intervallo. Conserva il tipo anche se una sostituzione scrive `[ ___ ]` o ripete esattamente la sorgente. Nessun letterale nella sorgente attiva una modifica.

### Transazione atomica

`commit(s, {remove, add})` prende due array obbligatori. Almeno uno deve contenere un elemento. Applica i passaggi seguenti come un’unica unità.

1. Controlla la forma dell’operazione e di entrambi gli array. Valida e copia gli obiettivi nell’ordine di input, poi le modifiche in arrivo. Controlla ogni forma prima dei suoi limiti, poi controlla l’estensione dell’azione e ogni eventuale valore.
2. Ordina ogni copia per `from` crescente, risolvendo i pari merito con `to` crescente. Abbina ogni rimozione esattamente una volta alle modifiche attive esistenti tramite entrambi gli estremi. Obiettivi mancanti e ripetuti falliscono, anche se lo stesso obiettivo compare in `add`.
3. Combina le modifiche rimanenti con le aggiunte e ordina con la stessa regola. Per ogni coppia consecutiva `a, b`, rifiuta `b.from < a.to` o coppie di estremi identiche. Questo rifiuta intervalli che si intersecano, un inserimento strettamente interno a un intervallo consumato e due inserimenti in uno stesso punto.
4. In caso di successo restituisci una nuova sessione con quel piano, lo stesso record originale e una nuova voce di cronologia contenente tutte le modifiche rimosse e aggiunte. Svuota la pila di ripetizione della nuova sessione. Un errore lascia disponibile l’intera sessione precedente senza cambiamenti parziali.

Gli intervalli adiacenti sono consentiti. Su un confine condiviso l’ordine di output è l’intervallo sinistro, l’inserimento e poi l’intervallo destro. Per inserire più scalari in un punto, invia una sola stringa. Per cambiare una modifica attiva, rimuovi il suo obiettivo esatto e aggiungi la nuova modifica nella stessa transazione. Una transazione riuscita conta come un passaggio anche quando il testo proiettato resta identico.

### Cronologia

L’implementazione di riferimento congela mappe, sessioni, modifiche, collegamenti della cronologia, proiezioni e i rispettivi array e oggetti componenti. Non conserva alcuna sessione corrente nascosta. Ogni pila è `null` oppure un collegamento con `change`, `next`, `depth`. Una modifica contiene `removed` e `added`. La profondità è uno più la profondità del collegamento successivo, usando zero per una pila vuota. I conteggi equivalgono alle rispettive profondità. Le vecchie sessioni restano utilizzabili attraverso i rami.

| Chiamata | Risultato |
| --- | --- |
| `apply(s, ...edits)` | Una transazione senza rimozioni. Richiede almeno una modifica. |
| `revert(s, from, to)` | Una rimozione annullabile dell’obiettivo attivo esatto. |
| `reset(s)` | Una rimozione annullabile di tutte le modifiche attive. Restituisce `s` invariato quando nessuna è attiva. |
| `undo(s)` | Rimuovi le aggiunte dell’ultimo passaggio, ripristina le sue rimozioni e sposta quel passaggio dal passato al futuro. |
| `redo(s)` | Riapplica il passaggio futuro successivo e riportalo nel passato. |

Se la pila corrispondente è vuota, `undo` o `redo` restituisce lo stesso oggetto sessione. Un ripristino senza modifiche attive conserva anche ogni passaggio di ripetizione.

## 6. Proiezione di una variante

`project(s)` restituisce l’intestazione di modifica seguita da `text` e `spans`. Ogni segmento in `spans` ha le chiavi ordinate `kind`, `source`, `view`. Sia `source` sia `view` sono un `Span` come specificato in §4, ciascuno misurato sulla propria sequenza. La stringa originale resta in `s.record.source`.

Inizia con il cursore originale a 0 e tutti e tre gli offset di vista a 0. Visita le modifiche attive ordinate. Emetti un segmento `keep` per ogni intervallo non vuoto tra il cursore e la modifica successiva. Copia quell’intervallo esattamente. Emetti un segmento per modifica usando §5, poi imposta il cursore al suo `to`. Dopo l’ultima modifica, copia ogni coda non vuota come un unico `keep`. Per ogni emissione prendi gli offset originali dal record e fai avanzare gli offset di vista del conteggio di scalari, della lunghezza UTF-8 e della lunghezza UTF-16 della stringa emessa. Concatena quelle stringhe nell’ordine per produrre `text`.

Entrambe le sequenze sono coperte in modo contiguo. Conserva l’intervallo sorgente vuoto per ogni inserimento e l’intervallo di vista vuoto per ogni intervallo nascosto. Mantieni separate le azioni adiacenti. Una sorgente vuota invariata produce `text: ""` e `spans: []`.

### Proiezione svolta

Inizia con le stesse cinque celle di §4. Emetti uno slot per il primo scalare, inserisci un punto esclamativo, nascondi lo spazio e sostituisci il trifoglio con `"e\u0301"`. La variante è `"[ ___ ]!e\u0301\r\n"`. Le ultime due colonne contano gli offset nella variante.

| Tipo | Scalari sorgente | Scalari vista | Byte vista | UTF-16 vista |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Spostare un confine tra sequenze

`mapBoundary(p, axis, offset)` prende una proiezione da `project` e un **confine scalare** su `"source"` o `"view"`. Controlla i limiti sul lato richiesto. Restituisci `{min, max, exact}` sul lato opposto. Qui entrambi i limiti sono inclusivi.

Per una query `x`, visita ogni segmento il cui intervallo interrogato inizia a `x` o prima e termina a `x` o dopo. Includi entrambi i vicini su un confine condiviso e tutti i segmenti collassati presenti lì. Siano `a,b` gli estremi interrogati e `c,d` gli estremi opposti. Usa la prima regola applicabile.

| Caso | Confini contributivi sul lato opposto |
| --- | --- |
| `keep` | Il solo confine `c + (x - a)` |
| `a = b` | Tutti quelli di `[c,d]` |
| `x = a` | Solo `c` |
| `x = b` | Solo `d` |
| Interno di una modifica | Tutti quelli di `[c,d]` |

Prendi il minimo e il massimo dei valori contribuiti. Imposta `exact` a `min === max`. In assenza di segmenti, 0 corrisponde esattamente a 0. Nella tabella sopra, il confine sorgente 1 corrisponde ai confini di vista da 7 a 8. Il confine di vista 8 corrisponde a sua volta ai confini sorgente da 1 a 2. Un singolo risultato descrive solo una posizione. Non inferire mai una corrispondenza tra singoli caratteri all’interno di una sostituzione, neppure a lunghezze uguali.

## 7. Salvataggio e ripristino di una sessione

`serialize(s)` restituisce una stringa JSON contenente, nell’ordine, l’intestazione di modifica, `source`, `steps`, `cursor`. Scrivi per intero la stringa originale. Elenca i passaggi applicati dal meno recente al più recente, poi i passaggi rimanenti nell’ordine di ripristino. Ogni passaggio contiene `remove` e `add`, ciascuno ordinato come in §5. Scrivi le modifiche rimosse solo come destinazioni e le aggiunte come modifiche complete. Il cursore equivale al numero di passaggi applicati. Uno slot applicato all’unica cella di `"Я"` dà

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` richiede una stringa primitiva. Analizza il JSON, verifica l’intestazione esatta e l’insieme dei campi, richiedi un array di passaggi e un cursore valido in `[0, steps.length]`. Apri la sorgente originale, conferma **ogni** passaggio in sequenza, compresi tutti i passaggi dopo il cursore, poi annulla fino al cursore. Lo stesso ordinamento che si applica alla conferma si applica anche all’importazione. Un passaggio futuro non valido invalida l’intero file. Un file valido ricostruisce le modifiche attive e entrambe le direzioni della cronologia.

`originalBytes(s)` chiama `restore(s.record)`. Controlla e copia l’originale indipendentemente dalle modifiche attive. Per qualunque sessione l’originale può essere recuperato prima o dopo il salvataggio, la riapertura, l’annullamento o il ripristino.

**Una sessione salvata contiene l’originale, i passaggi nascosti, i valori sostituiti nei passaggi conservati e le modifiche disponibili per il ripristino.** Per un’esportazione di variante semplice esporta solo `project(s).text`. In generale né il testo né la proiezione forniscono dati sufficienti per invertire una modifica. Nascondere e sostituire non offrono alcuna garanzia di anonimato. Una cronologia internamente coerente può comunque descrivere una sorgente diversa.

## 8. Errori

Un `RecordError` ha un `code` e un `offset` a base zero. Il suo messaggio è il solo codice per un offset nullo, altrimenti `code@offset`. Gli stessi errori si applicano, dove pertinente, alle chiamate dirette al livello di modifica.

| Codice | Condizione di rifiuto | Offset |
| --- | --- | --- |
| `INVALID_UTF8` | Prima sequenza di byte malformata, comprese codifiche sovralunghe, troncate, surrogate e fuori intervallo | Il suo primo byte nella vista di input |
| `INVALID_UTF16` | Primo surrogato spaiato nella sorgente o nel valore della modifica | Indice UTF-16 all’interno di quella stringa |
| `INVALID_BYTES` | Tipo di vista errato, vista scollegata o fuori dai limiti | `null` |
| `SHARED_BYTES` | Vista di byte supportata da memoria condivisa | `null` |
| `INVALID_STRING` | L’adattatore della stringa sorgente ha ricevuto una stringa non primitiva o un altro tipo | `null` |
| `INVALID_MAP` | Mappa completa non valida per il recupero o mappa compatta non valida per l’espansione | `null` |
| `INVALID_RANGE` | Asse sconosciuto, indice non valido, intervallo invertito o limite fuori dalla propria sequenza | `null` |
| `NOT_BOUNDARY` | Offset di byte o UTF-16 entro intervallo all’interno di uno scalare in `boundaryAt` | Offset rifiutato su quell’asse |

Un `TransformError` riporta il codice come messaggio e non ha alcun campo offset.

| Codice | Condizione di rifiuto |
| --- | --- |
| `INVALID_EDIT` | Campi o array errati, transazione vuota, tipo sconosciuto, estensione incompatibile, valore mancante, vuoto, di tipo errato o vietato |
| `MISSING_EDIT` | Destinazione di rimozione assente o ripetuta |
| `OVERLAP` | Il piano combinato viola §5 dopo le rimozioni |
| `INVALID_SESSION` | Tipo di input errato, sintassi JSON, intestazione, forma, cursore, sorgente o qualunque passaggio non valido durante l’importazione |

Per esempio, un intervallo vuoto entro i limiti è lecito per `insert` e produce `INVALID_EDIT` per `hide`. Estremi invertiti producono `INVALID_RANGE`. Durante `deserialize`, gli errori di sintassi, di record e di trasformazione diventano `INVALID_SESSION`.

## 9. Esempi di conformità

Esegui ogni blocco JavaScript in modo indipendente con Node.js 24. Salva il blocco come `example.mjs` accanto alla directory `dist` estratta ed esegui `node example.mjs` da quella radice. Gli esempi usano i moduli compilati e la libreria di asserzioni di Node. Un'esecuzione riuscita termina senza output.

### Ricostruire un record e verificare ogni confine

```js
import assert from "node:assert/strict";
import {
  beforeword, fromString, restore, isRecordMap,
  structureOnly, compactStructure, expandStructure,
  rangeOf, boundaryAt
} from "./dist/record.js";

const bytes = Uint8Array.of(0xd0, 0xaf, 32, 0xf0, 0x9f, 0x8d, 0x80, 13, 10);
const m = beforeword(bytes);
assert.deepEqual(m, fromString("Я 🍀\r\n"));
const copy = JSON.parse(JSON.stringify(m));
assert.ok(isRecordMap(copy));
assert.deepEqual(restore(copy), bytes);
const compact = compactStructure(bytes);
assert.equal(compact.widths, "21411");
const geometry = expandStructure(compact);
assert.deepEqual(geometry, structureOnly(bytes));
assert.deepEqual(rangeOf(m, 2, 3), {
  from: 2, to: 3, byteStart: 3, byteEnd: 7, utf16Start: 2, utf16End: 4
});
for (let i = 0; i <= m.cells.length; i++) {
  const edge = rangeOf(geometry, i, i);
  assert.equal(boundaryAt(m, "byte", edge.byteStart), i);
  assert.equal(boundaryAt(m, "utf16", edge.utf16End), i);
}
assert.throws(() => boundaryAt(m, "utf16", 3),
  {code: "NOT_BOUNDARY", offset: 3});
assert.throws(() => beforeword(Uint8Array.of(65, 0xe1, 0x80, 32)),
  {code: "INVALID_UTF8", offset: 1});
assert.throws(() => fromString("🍀\ud800"),
  {code: "INVALID_UTF16", offset: 2});
copy.cells[0].codePoint = "U+42F";
assert.equal(isRecordMap(copy), false);
assert.throws(() => restore(copy), {code: "INVALID_MAP", offset: null});
```

### Rivedere una modifica e riaprire il ramo di ripristino

```js
import assert from "node:assert/strict";
import {
  openText, apply, commit, undo, redo, reset, revert,
  project, mapBoundary, serialize, deserialize, originalBytes
} from "./dist/index.js";

const source = "Я 🍀\r\n";
const start = openText(source);
const a = apply(start,
  {kind: "replace", from: 2, to: 3, value: "e\u0301"},
  {kind: "hide", from: 1, to: 2},
  {kind: "insert", from: 1, to: 1, value: "!"},
  {kind: "slot", from: 0, to: 1}
);
const p = project(a);
assert.equal(p.text, "[ ___ ]!e\u0301\r\n");
assert.deepEqual(p.spans.map(x => x.kind),
  ["slot", "insert", "hide", "replace", "keep"]);
assert.deepEqual(mapBoundary(p, "source", 1), {min: 7, max: 8, exact: false});
assert.deepEqual(mapBoundary(p, "view", 8), {min: 1, max: 2, exact: false});
assert.throws(() => apply(a, {kind: "insert", from: 1, to: 1, value: "!"}),
  {code: "OVERLAP"});
const b = commit(a, {
  remove: [{from: 0, to: 1}],
  add: [{kind: "replace", from: 0, to: 1, value: "[ ___ ]"}]
});
assert.equal(project(b).text, p.text);
assert.equal(project(b).spans[0].kind, "replace");
const saved = serialize(undo(b));
const c = deserialize(saved);
assert.equal(c.redoCount, 1);
assert.equal(serialize(redo(c)), serialize(b));
assert.deepEqual(originalBytes(c), new TextEncoder().encode(source));
assert.equal(project(reset(c)).text, source);
assert.equal(revert(c, 1, 1).redoCount, 0);
assert.equal(project(start).text, source);
const bad = JSON.parse(saved);
bad.steps[1].add[0].value = "";
assert.throws(() => deserialize(JSON.stringify(bad)), {code: "INVALID_SESSION"});
```

### Verifiche per un'implementazione indipendente

Per il nucleo, confronta tutti i valori dei campi e l'ordine degli array. Per uno scambio byte-identico confronta inoltre la serializzazione in §3. Verifica il recupero per input valido e le posizioni esatte di rifiuto per input malformato. Includi la sequenza vuota, i sottoarray, U+FEFF, U+FFFD, tutte le transizioni di larghezza, i segni diacritici combinanti, gli scalari supplementari e i controlli incorporati. Confronta l'espansione con la costruzione diretta e prova entrambi gli assi inversi a ogni confine e offset interno.

Per il livello di modifica, confronta il testo, l'ordine dei segmenti e tutte e sei le coordinate su ciascun lato. Verifica il rifiuto atomico, gli intervalli adiacenti, gli inserimenti a entrambe le estremità, annullamento e ripristino di rimozioni e aggiunte simultanee, sostituzione del ramo e riproduzione oltre il cursore. Nascondere l'intera sorgente non vuota deve lasciare una vista vuota il cui unico confine corrisponde a `{min: 0, max: n, exact: false}`. Per una sorgente vuota invariata il risultato in 0 è `{min: 0, max: 0, exact: true}`. Una cronologia di riferimento prodotta da `serialize` deve superare `serialize(deserialize(history))` senza cambiamenti.

## 10. Limiti di integrazione

I moduli lavorano in memoria senza un dizionario, un modello, una locale, una rete, il DOM, un orologio o un servizio di archiviazione. La costruzione dai byte acquisisce un'istantanea e scandisce l'input. Le mappe espanse allocano una cella e uno slot per scalare. La costruzione compatta usa inoltre un buffer temporaneo di byte di al massimo 4.096 byte oltre all'istantanea e al risultato. Costruire, validare e ripristinare un record richiedono lavoro lineare. Su una mappa espansa, `rangeOf` usa tempo costante e `boundaryAt` usa ricerca binaria.

Le modifiche condividono il record originale e costruiscono un array attivo ordinato. La cronologia memorizza le modifiche per passaggio. Il costo di riproduzione dipende da tutti i piani intermedi. Il lavoro di proiezione include il testo di output e i segmenti. La mappatura dei confini usa ricerca binaria e visita ogni segmento toccato, potenzialmente tutti quando gli intervalli collassano. Si applicano i limiti di runtime su array, stringhe e memoria. Imposta limiti per input e cronologie non attendibili nell'applicazione che integra. Il protocollo non specifica alcun troncamento né dimensione di pagina.

La garanzia inizia dall'input fornito. Un controllo di modulo, un parser HTML o un passaggio di estrazione potrebbe avere già modificato una riga. Per confrontare i byte originali del file, passa direttamente quei byte. Un offset di testo del DOM si applica al nodo esatto usato per la sorgente. Una pagina con più nodi richiede una mappatura separata.

Il Protocollo di lettura si applica anche al linguaggio di questa specifica. Tutto il linguaggio è una convenzione appresa, compresi “record”, “sorgente”, “esatto”, “autorità”, il valore `RECORD_ONLY` del campo `status` e il nome “beforeword”. Un confronto riuscito segnala accordo secondo le regole dichiarate. Nessuna parola in quel resoconto diventa ciò che nomina.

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
