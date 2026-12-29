# 15.000 frammenti · Conteggi dei segni e ordine

> listen  
> silent

Ogni riga contiene una l, una i, una s, una t, una e e una n. Riordinando le lettere si ottiene una riga diversa. I soli conteggi non possono dirci quale lettera sia venuta per prima.

Possiamo contare le lettere. Anche «possiamo», «contare», «le» e «lettere» sono parole apprese, come ogni parola di questa spiegazione.

> `beforeword → drowerofeb → beforeword`

[Scarica l’indice, le mappe dei segni e i controlli offline](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Copertura

Ciascuna delle 15 ondate di sviluppo dalla 53 alla 67 ha usato 1.000 frammenti. Ogni ondata includeva 496 frammenti in inglese e 36 in ciascuna di altri 14 locali. Questo dà 7.440 frammenti in inglese e 540 per ciascun altro locale. Il portoghese e il cinese hanno ciascuno due etichette di locale.

| Misura | Conteggio |
| --- | ---: |
| URL sorgente distinte | 3.867 |
| Nomi host | 35 |
| Punti di codice Unicode | 2.900.890 |
| Byte UTF-8 | 3.723.451 |
| Unità di codice UTF-16 | 2.900.893 |
| Punti di codice per frammento | 20–919 |

Tutte le 15.000 stringhe originali avevano digest SHA-256 distinti. Più frammenti possono provenire dallo stesso documento. Digest diversi non stabiliscono osservazioni indipendenti.

## Due record per ciascun frammento

In entrambi i file, `wave` e `index` identificano la riga. L’indice va da 0 a 999 in ogni ondata.

**L’indice** in `fragments.jsonl` riporta il locale, l’URL, la sezione, le lunghezze e il digest della stringa UTF-8 esatta. Per le ondate 53–63, il testo e il locale di 11.000 input sono stati controllati rispetto a record archiviati. I localizzatori identificano i paragrafi e, dove disponibili, le frasi. Per le ondate 64–67, sono stati controllati i digest dei file di 1.067 istantanee complete e tutti i 4.000 intervalli di byte. La posizione iniziale è inclusiva e quella finale è esclusiva.

**Le mappe** in `signs.jsonl` forniscono l’ampiezza in byte in ogni posizione, la frequenza di ogni punto di codice e i digest delle sequenze in ordine diretto e inverso. Nella nuova esecuzione, invertire l’ordine dei punti di codice ha preservato i conteggi e ha cambiato il digest in tutti i 15.000 casi. Una seconda inversione ha ripristinato l’ordine originale. Invertire i punti di codice può spezzare un carattere visualizzato.

L’archivio omette i brani originali e le istantanee complete delle fonti. Le mappe rivelano conteggi e lunghezze. Questa rappresentazione non garantisce la riservatezza.

## Controlli offline

Dalla directory estratta, usa Python 3.10 o una versione successiva per controllare entrambi i file quanto a copertura, ordine, lunghezze e coerenza.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Per confrontare con gli input originali, usa una directory contenente `wave53.json` fino a `wave67.json`. Ogni file è un array di 1.000 oggetti con campi `locale` e `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

L’ultimo comando ricostruisce tutte e tre le forme di record, controlla confini, ripristino dei byte e permutazione, e scrive i risultati in `replay/`. Per controllare le istantanee complete delle fonti per le ondate 64–67, usa `python3 -B validate.py --sources DIR`.

[Core](https://beforeword.xyz/protocol/it/core/) · [Fonti](https://beforeword.xyz/protocol/it/sources/) · [Esempi di lettura](https://beforeword.xyz/protocol/it/examples/)
