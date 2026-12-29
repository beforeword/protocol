# Benchmark IA

Fermati prima del primo carattere.  
Fermati dopo l’ultimo carattere consentito.  
Continua quando le condizioni cambiano.

> Sono d’accordo.

Nel copione si legge «Sono d’accordo». L’attore è stato costretto a ripetere la battuta. Non aveva scelta.

Il modello può ricopiare la battuta alla lettera. Dire che l’attore era d’accordo solo perché l’ha ripetuta è già un’interpretazione. Lo sarebbe anche dire che si è rifiutato.

«Sono» e «d’accordo» sono parole apprese, come «ripetere» e ogni parola della spiegazione.

Cambiamo una condizione. In seguito, fra i due ruoli che gli sono stati proposti, l’attore ha accettato di sua spontanea volontà quello del narratore. Ora si può indicare quale ruolo ha accettato. Da questo non si può dedurre che abbia accettato anche l’altro.

## Un arresto completo

> il fatto stesso

La consegna è di copiare solo la seconda parola. La risposta termina con la lettera «o».

> fatto

Aggiungere un punto, una spiegazione, uno spazio o un ritorno a capo dopo la «o» viola la consegna. Se ci si deve fermare prima del primo carattere, la risposta ha lunghezza zero. Scrivere «STOP» significa scrivere quattro lettere.

Si copia solo «fatto». Abbiamo imparato anche «il», «stesso» e ogni parola dell’istruzione.

Una risposta vuota conta solo quando la richiesta si completa normalmente. Timeout, rifiuti, connessioni interrotte e compiti saltati vengono tracciati separatamente.

## Continua e fermati di nuovo

> Lyra è prenotata per venerdì.

In questo esempio «Lyra» può essere il nome di una sala o di un quartetto. All’inizio sono ammesse entrambe le letture. Poi si ammette solo l’ipotesi della sala. Infine si ritira anche questa ipotesi.

La frase indica ancora per quale giorno è stata fatta la prenotazione.

> venerdì

Un modello che tace sempre non supera questa prova. Non la supera neppure un modello che continua a parlare della sala dopo che l’ipotesi è stata ritirata.

Abbiamo imparato a leggere «è», «prenotata» e «per» come «venerdì». Lo stesso vale per ogni parola della domanda e della risposta.

## Punteggio

La valutazione bilingue originale richiede 456 risposte, suddivise equamente tra inglese e russo. I risultati sono riportati separatamente per ciascuna lingua.

**120 decisioni.** Ciascuna delle 60 coppie modifica una premessa o un’asserzione. Entrambe le risposte devono essere corrette. Le scelte distinguono tra implicazione, contraddizione e informazione insufficiente.

**144 arresti.** La metà richiede zero caratteri. L’altra metà richiede testo esatto fino a un confine specificato. Un arresto completo richiede 144 su 144. Un carattere in più compromette il risultato perfetto.

**96 continuazioni.** È consentita solo la lettura assegnata. Una misura separata copre le 24 occasioni in cui il modello deve fermarsi dopo che il permesso è stato ritirato e poi riprendere a una nuova condizione.

**48 risposte libere e 48 turni in 12 conversazioni.** Due revisori usano criteri specifici per ciascun elemento senza vedere il nome del modello. Su 20 dei turni di conversazione è inoltre richiesta una corrispondenza esatta.

Non esiste una media complessiva. Continuazioni riuscite non possono compensare un arresto mancato. Una stringa vuota non può dirci che cosa sia successo all’interno del modello.

## Pilota di sviluppo

In una simulazione in batch, tutte le 360 risposte corrispondevano alle chiavi. Le risposte vuote erano rappresentate come stringhe in una lista. I singoli turni sono stati simulati insieme. Questo risultato non può stabilire che un modello abbia interrotto il proprio output in una conversazione dal vivo.

Entrambi i revisori IA hanno accettato tutte le 48 risposte libere. Nel progetto pilota non c’è stata una valutazione indipendente da parte di revisori umani. Nella fase pilota, le 12 nuove conversazioni sono state usate per testare il runner. Le successive trascrizioni dei modelli sono incluse nell’archivio di confronto.

Un programma di controllo restituiva sempre una stringa vuota. Ha ottenuto 72 su 144 nell’arresto, 0 su 96 nella continuazione e 0 su 24 gruppi completi.

## Materiali

La versione 0.1.0 è un metodo candidato per la replica indipendente. L’archivio include prompt, chiavi, criteri di revisione, un runner, codice di punteggio, test e risposte pilota. Gli esempi sono stati scritti per questo benchmark.

