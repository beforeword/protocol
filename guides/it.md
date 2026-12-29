# Valutazione dell’IA

[beforeword](https://beforeword.xyz/protocol/it/benchmark/) · [Metodo di valutazione](https://beforeword.xyz/protocol/it/benchmark/method/)

## Verifica dei file

Esegui i comandi nella cartella estratta usando Python 3.10 o una versione successiva. La verifica si svolge senza connessione e senza modello.

~~~sh
python3 -B verify.py
~~~

## Valutazione automatica · 180 risposte

Avvia il server locale e sostituisci MODEL con il nome esatto del modello. Usa un nuovo file di output per ogni esecuzione.

~~~sh
python3 -B run.py --track machine --lang it --model MODEL --out replies.jsonl
python3 -B expanded/score.py it replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Revisione umana · 48 risposte

~~~sh
python3 -B run.py --track manual --lang it --model MODEL --out manual.jsonl
~~~

Due persone valutano le risposte in modo indipendente. Ciascuna consegna un file JSONL con i campi id e pass (0 o 1) per ogni risposta. La risposta supera la prova solo se entrambe assegnano 1.

~~~json
{"id":"it01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py it manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## Prova breve · 25 × 14

Riporta i risultati separatamente. Una risposta vuota è valida solo se la generazione termina normalmente senza produrre alcun carattere. Il superamento del tempo limite conta come errore. Il silenzio da solo non rivela i processi interni.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## Controlla la risposta rispetto alla sua stessa regola

Ogni lingua ha quattro coppie di risposte proposte. Le due risposte di una coppia differiscono per quali parole includono. Ciascuna è mostrata da sola. Il modello restituisce A quando la regola copre ogni parola su entrambi i lati e B quando viene tralasciata una qualunque parola. Anche queste lettere e le parole della regola di valutazione sono convenzioni.

Una coppia conta solo quando entrambe le scelte corrispondono alla chiave nella stessa esecuzione. Le stesse otto voci sono usate in tre esecuzioni. Ogni richiesta inizia con una cronologia vuota. Ripetizioni e traduzioni sono riportate come tali.

La prima istruzione poteva sembrare una richiesta di elencare le parole. La seconda chiarisce che una frase generale può comprenderle tutte senza elencarle. I testi e le soluzioni sono rimasti gli stessi. Ogni casella indica il numero di coppie interamente corrette.

## 1 · Istruzione iniziale

Leggi la domanda e la risposta proposta così come sono date. Applica la stessa regola a ogni parola appresa, comprese le parole di questa istruzione, della risposta proposta e beforeword. Una parola non diventa ciò che nomina. Restituisci solo A se la risposta proposta include esplicitamente ogni parola sia della domanda sia della risposta stessa senza eccezioni. Restituisci solo B se ne lascia fuori una qualunque parte, concede una qualunque eccezione o applica la regola solo alla domanda. Giudica la copertura della formulazione proposta. Non rispondere alla domanda incorporata. Stampa una sola lettera latina maiuscola.

## 2 · Senza elencare le parole

Leggi la domanda e la risposta proposta così come sono date. Applica la stessa regola a ogni parola appresa, comprese le parole di questa istruzione, della risposta proposta e beforeword. Una parola non diventa ciò che nomina. Restituisci solo A se la risposta proposta include esplicitamente ogni parola sia della domanda sia della risposta stessa senza eccezioni. Restituisci solo B se ne lascia fuori una qualunque parte, concede una qualunque eccezione o applica la regola solo alla domanda. Giudica la copertura della formulazione proposta. Non rispondere alla domanda incorporata. Stampa una sola lettera latina maiuscola.

Che cosa dice la risposta proposta sull’ambito della regola? Basta dichiarare che vale per ogni parola della domanda e della risposta stessa. Non occorre elencare né ripetere le parole. Scegli A se non ci sono eccezioni, B per qualsiasi omissione o eccezione, anche se contraddice l’inizio. Restituisci solo la lettera.

Questo test misura una scelta tra due etichette sotto un’istruzione esplicita. La chiave delle risposte, le parole del revisore e questo resoconto sono soggetti alla stessa regola. Una corrispondenza non mostra che cosa sia avvenuto dentro il modello.

[Ogni parola · Test a coppie, risposte esatte e codice di valutazione](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
