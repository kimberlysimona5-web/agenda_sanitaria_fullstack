# Documentazione API (schema e uso)

Il backend espone un insieme di interfacce di programmazione delle applicazioni sotto il prefisso **/api**.
La documentazione interattiva è disponibile tramite **Swagger UI**.

- Swagger UI: `http://127.0.0.1:5000/api/swagger-ui`
- Specifica OpenAPI (JSON): `http://127.0.0.1:5000/api/openapi.json`

## Risorse principali

### Pazienti
- `GET /api/pazienti` — elenco pazienti
- `POST /api/pazienti` — inserimento paziente
- `GET /api/pazienti/{id}` — dettaglio paziente
- `PUT /api/pazienti/{id}` — modifica paziente
- `DELETE /api/pazienti/{id}` — eliminazione (bloccata se esistono appuntamenti associati)

### Medici
- `GET /api/medici` — elenco medici
- `POST /api/medici` — inserimento medico
- `GET /api/medici/{id}` — dettaglio medico
- `PUT /api/medici/{id}` — modifica medico
- `DELETE /api/medici/{id}` — eliminazione (bloccata se esistono appuntamenti associati)

### Appuntamenti e agenda
- `GET /api/appuntamenti` — elenco appuntamenti
- `POST /api/appuntamenti` — creazione appuntamento (con controllo di sovrapposizione per medico)
- `GET /api/appuntamenti/{id}` — dettaglio appuntamento
- `PUT /api/appuntamenti/{id}` — modifica appuntamento (con controllo di sovrapposizione)
- `DELETE /api/appuntamenti/{id}` — cancellazione appuntamento
- `GET /api/appuntamenti/agenda?medico_id=&data=` — filtro agenda per medico e/o data (YYYY-MM-DD)
