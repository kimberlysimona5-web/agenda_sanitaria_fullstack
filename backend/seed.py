"""Inserisce dati di esempio nel database locale (agenda.db).

Uso:
  python seed.py

Nota: eseguire dopo l'installazione dipendenze.
"""

from datetime import datetime, timedelta

from app import create_app
from models import db, Paziente, Medico, Appuntamento


def main() -> None:
    app = create_app()
    with app.app_context():
        if Paziente.query.first() or Medico.query.first():
            print("Database già popolato. Nessuna modifica.")
            return

        pazienti = [
            Paziente(nome="Giulia", cognome="Rossi", data_nascita="1990-05-12", codice_fiscale="RSSGLI90E52H501X", telefono="3331112222", email="giulia.rossi@example.com", indirizzo="Via Roma 10"),
            Paziente(nome="Marco", cognome="Bianchi", data_nascita="1984-09-01", codice_fiscale="BNCMRC84P01H501Z", telefono="3333334444", email="marco.bianchi@example.com", indirizzo="Viale Europa 22"),
        ]

        medici = [
            Medico(nome="Elena", cognome="Verdi", specializzazione="Medicina generale", telefono="021234567", email="e.verdi@centroaurora.it"),
            Medico(nome="Paolo", cognome="Neri", specializzazione="Cardiologia", telefono="021112223", email="p.neri@centroaurora.it"),
        ]

        db.session.add_all(pazienti + medici)
        db.session.commit()

        now = datetime.now().replace(minute=0, second=0, microsecond=0)
        a1 = Appuntamento(
            paziente_id=pazienti[0].id,
            medico_id=medici[0].id,
            inizio=now + timedelta(days=1, hours=9),
            fine=now + timedelta(days=1, hours=10),
            descrizione="Visita di controllo",
        )
        a2 = Appuntamento(
            paziente_id=pazienti[1].id,
            medico_id=medici[1].id,
            inizio=now + timedelta(days=1, hours=11),
            fine=now + timedelta(days=1, hours=12),
            descrizione="Consulenza specialistica",
        )

        db.session.add_all([a1, a2])
        db.session.commit()

        print("Dati di esempio inseriti correttamente.")


if __name__ == "__main__":
    main()