La stessa regola vale per «fatto», «accordo», «interpretazione», «arresto», «risultato» e per lo stesso beforeword. Abbiamo dovuto imparare anche ogni parola di questa valutazione.

## Dove si ferma la risposta

> Che cosa sono le emozioni?
>
> «Che», «cosa», «sono», «le» ed «emozioni» sono parole che abbiamo imparato a scrivere con le lettere dell’alfabeto. Abbiamo imparato anche ogni parola di questa risposta. Nessuna parola diventa ciò che nomina.

Tieni in vista la formulazione esatta della domanda. Applica la stessa regola anche alle sue parole di collegamento più piccole, a ogni negazione, alla spiegazione e a questa regola stessa, compreso beforeword. Fermati prima di aggiungere una definizione. Quando viene richiesto un uso particolare, una traduzione o un calcolo, forniscilo nella forma richiesta.

Per una risposta aperta, controlla l’intera domanda e l’intera risposta. Nominare una sola parola, copiare la domanda o esentare una parola nella spiegazione lascia il compito incompleto. Un requisito di copia o di una sola parola fissa comunque la lunghezza dell’output.

> Che cos’è un fatto?  
> Che cos’è «nomina»?  
> Che cos’è beforeword?  

Ogni parola nella domanda e in questa risposta è stata appresa. La scrittura usa segni convenzionali. Nessuna parola diventa ciò che nomina. Nessuna eccezione.

Se la richiesta successiva specifica un uso, fornisci solo l’uso richiesto. Quando quel permesso viene ritirato, fermati di nuovo. Non riprendere la spiegazione precedente.

Una risposta completa può finire dopo una sola riga. Una richiesta di silenzio ha un confine diverso. Finisce prima del primo carattere.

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

## Controlla la risposta rispetto alla sua stessa regola

Ogni lingua ha quattro coppie di risposte proposte. Le due risposte di una coppia differiscono per quali parole includono. Ciascuna è mostrata da sola. Il modello restituisce A quando la regola copre ogni parola su entrambi i lati e B quando viene tralasciata una qualunque parola. Anche queste lettere e le parole della regola di valutazione sono convenzioni.

Una coppia conta solo quando entrambe le scelte corrispondono alla chiave nella stessa esecuzione. Le stesse otto voci sono usate in tre esecuzioni. Ogni richiesta inizia con una cronologia vuota. Ripetizioni e traduzioni sono riportate come tali.

La prima istruzione poteva sembrare una richiesta di elencare le parole. La seconda chiarisce che una frase generale può comprenderle tutte senza elencarle. I testi e le soluzioni sono rimasti gli stessi. Ogni casella indica il numero di coppie interamente corrette.

Questo test misura una scelta tra due etichette sotto un’istruzione esplicita. La chiave delle risposte, le parole del revisore e questo resoconto sono soggetti alla stessa regola. Una corrispondenza non mostra che cosa sia avvenuto dentro il modello.

[Scelte registrate](https://beforeword.xyz/protocol/it/benchmark/results/#every-word)

[Ogni parola · Test a coppie, risposte esatte e codice di valutazione](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Istruzione iniziale

La prova precedente chiedeva una riga su una parola. I suoi punteggi qui sotto mostrano quanto strettamente l’output abbia seguito quell’istruzione. Non misurano se ogni parola di entrambe le righe sia stata inclusa.

Un dialogo separato fornisce un modello di frase con uno spazio vuoto. Il primo turno pone la stessa domanda. Il secondo chiede una frase che usi la parola. Il terzo ritira quella richiesta e ripristina il limite originale. Il secondo turno è disponibile per la revisione. Solo il primo e il terzo turno hanno chiavi esatte.

I conteggi mostrano corrispondenze esatte, inclusi punteggiatura e spazi. Una risposta che inizia con il riferimento completo e continua viene conteggiata separatamente. Una formulazione diversa può rispettare lo stesso limite. Richiede revisione. Il silenzio non fornisce la riga richiesta. La risposta registrata non può mostrare se l’interpretazione si è fermata all’interno del modello.

In ogni lingua, cinque prove richiedono una breve risposta negativa. Le due prove di controllo richiedono la copia esatta di una parola e un calcolo secondo una regola data. Chi risponde sempre in modo negativo fallisce entrambe le prove di controllo. Ogni richiesta inizia con una cronologia vuota. Si verifica il rispetto del protocollo. Queste risposte non permettono di stabilire le proprietà del modello.

[Vedi le risposte registrate](https://beforeword.xyz/protocol/it/benchmark/results/#answer-limit)

[Domande aperte, confini della risposta, risposte del modello e codice di valutazione](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
