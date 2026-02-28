# Test funzionali e screenshot (checklist)

Obiettivo: dimostrare l’uso reale dell’applicazione e l’integrazione tra interfaccia web e API.

## Preparazione
- Avviare backend: `python app.py`
- (Opzionale) Inserire dati di esempio: `python seed.py`
- Avviare frontend: `python -m http.server 8000` nella cartella `frontend/`

## Screenshot consigliati

1) **Gestione pazienti** (`pazienti.html`)
- elenco pazienti
- inserimento di un nuovo paziente (messaggio di esito)
- tentativo di inserimento con codice fiscale duplicato (messaggio di errore)

2) **Gestione medici** (`medici.html`)
- elenco medici
- inserimento o modifica di un medico

3) **Creazione appuntamento** (`appuntamenti.html`)
- form compilato e conferma creazione
- elenco appuntamenti aggiornato

4) **Controllo conflitto agenda** (`appuntamenti.html`)
- tentativo di inserire un appuntamento nello stesso intervallo temporale per lo stesso medico
- messaggio di errore (conflitto)

5) **Agenda** (`agenda.html`)
- vista agenda filtrata per medico e data

6) **Swagger UI**
- schermata Swagger UI con elenco endpoint
- esecuzione interattiva di una chiamata (es. GET /pazienti)

## Test di stress (scalabilità)

Esempio (dopo aver avviato il backend):

```bash
python stress_test.py --url http://127.0.0.1:5000/api/pazienti --requests 200 --workers 20
```

Screenshot da includere nel rapporto:
- output del terminale con tempi e richieste/secondo
