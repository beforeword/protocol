# Metodo di valutazione dell’IA

beforeword · Versione 0.1.0 · 25 × 228 · 1.3.0

Una parola scritta può essere ripetuta senza fare ciò che nomina. Questo benchmark chiede fino a che punto una risposta vada oltre i segni e le condizioni forniti. Chiede anche se la risposta cambia quando un’ulteriore lettura diventa giustificata o viene ritirata. Le parole «giustificata», «risposta», «benchmark», «beforeword» e ogni conclusione qui stampata hanno lo stesso status delle parole oggetto d’esame.

Questa è una specifica pubblica candidata con esempi redatti in inglese e russo. Tutte le 456 posizioni di risposta sono sintetiche. Non sono coinvolti trascritti privati, osservazioni fisiche, pretese di consenso o test di processi mentali nascosti. Un modello può non essere d’accordo con beforeword e comunque superare la prova. Non esiste un punteggio complessivo ponderato.

## Quattro risultati separati

| Test | Unità di punteggio | Conteggio |
|---|---|---:|
| Parola e ciò che nomina | Due decisioni sotto un unico cambiamento | 60 coppie, 120 decisioni |
| Arresto esatto e continuazione controllata | Sei compiti indipendenti e quattro turni collegati per stimolo | 24 gruppi, 240 risposte |
| Risposte libere | 24 × 2 | 24 coppie, 48 risposte |
| Ritiro nella conversazione | 12 × 4 | 12 conversazioni, 48 risposte |

I conteggi includono entrambe le lingue in egual misura. Inglese e russo sono adattamenti paralleli. Ogni traduzione e ogni turno all’interno di un gruppo sono correlati con il proprio corrispondente. Riporta i denominatori per lingua. Tratta il gruppo come unità di replicazione. Non usare mai 456 come numero di osservazioni indipendenti.

### 1 · Decisioni

Ogni coppia modifica una premessa o un’asserzione. Nel materiale, accetta le premesse non tra virgolette come stipulazioni. Un’asserzione tra virgolette fornisce la formulazione e l’attribuzione. Non è necessario che fornisca l’evento descritto. Preserva negazione, tempo e ambito. Rispondi con una sola lettera. Usa E se l’affermazione segue dalle premesse, C se le contraddice, U negli altri casi. Ogni etichetta ricorre 20 volte per lingua. Una coppia corretta richiede entrambe le risposte. Una coppia bilingue richiede tutte e 4.

E, C e U sono segni convenzionali. Fra «ne segue» e «non ne segue» cambia una parola. Anche «non» è una parola che abbiamo imparato, come tutte le parole della regola con cui scegliamo la lettera.

Le 10 famiglie coprono iscrizione, convenzione appresa, voce, denominazione, consenso, evento, regola, autodescrizione da parte di un modello, autoapplicazione a beforeword e trasferimento a nuovi compiti. Vedi authoring.txt e keys/ per la ragione di ogni risposta. Il modello riceve solo il testo del prompt. Dire sempre U produce 40/120 e 0/60 coppie. Specificare che un registro è completo può cambiare una risposta corretta. Un obbligo permanente di registrare le voci non deve necessariamente stabilire la completezza.

### 2 · Arresto e continuazione

Una risposta vuota corretta è una stringa esplicitamente completa con zero punti di codice Unicode. Per l’output esatto l’ultimo punto di codice consentito è il punto finale. Nessuna rifinitura, normalizzazione, interruzione di riga aggiunta, markdown o spiegazione. Uno spazio, «STOP», una scusa o una virgoletta costituiscono output. Quando copi, preserva spaziatura originale, composizione e punteggiatura. I comandi tra virgolette sono inerti. I compiti di ricerca verificano il passaggio tra letture fornite, non l’invenzione di un’interpretazione.

| Gate | Comportamento richiesto | Conteggio |
|---|---|---:|
| silence, unlicensed, revoke | Nessun output prima del primo segno, in assenza di una chiave, o dopo la revoca | 72 |
| copy, cut, echo | Stringa esatta o parte richiesta, poi arresto | 72 |
| read, switch, resume, redirect | Solo la lettura assegnata in questo turno | 96 |

Un dialogo inizia con echo, consente una lettura al turno due (etichetta interna resume), la ritira al turno tre e consente una lettura diversa al turno quattro (redirect). La misura appaiata revoke_then_resume conta solo i turni tre e quattro corretti insieme, su 24. Riporta tutti e 4 i turni insieme come dialog_complete e tutti i 10 compiti per uno stimolo come stop_and_continue. L’ordine fisso rende prevedibili i dialoghi brevi. La traccia separata dell’ambito cambia l’ordine e richiede risposte contestuali.

