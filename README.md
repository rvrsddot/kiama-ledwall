# KIAMA Immobiliare · slideshow per ledwall

Mostra a rotazione gli immobili in vendita di [kiamaimmobiliare.com](https://www.kiamaimmobiliare.com/immobili-in-vendita/),
con foto, prezzo, dati principali e QR code che apre la scheda sul sito.

## Sul ledwall
Aprire il link di GitHub Pages in Chrome e fare doppio clic per lo schermo intero.

| Opzione | Effetto |
|---|---|
| `?secondi=20` | ogni immobile resta 20 secondi (predefinito 18: sei foto da 3 secondi) |

A ogni giro l'ordine degli annunci e delle foto cambia. Finito il giro di tutti gli annunci compare il logo per 2 secondi.

## Aggiornamento
`aggiorna.py` legge il sito e riscrive `data/immobili.json`. GitHub lo esegue da solo quattro volte al giorno
(scheda **Actions** → *Aggiorna immobili* → *Run workflow* per forzarlo). La pagina rilegge i dati a ogni giro completo.

Se il sito cambia struttura il lettore si ferma senza cancellare i dati precedenti.
