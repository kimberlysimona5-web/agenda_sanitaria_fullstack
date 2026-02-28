from __future__ import annotations

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class Paziente(db.Model):
    __tablename__ = "pazienti"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False)
    cognome = db.Column(db.String(80), nullable=False)
    data_nascita = db.Column(db.String(10), nullable=True)  # YYYY-MM-DD (semplice, per demo)
    codice_fiscale = db.Column(db.String(16), unique=True, nullable=True)
    telefono = db.Column(db.String(30), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    indirizzo = db.Column(db.String(200), nullable=True)

    appuntamenti = db.relationship(
        "Appuntamento",
        back_populates="paziente",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class Medico(db.Model):
    __tablename__ = "medici"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), nullable=False)
    cognome = db.Column(db.String(80), nullable=False)
    specializzazione = db.Column(db.String(120), nullable=True)
    telefono = db.Column(db.String(30), nullable=True)
    email = db.Column(db.String(120), nullable=True)

    appuntamenti = db.relationship(
        "Appuntamento",
        back_populates="medico",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class Appuntamento(db.Model):
    __tablename__ = "appuntamenti"

    id = db.Column(db.Integer, primary_key=True)

    paziente_id = db.Column(db.Integer, db.ForeignKey("pazienti.id", ondelete="RESTRICT"), nullable=False)
    medico_id = db.Column(db.Integer, db.ForeignKey("medici.id", ondelete="RESTRICT"), nullable=False)

    inizio = db.Column(db.DateTime, nullable=False)
    fine = db.Column(db.DateTime, nullable=False)

    descrizione = db.Column(db.String(300), nullable=True)

    paziente = db.relationship("Paziente", back_populates="appuntamenti")
    medico = db.relationship("Medico", back_populates="appuntamenti")
