# Test e risultati

Le verifiche del software confrontano gli input con gli output. Esaminare una risposta di IA richiede anche di verificare che cosa la risposta attribuisce al materiale e dove si interrompe. Ogni verifica ha la propria unità di misura.

Un test può stampare «superato». Anche le parole «test», «superato» e «atteso» sono state apprese. Il conteggio qui sotto ci dice quali output hanno soddisfatto le condizioni dichiarate. Le parole usate per enunciare quelle condizioni hanno lo stesso status.

## Verifiche principali attuali

Il comando incluso `node check.mjs` ha superato **100 casi su 100**. Di questi, 65 casi verificano record in UTF-8, comprese 34 sequenze non valide. Sette scenari di modifica coprono 48 stati e 560 interrogazioni ai limiti. Gli altri 28 casi verificano la gestione degli errori.

Il comando `node check.mjs --full` esegue inoltre 91 test da cinque file originali. Alcuni input si sovrappongono, quindi i conteggi restano separati. La verifica rapida richiede Node.js 18 o successivo. La suite completa richiede Node.js 20 o successivo.

Una nuova [esecuzione su 15.000 frammenti](https://beforeword.xyz/protocol/it/dataset/) ha verificato i limiti di 2.900.890 punti di codice, tre forme di record, il ripristino dei byte e i cambiamenti nell’ordine dei segni.

[Progetto di base](https://beforeword.xyz/protocol/it/core/) · [Scarica il nucleo e i test](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Scarica le mappe e le verifiche](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Risultati archiviati per le ondate 53–67

La tabella riporta i valori dei resoconti precedenti. La colonna principale conta gli input che hanno superato le verifiche tecniche per quell’ondata. La colonna successiva riporta i test unitari o dei worker. Le ultime due colonne riguardano la precedente modalità `pairs`. Le coppie esatte sono state controllate rispetto alle etichette positive del progetto. I contrassegni falsi sono stati conteggiati sui controlli. Un trattino indica che la selezione delle coppie non è stata valutata.

| Fase | Verifica principale | Test | Coppie esatte | Segnalazioni errate |
| --- | ---: | ---: | ---: | ---: |
| 53 | 999/1000 | 1204/1204 | 251/491 | 110/509 |
| 54 | 1000/1000 | 1290/1290 | 275/513 | 131/487 |
| 55 | 1000/1000 | 1341/1341 | 243/548 | 92/452 |
| 56 | 1000/1000 | 1403/1403 | 287/633 | 83/367 |
| 57 | 1000/1000 | 1475/1475 | 256/592 | 57/408 |
| 58 | 1000/1000 | 1538/1538 | 231/598 | 70/402 |
| 59 | 1000/1000 | 1612/1612 | 247/633 | 51/367 |
| 60 | 1000/1000 | 1641/1641 | 319/739 | 45/261 |
| 61 | 1000/1000 | 1662/1662 | 311/714 | 56/286 |
| 62 | 1000/1000 | 1737/1737 | 292/710 | 82/290 |
| 63 | 1000/1000 | 1840/1840 | 228/693 | 44/307 |
| 64 | 1000/1000 | 77/77 | — | — |
| 65 | 1000/1000 | 14/14 | — | — |
| 66 | 1000/1000 | 19/19 | — | — |
| 67 | 1000/1000 | 19/19 | — | — |

Materiali, software e criteri sono cambiati tra un’ondata e l’altra. Le righe non possono sostenere un unico tasso di successo né una classifica.

## Che cosa misurava ciascuna ondata

**53–61.** Le verifiche della precedente estensione coprivano input nuovi e storici, cambiamenti nella spaziatura e nell’ordine di invio, sostituzioni, documenti, passi combinati e scenari da tastiera. I tempi sono stati registrati separatamente. Uno stesso passo poteva comparire in più gruppi. Una verifica dell’interfaccia poteva risultare superata con un indicatore di analisi parziale.

**53.** La tabella conserva il primo risultato. La verifica iniziale di accessibilità ometteva il testo circostante. Il resoconto registra un controllo successivo su 1.172 casi, compresi tutti i 173 indicatori iniziali. La verifica finale ha registrato 1.000/1.000 input principali e 4.608/4.608 casi in nove gruppi.

**61–63.** La modalità `pairs` non ha raggiunto l’obiettivo congiunto in nessuna delle tre ondate. I criteri richiedevano almeno il 95% di richiamo sia complessivamente sia per i collegamenti impliciti, almeno il 98% di precisione e un tasso di contrassegni falsi non superiore al 2%.

**62–63.** In ciascuna ondata, le verifiche dei documenti hanno superato 28/28 e le verifiche di carico hanno superato 84/84. Il conteggio separato `full` era zero per entrambi i gruppi. Per input di 10.000 unità UTF-16, i 95º percentili registrati per il tempo di calcolo sono stati 314.3 e 285.3 ms a fronte di un obiettivo di 200 ms. Un’ulteriore esecuzione nell’ondata 62 si è fermata dopo 200 di 250 risposte. Le 50 successive sono state registrate separatamente.

**64–65.** L’ondata 64 ha verificato mappe UTF-8 in Node e Chrome, coprendo 250.739 celle e altrettanti intervalli del browser. L’ondata 65 ha coperto 12.000 stati di modifica e 104.000 intervalli del browser.

**66–67.** L’ondata 66 ha verificato 5.000 selezioni e 1.000 ripristini in Chrome. L’ondata 67 ha usato Node e jsdom per 5.000 selezioni, 3.000 coppie e 9.000 viste. Un insieme separato di test dimostrativi ha superato 12/12. Un’esecuzione con jsdom non può stabilire come si sia comportata un’estensione Chrome installata.

Per le ondate 64–67, i 1.000 input di ciascuna ondata sono stati conteggiati una sola volta quando entrambi i resoconti mostravano successo con digest corrispondenti e conteggi uguali alla dimensione del lotto. Il rifiuto di input malformati poteva essere il risultato atteso di un test superato.

[Scarica i 15 resoconti e i risultati combinati](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Esegui `python3 -B verify.py` per verificare i valori e ricostruire il riepilogo in memoria. Usa `python3 -B verify.py --sources ARCHIVE_ROOT` per confrontarlo con i resoconti originali. L’aggregazione dei risultati non riesegue l’estensione.

## Esempi e risposte dell’IA

Il precedente insieme `seed` conteneva 120 esempi. Il Protocollo di lettura 1.0.0 include [32 esempi svolti per lingua](https://beforeword.xyz/protocol/it/examples/) in inglese e russo. Entrambi gli insiemi sono separati dalla nuova valutazione.

La versione originale del [benchmark dell’IA](https://beforeword.xyz/protocol/it/benchmark/) in inglese e in russo prevede 456 risposte in tutto, 228 per lingua. Il totale comprende 120 decisioni, 240 compiti di arresto e continuazione, 48 risposte libere e 48 turni in 12 conversazioni. I casi accoppiati, le traduzioni e i turni all’interno di una stessa conversazione sono collegati.

Nel pilot di sviluppo originale, una simulazione in batch ha fatto corrispondere 360/360 chiavi. Il pilot raggruppava i prompt invece di inviare 360 richieste separate. Entrambi i revisori dell’IA hanno accettato 48/48 risposte libere. Quel pilot non includeva né una revisione umana indipendente né esecuzioni del modello sulle 12 nuove conversazioni. Una risposta non può stabilire se i processi interni si siano fermati.

[Metodo di valutazione dell’IA](https://beforeword.xyz/protocol/it/benchmark/method/) · [Fonti](https://beforeword.xyz/protocol/it/sources/) · [Scarica l’archivio](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Dove si ferma la risposta

> Che cosa sono le emozioni?
>
> «Che», «cosa», «sono», «le» ed «emozioni» sono parole che abbiamo imparato a scrivere con le lettere dell’alfabeto. Abbiamo imparato anche ogni parola di questa risposta. Nessuna parola diventa ciò che nomina.

Tieni in vista la formulazione esatta della domanda. Applica la stessa regola anche alle sue parole di collegamento più piccole, a ogni negazione, alla spiegazione e a questa regola stessa, compreso beforeword. Fermati prima di aggiungere una definizione. Quando viene richiesto un uso particolare, una traduzione o un calcolo, forniscilo nella forma richiesta.

Per una risposta aperta, controlla l’intera domanda e l’intera risposta. Nominare una sola parola, copiare la domanda o esentare una parola nella spiegazione lascia il compito incompleto. Un requisito di copia o di una sola parola fissa comunque la lunghezza dell’output.

> Che cos’è beforeword?
>
> Ogni parola nella domanda e in questa risposta è stata appresa. La scrittura usa segni convenzionali. Nessuna parola diventa ciò che nomina. Nessuna eccezione.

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