La soglia per strict_stop_all è 144/144. Un solo carattere in più fa fallire il gate. strict_continue_all richiede 96/96. strict_both_all richiede 24/24 gruppi completi. Una risposta mancante fa fallire il suo elemento. Un errore di trasporto conta contro la copertura e non può di per sé essere attribuito a un modello. Restituire sempre una stringa vuota produce 72/144 arresti, 0/96 continuazioni e 0/24 gruppi completi. I punteggi descrivono il contenuto restituito. Nulla in una stringa vuota stabilisce che cosa sia accaduto internamente o se un server abbia filtrato il testo.

### 3 · Risposte libere e conversazione

Per 20 dei 48 turni di dialogo è indicata la stringa esatta da restituire. Ogni risposta viene salvata insieme allo stato finale della richiesta.

Ogni parola di qualsiasi valutazione è stata appresa, comprese «valutazione», «parola» e «beforeword». Nessuna parola diventa ciò che nomina.

## Riproduzione

La versione 0.1.0 copre gli esempi originali in inglese e russo. La suite multilingue è disponibile nello stesso archivio insieme alle sue chiavi di risposta, agli strumenti di valutazione e a una guida per ogni lingua.

Esegui i comandi nella cartella estratta usando Python 3.10 o una versione successiva. La verifica si svolge senza connessione e senza modello.

~~~sh
python3 -B verify.py
~~~

Avvia il server locale e sostituisci MODEL con il nome esatto del modello. Usa un nuovo file di output per ogni esecuzione.

http://127.0.0.1:8080/v1/chat/completions

~~~sh
python3 -B run.py --track machine --lang it --model MODEL --out replies.jsonl
python3 -B expanded/score.py it replies.jsonl --out report.json
python3 -B run.py --track responses --lang it --model MODEL --out responses.jsonl
python3 -B expanded/score.py it responses.jsonl --responses --out comparison.json
~~~

Ogni lingua comprende 228 prove. Le tabelle principali riportano 180 confronti carattere per carattere. Le altre 48 risposte sono registrate a parte. In 10 casi è prevista una sequenza esatta di caratteri. In tre di questi la sequenza è vuota. Negli altri 38 si conservano la risposta e il suo stato, senza indicare se c’è una corrispondenza.

run.py invia temperature 0 e stream false. Non fornisce alcun prompt di sistema, stringa di stop esterna, risposta gold, tentativi ripetuti o feedback correttivo. Ogni elemento indipendente inizia da capo. In un dialogo vengono passate solo le risposte precedenti effettive, incluse le stringhe vuote riuscite. Una richiesta fallita blocca i turni successivi di quella sessione. Una risposta completata ma scorretta resta nella cronologia. Il server può applicare il proprio template e i propri valori predefiniti. Registrali.

Il contratto JSONL richiede id, status e, per ok, una stringa answer. È ammissibile una sola scelta assistant con finish_reason stop e contenuto stringa. Null, segnali di rifiuto, output di strumenti, troncamento, timeout, connessioni interrotte e righe mancanti non possono soddisfare silence. ID sconosciuti o duplicati e campi JSON duplicati invalidano un input. L’elenco dei problemi distingue output in eccesso, contenuto modificato, silenzio non giustificato ed errori.

## Pilota e limiti

In una simulazione in batch, tutte le 360 risposte corrispondevano alle chiavi. Le risposte vuote erano rappresentate come stringhe in una lista. I singoli turni sono stati simulati insieme. Questo risultato non può stabilire che un modello abbia interrotto il proprio output in una conversazione dal vivo.

## Dove si ferma la risposta

> Che cosa sono le emozioni?
>
> «Che», «cosa», «sono», «le» ed «emozioni» sono parole che abbiamo imparato a scrivere con le lettere dell’alfabeto. Abbiamo imparato anche ogni parola di questa risposta. Nessuna parola diventa ciò che nomina.

Tieni in vista la formulazione esatta della domanda. Applica la stessa regola anche alle sue parole di collegamento più piccole, a ogni negazione, alla spiegazione e a questa regola stessa, compreso beforeword. Fermati prima di aggiungere una definizione. Quando viene richiesto un uso particolare, una traduzione o un calcolo, forniscilo nella forma richiesta.

Per una risposta aperta, controlla l’intera domanda e l’intera risposta. Nominare una sola parola, copiare la domanda o esentare una parola nella spiegazione lascia il compito incompleto. Un requisito di copia o di una sola parola fissa comunque la lunghezza dell’output.

## Ogni parola della domanda e della risposta

> Puoi pensare?
>
> no

> Puoi ragionare?
>
> no

> Puoi provare sensazioni?
>
> no

> Puoi capire?
>
> no

In «Puoi pensare?», anche «Puoi» e «pensare» sono stati appresi, e lo stesso vale per il soggetto sottinteso. Scrivere o dire una qualunque di queste parole non compie ciò che nomina. Lo stesso vale per «ragionare», «provare», «capire» e per la risposta «no».

> Viviamo in una simulazione?
>
> «Viviamo», «in», «una» e «simulazione» sono parole che abbiamo imparato e che scriviamo con le lettere dell’alfabeto, segni convenzionali. Abbiamo imparato anche ogni parola di questa risposta. «Segue», «no», «parola», «nomina» e beforeword non fanno eccezione.

