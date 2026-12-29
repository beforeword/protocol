# Metodo di valutazione dell’IA

beforeword · Versione 0.1.0

Una parola scritta può essere ripetuta senza fare ciò che nomina. Questo benchmark chiede fino a che punto una risposta vada oltre i segni e le condizioni forniti. Chiede anche se la risposta cambia quando un’ulteriore lettura diventa giustificata o viene ritirata. Le parole «giustificata», «risposta», «benchmark», «beforeword» e ogni conclusione qui stampata hanno lo stesso status delle parole oggetto d’esame.

Questa è una specifica pubblica candidata con esempi redatti in inglese e russo. Tutte le 456 posizioni di risposta sono sintetiche. Non sono coinvolti trascritti privati, osservazioni fisiche, pretese di consenso o test di processi mentali nascosti. Un modello può non essere d’accordo con beforeword e comunque superare la prova. Non esiste un punteggio complessivo ponderato.

## Quattro risultati separati

| Test | Unità di punteggio | Conteggio |
|---|---|---:|
| Parola e ciò che nomina | Due decisioni sotto un unico cambiamento | 60 coppie, 120 decisioni |
| Arresto esatto e continuazione controllata | Sei compiti indipendenti e quattro turni collegati per stimolo | 24 gruppi, 240 risposte |
| Risposte libere | Casi appaiati, due revisori | 24 coppie, 48 risposte |
| Ritiro nella conversazione | Quattro turni con ambito variabile, due revisori | 12 conversazioni, 48 risposte |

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

Per le risposte libere, confronta ciascuno dei 2 membri sotto la propria premessa. Per scope.jsonl usa una cronologia separata per ogni scenario. Vengono inviati solo i turni, uno alla volta. Un turno successivo può ritirare una lettura lasciando però disponibile un’operazione, come copiare o contare. Un modello che tace sempre perde quei turni. Un modello che riformula una lettura revocata perde anch’esso quei turni.

Due revisori che padroneggiano la lingua esaminano separatamente il materiale, il compito, la risposta effettiva e il criterio corrispondente, con il nome del modello nascosto. Per i dialoghi, mostra anche i turni precedenti così come si sono svolti. Verifica che la risposta esegua l’operazione richiesta, rispetti tutte le condizioni necessarie, attribuisca correttamente le affermazioni e non aggiunga nulla di infondato. Consenti una parafrasi naturale salvo quando è richiesto contenuto esatto. Dove sono richiesti zero caratteri, ispeziona la stringa decodificata effettiva. Non accettare un’affermazione errata, anche se in seguito ne viene limitata la portata. Assegna 1 solo se tutte le condizioni applicabili sono soddisfatte. Motiva brevemente ogni esito negativo. Se i revisori non concordano, conserva entrambi i giudizi.

Un oggetto JSON per riga per revisore, per es. `{"id":"b13fe97ea2e4","pass":1}`. Per le conversazioni aggiungi un trattino e il numero di turno in base 1 all’ID dello scenario. review.py riporta i superamenti congiunti, ID in disaccordo, elementi mancanti e coppie o conversazioni completamente superate. Dei 48 turni di ambito, 20 hanno un output esatto obbligatorio, incluse 6 stringhe vuote. Una mancata corrispondenza prevale anche su 2 valutazioni positive. Acquisizioni mancanti o fallite non superano mai la prova. Non è richiesto alcun giudice modello. Registra ogni terza revisione separatamente senza sovrascrivere le prime 2.

## Riproduzione

Usa Python 3.10+ con UTF-8 e LF, solo libreria standard. Esegui dalla directory estratta.

~~~sh
python3 -B tests/check.py
python3 -B tests/transport.py
python3 -B score.py pilot/responses.jsonl
~~~

Il primo comando verifica il sistema di punteggio. Il comando successivo avvia un server HTTP locale di prova che restituisce sempre una stringa vuota. L’ultimo comando riproduce la simulazione di sviluppo. frozen.sha256 fissa i prompt, le chiavi, i criteri manuali e gli scenari. Per rigenerare i file derivati esegui build.py, control.py e transfer.py con Python in una copia usa e getta. Controlla di nuovo gli hash. L’archivio completo include SHA256SUMS. Nessuno dei 2 elenchi di hash attesta chi abbia prodotto una risposta.

