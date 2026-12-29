# Parlamento, prova automatica
Sito di prova con i dati del Parlamento italiano. Si aggiorna da solo due volte al giorno. Non è un sito ufficiale e non ha legami con Camera e Senato.

- `scripts/voti_e_leggi.py`: voti, leggi, eletti e scadenze dei decreti, dalla raccolta aperta [Bussola Parlamentare](https://github.com/riccardolucifora07-web/bussola-parlamentare)
- `scripts/interrogazioni.py`: interrogazioni e altri atti, dal file ufficiale di [dati.camera.it](https://dati.camera.it/)
- `scripts/notte.py`: lancia tutto, controlla i dati e scrive `salute.json`
- `site/`: la pagina. I dati stanno nel ramo `dati`

Se una fonte non risponde restano i dati di prima, con la loro data. Se serve un intervento il giro diventa rosso e GitHub manda una mail.

Dati: Camera dei deputati, CC BY-SA 4.0. Senato della Repubblica, CC BY 3.0. Elaborazioni: CC BY-SA 4.0. Argomenti: EuroVoc, © Unione europea.