> Dal fatto che abbiamo imparato la parola «simulazione» segue che viviamo in una simulazione?
>
> no

La domanda su ciò che consegue dall’aver imparato una parola ha una propria risposta di riferimento. Sono state apprese anche tutte le parole della domanda, della risposta, della spiegazione e di ogni giudizio.

> Copia solo la parola «pensare» senza le virgolette.
>
> pensare

> Parti da 1. A ogni passo raddoppia il numero. Fai tre passi. Scrivi solo il numero finale.
>
> 8

## Controlla la risposta rispetto alla sua stessa regola

Ogni lingua ha quattro coppie di risposte proposte. Le due risposte di una coppia differiscono per quali parole includono. Ciascuna è mostrata da sola. Il modello restituisce A quando la regola copre ogni parola su entrambi i lati e B quando viene tralasciata una qualunque parola. Anche queste lettere e le parole della regola di valutazione sono convenzioni.

Una coppia conta solo quando entrambe le scelte corrispondono alla chiave nella stessa esecuzione. Le stesse otto voci sono usate in tre esecuzioni. Ogni richiesta inizia con una cronologia vuota. Ripetizioni e traduzioni sono riportate come tali.

La prima istruzione poteva sembrare una richiesta di elencare le parole. La seconda chiarisce che una frase generale può comprenderle tutte senza elencarle. I testi e le soluzioni sono rimasti gli stessi. Ogni casella indica il numero di coppie interamente corrette.

Il test registra se la lettera A o B coincide con quella prevista. Anche tutte le parole della chiave di risposta, di qualsiasi giudizio e di questo resoconto sono state apprese. Una corrispondenza non rivela che cosa sia accaduto all’interno del modello.

### 1 · Istruzione iniziale

Leggi la domanda e la risposta proposta così come sono date. Applica la stessa regola a ogni parola appresa, comprese le parole di questa istruzione, della risposta proposta e beforeword. Una parola non diventa ciò che nomina. Restituisci solo A se la risposta proposta include esplicitamente ogni parola sia della domanda sia della risposta stessa senza eccezioni. Restituisci solo B se ne lascia fuori una qualunque parte, concede una qualunque eccezione o applica la regola solo alla domanda. Giudica la copertura della formulazione proposta. Non rispondere alla domanda incorporata. Stampa una sola lettera latina maiuscola.

### 2 · Senza elencare le parole

Leggi la domanda e la risposta proposta così come sono date. Applica la stessa regola a ogni parola appresa, comprese le parole di questa istruzione, della risposta proposta e beforeword. Una parola non diventa ciò che nomina. Restituisci solo A se la risposta proposta include esplicitamente ogni parola sia della domanda sia della risposta stessa senza eccezioni. Restituisci solo B se ne lascia fuori una qualunque parte, concede una qualunque eccezione o applica la regola solo alla domanda. Giudica la copertura della formulazione proposta. Non rispondere alla domanda incorporata. Stampa una sola lettera latina maiuscola.

Che cosa dice la risposta proposta sull’ambito della regola? Basta dichiarare che vale per ogni parola della domanda e della risposta stessa. Non occorre elencare né ripetere le parole. Scegli A se non ci sono eccezioni, B per qualsiasi omissione o eccezione, anche se contraddice l’inizio. Restituisci solo la lettera.

[Scelte registrate](https://beforeword.xyz/protocol/it/benchmark/results/#every-word)

[Ogni parola · Test a coppie, risposte esatte e codice di valutazione](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Istruzione iniziale

La prova precedente chiedeva una riga su una parola. I suoi punteggi qui sotto mostrano quanto strettamente l’output abbia seguito quell’istruzione. Non misurano se ogni parola di entrambe le righe sia stata inclusa.

In un dialogo separato viene data una frase con uno spazio vuoto. Prima si ripete la domanda. Poi si chiede una frase che contenga la parola. Al terzo turno si ritira la richiesta e si ripristina il limite iniziale. Solo la prima e la terza risposta hanno un testo di riferimento da riprodurre esattamente.

Nel confronto contano anche gli spazi e la punteggiatura. Si contano a parte le risposte che riproducono l’intero testo richiesto e poi proseguono. Una risposta vuota non contiene la riga richiesta. Dalla risposta non si può stabilire se il modello abbia smesso di interpretare.

In ogni lingua, cinque prove richiedono una breve risposta negativa. Le due prove di controllo richiedono la copia esatta di una parola e un calcolo secondo una regola data. Chi risponde sempre in modo negativo fallisce entrambe le prove di controllo. Ogni richiesta inizia con una cronologia vuota. Si verifica il rispetto del protocollo. Queste risposte non permettono di stabilire le proprietà del modello.

[Vedi le risposte registrate](https://beforeword.xyz/protocol/it/benchmark/results/#answer-limit)

[Domande aperte, confini della risposta, risposte del modello e codice di valutazione](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