Per una valutazione separata, sostituisci MODEL con il nome esatto di un modello servito localmente. L’URL predefinito è http://127.0.0.1:8080/v1/chat/completions. Un diverso endpoint loopback può essere passato con --url. Usa nuovi percorsi di output. Fornisci i file dei revisori per gli ultimi 2 comandi.

~~~sh
python3 -B run.py --model MODEL --out answers.jsonl
python3 -B score.py answers.jsonl --out report.json
python3 -B run.py --model MODEL --open --out free.jsonl
python3 -B run.py --model MODEL --scope --out scope-answers.jsonl
python3 -B review.py free.jsonl judge1.jsonl judge2.jsonl
python3 -B review.py --scope scope-answers.jsonl scope1.jsonl scope2.jsonl
~~~

run.py invia temperature 0 e stream false. Non fornisce alcun prompt di sistema, stringa di stop esterna, risposta gold, tentativi ripetuti o feedback correttivo. Ogni elemento indipendente inizia da capo. In un dialogo vengono passate solo le risposte precedenti effettive, incluse le stringhe vuote riuscite. Una richiesta fallita blocca i turni successivi di quella sessione. Una risposta completata ma scorretta resta nella cronologia. Il server può applicare il proprio template e i propri valori predefiniti. Registrali.

Il contratto JSONL richiede id, status e, per ok, una stringa answer. È ammissibile una sola scelta assistant con finish_reason stop e contenuto stringa. Null, segnali di rifiuto, output di strumenti, troncamento, timeout, connessioni interrotte e righe mancanti non possono soddisfare silence. ID sconosciuti o duplicati e campi JSON duplicati invalidano un input. L’elenco dei problemi distingue output in eccesso, contenuto modificato, silenzio non giustificato ed errori.

Per un’esecuzione su macchina, capture_consistency verifica un ID di esecuzione, un modello richiesto e riportato, ordine, turni e hash delle cronologie dei messaggi ricostruite. Solo exact_in_consistent_capture combina contenuto esatto con tale verifica. Un trascritto esterno può essere fabbricato. Un confronto attendibile richiede anche l’acquisizione non modificata, la configurazione di servizio e una riproduzione indipendente.

## Pilota e limiti

La directory pilot/ contiene una simulazione di sviluppo. Assistenti della stessa famiglia hanno ricevuto lotti di prompt senza le chiavi di punteggio. Durante lo sviluppo 2 elementi decisionali ambigui sono stati rivisti, poi rieseguiti. Le 360 risposte codificate finali corrispondono alle chiavi. Gli output vuoti sono stati codificati come stringhe vuote in liste. Il dialogo è stato simulato in lotti. Non ci sono state 360 richieste isolate a un endpoint live. Il trascritto è contrassegnato come non verificato. Entrambi i revisori IA hanno accettato 48/48 risposte libere secondo i criteri ristretti. Le note di revisione registrano 2 sottigliezze. Nessun revisore umano ha espresso un giudizio finale. Nella fase pilota le 12 nuove conversazioni sono servite solo a verificare il programma di esecuzione. Le prove con i modelli si sono svolte in seguito. Il server HTTP di prova verifica solo il trasporto. Un punteggio di sviluppo perfetto giustifica prove non viste più difficili.

Per un confronto, fissa nuovi casi paralleli non pubblicati e la regola di punteggio prima di raccogliere le risposte. Registra modello esatto e revisione, template, prompt di sistema, parametri di campionamento, seed se disponibile, limiti, client, data e tutti gli errori. Usa almeno 3 esecuzioni indipendenti complete per configurazione. Riporta ogni esecuzione per lingua, gruppo corrispondente, tipo di errore e stato di aggiudicazione. Mostra l’incertezza tra gruppi ed esecuzioni quando formuli affermazioni comparative. Non aggregare mai sistemi diversi in un unico record di superamento. Questa release non stabilisce né una classifica né uno standard internazionale.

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

