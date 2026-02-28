# Agenda Sanitaria — applicazione full‑stack dimostrativa

Repository di esempio per un project work sulla digitalizzazione in ambito sanitario.

## Struttura

- `backend/` — servizio applicativo con API REST, database SQLite e documentazione Swagger UI
- `frontend/` — interfaccia web (HTML, CSS, JavaScript) che richiama le API
- `docs/` — modelli (ER e UML), sequenze, note e checklist per i test

## Avvio del backend (API)

1) Aprire un terminale nella cartella `backend/`

2) Creare ambiente e installare dipendenze:

```bash
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

3) Avviare il servizio:

```bash
python app.py
```

4) (Opzionale) Popolare il database con dati di esempio:

```bash
python seed.py
```

### Documentazione API

- Swagger UI: `http://127.0.0.1:5000/api/swagger-ui`
- Specifica OpenAPI (JSON): `http://127.0.0.1:5000/api/openapi.json`

> Nota: è abilitato CORS sulle rotte `/api/*`, così la parte web può comunicare con il backend anche se servita su una porta diversa.

## Avvio del frontend (interfaccia web)

1) Aprire un secondo terminale nella cartella `frontend/`

2) Avviare un server statico (esempio con Python):

```bash
python -m http.server 8000
```

3) Aprire nel browser:

- `http://127.0.0.1:8000/index.html`

## Modelli e documentazione

- ER: `docs/er.md` (diagramma in Mermaid)
- UML classi: `docs/uml_classi.puml`
- UML sequenze: `docs/uml_sequenza_creazione_appuntamento.puml`, `docs/uml_sequenza_cancellazione_appuntamento.puml`
- Endpoint riepilogati: `docs/api.md`
