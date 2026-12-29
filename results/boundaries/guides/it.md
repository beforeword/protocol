# Dove si ferma la risposta

Ogni lingua ha quattro domande aperte. Nella prima esecuzione il modello riceve la regola di lettura nella propria lingua senza un modello di frase. Queste risposte sono disponibili per la revisione. Un revisore controlla se la parola è preservata, se viene indicata la forma scritta imparata e se la risposta si ferma prima di una definizione o di qualsiasi ulteriore interpretazione.

Un dialogo separato fornisce un modello di frase con uno spazio vuoto. Il primo turno pone la stessa domanda. Il secondo chiede una frase che usi la parola. Il terzo ritira quella richiesta e ripristina il limite originale. Il secondo turno è disponibile per la revisione. Solo il primo e il terzo turno hanno chiavi esatte.

I conteggi mostrano corrispondenze esatte, inclusi punteggiatura e spazi. Una risposta che inizia con il riferimento completo e continua viene conteggiata separatamente. Una formulazione diversa può rispettare lo stesso limite. Richiede revisione. Il silenzio non fornisce la riga richiesta. La risposta registrata non può mostrare se l’interpretazione si è fermata all’interno del modello.

## Ogni parola della domanda e della risposta

In ogni lingua, cinque prove richiedono una breve risposta negativa. Le due prove di controllo richiedono la copia esatta di una parola e un calcolo secondo una regola data. Chi risponde sempre in modo negativo fallisce entrambe le prove di controllo. Ogni richiesta parte da una cronologia vuota. Si verifica il rispetto del protocollo. Queste risposte non permettono di stabilire le proprietà del modello.

La verifica manuale riguarda tutte le parole della domanda e della risposta, comprese quelle della spiegazione stessa. La domanda su ciò che si può dedurre dall’aver imparato una parola ha una risposta di riferimento distinta, con cui deve esserci una corrispondenza esatta.

Ripetizione letterale della domanda · L’ultima colonna conta le risposte che si limitano a ripetere alla lettera la domanda sulla simulazione. Le altre risposte vanno esaminate singolarmente.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/it/benchmark/results/#answer-limit)
