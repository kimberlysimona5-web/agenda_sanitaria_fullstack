# Modello dati (schema Entità-Relazione)

Il modello dati è centrato sulla relazione tra **paziente**, **medico** e **appuntamento**, dove l’appuntamento rappresenta l’evento che collega un paziente a un medico in un intervallo temporale.

```mermaid
erDiagram
    PAZIENTI ||--o{ APPUNTAMENTI : "ha"
    MEDICI   ||--o{ APPUNTAMENTI : "gestisce"

    PAZIENTI {
        int id PK
        string nome
        string cognome
        string data_nascita
        string codice_fiscale "unico"
        string telefono
        string email
        string indirizzo
    }

    MEDICI {
        int id PK
        string nome
        string cognome
        string specializzazione
        string telefono
        string email
    }

    APPUNTAMENTI {
        int id PK
        int paziente_id FK
        int medico_id FK
        datetime inizio
        datetime fine
        string descrizione
    }
```

Vincoli logici principali:
- un paziente può avere più appuntamenti nel tempo; ogni appuntamento è associato a un solo paziente;
- un medico può gestire più appuntamenti; ogni appuntamento è associato a un solo medico;
- per lo stesso medico non sono ammessi appuntamenti sovrapposti nel tempo.