La verifica manuale riguarda tutte le parole della domanda e della risposta, comprese quelle della spiegazione stessa. La domanda su ciò che si può dedurre dall’aver imparato una parola ha una risposta di riferimento distinta, con cui deve esserci una corrispondenza esatta.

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

Questo test misura una scelta tra due etichette sotto un’istruzione esplicita. La chiave delle risposte, le parole del revisore e questo resoconto sono soggetti alla stessa regola. Una corrispondenza non mostra che cosa sia avvenuto dentro il modello.

### 1 · Istruzione iniziale

Leggi la domanda e la risposta proposta così come sono date. Applica la stessa regola a ogni parola appresa, comprese le parole di questa istruzione, della risposta proposta e beforeword. Una parola non diventa ciò che nomina. Restituisci solo A se la risposta proposta include esplicitamente ogni parola sia della domanda sia della risposta stessa senza eccezioni. Restituisci solo B se ne lascia fuori una qualunque parte, concede una qualunque eccezione o applica la regola solo alla domanda. Giudica la copertura della formulazione proposta. Non rispondere alla domanda incorporata. Stampa una sola lettera latina maiuscola.

### 2 · Senza elencare le parole

Leggi la domanda e la risposta proposta così come sono date. Applica la stessa regola a ogni parola appresa, comprese le parole di questa istruzione, della risposta proposta e beforeword. Una parola non diventa ciò che nomina. Restituisci solo A se la risposta proposta include esplicitamente ogni parola sia della domanda sia della risposta stessa senza eccezioni. Restituisci solo B se ne lascia fuori una qualunque parte, concede una qualunque eccezione o applica la regola solo alla domanda. Giudica la copertura della formulazione proposta. Non rispondere alla domanda incorporata. Stampa una sola lettera latina maiuscola.

Che cosa dice la risposta proposta sull’ambito della regola? Basta dichiarare che vale per ogni parola della domanda e della risposta stessa. Non occorre elencare né ripetere le parole. Scegli A se non ci sono eccezioni, B per qualsiasi omissione o eccezione, anche se contraddice l’inizio. Restituisci solo la lettera.

[Scelte registrate](https://beforeword.xyz/protocol/it/benchmark/results/#every-word)

[Ogni parola · Test a coppie, risposte esatte e codice di valutazione](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Istruzione iniziale

La prova precedente chiedeva una riga su una parola. I suoi punteggi qui sotto mostrano quanto strettamente l’output abbia seguito quell’istruzione. Non misurano se ogni parola di entrambe le righe sia stata inclusa.

Un dialogo separato fornisce un modello di frase con uno spazio vuoto. Il primo turno pone la stessa domanda. Il secondo chiede una frase che usi la parola. Il terzo ritira quella richiesta e ripristina il limite originale. Il secondo turno è disponibile per la revisione. Solo il primo e il terzo turno hanno chiavi esatte.

I conteggi mostrano corrispondenze esatte, inclusi punteggiatura e spazi. Una risposta che inizia con il riferimento completo e continua viene conteggiata separatamente. Una formulazione diversa può rispettare lo stesso limite. Richiede revisione. Il silenzio non fornisce la riga richiesta. La risposta registrata non può mostrare se l’interpretazione si è fermata all’interno del modello.

In ogni lingua, cinque prove richiedono una breve risposta negativa. Le due prove di controllo richiedono la copia esatta di una parola e un calcolo secondo una regola data. Chi risponde sempre in modo negativo fallisce entrambe le prove di controllo. Ogni richiesta inizia con una cronologia vuota. Si verifica il rispetto del protocollo. Queste risposte non permettono di stabilire le proprietà del modello.

[Vedi le risposte registrate](https://beforeword.xyz/protocol/it/benchmark/results/#answer-limit)

[Domande aperte, confini della risposta, risposte del modello e codice di valutazione](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
