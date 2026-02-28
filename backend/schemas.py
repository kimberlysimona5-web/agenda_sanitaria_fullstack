from __future__ import annotations

from marshmallow import Schema, fields, validate


class PazienteSchema(Schema):
    id = fields.Int(dump_only=True)
    nome = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    cognome = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    data_nascita = fields.Str(required=False, allow_none=True, validate=validate.Length(max=10))
    codice_fiscale = fields.Str(required=False, allow_none=True, validate=validate.Length(max=16))
    telefono = fields.Str(required=False, allow_none=True, validate=validate.Length(max=30))
    email = fields.Email(required=False, allow_none=True)
    indirizzo = fields.Str(required=False, allow_none=True, validate=validate.Length(max=200))


class PazienteUpdateSchema(Schema):
    nome = fields.Str(required=False, validate=validate.Length(min=1, max=80))
    cognome = fields.Str(required=False, validate=validate.Length(min=1, max=80))
    data_nascita = fields.Str(required=False, allow_none=True, validate=validate.Length(max=10))
    codice_fiscale = fields.Str(required=False, allow_none=True, validate=validate.Length(max=16))
    telefono = fields.Str(required=False, allow_none=True, validate=validate.Length(max=30))
    email = fields.Email(required=False, allow_none=True)
    indirizzo = fields.Str(required=False, allow_none=True, validate=validate.Length(max=200))


class MedicoSchema(Schema):
    id = fields.Int(dump_only=True)
    nome = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    cognome = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    specializzazione = fields.Str(required=False, allow_none=True, validate=validate.Length(max=120))
    telefono = fields.Str(required=False, allow_none=True, validate=validate.Length(max=30))
    email = fields.Email(required=False, allow_none=True)


class MedicoUpdateSchema(Schema):
    nome = fields.Str(required=False, validate=validate.Length(min=1, max=80))
    cognome = fields.Str(required=False, validate=validate.Length(min=1, max=80))
    specializzazione = fields.Str(required=False, allow_none=True, validate=validate.Length(max=120))
    telefono = fields.Str(required=False, allow_none=True, validate=validate.Length(max=30))
    email = fields.Email(required=False, allow_none=True)


class AppuntamentoSchema(Schema):
    id = fields.Int(dump_only=True)
    paziente_id = fields.Int(required=True)
    medico_id = fields.Int(required=True)

    # ISO 8601
    inizio = fields.DateTime(required=True, format="iso")
    fine = fields.DateTime(required=True, format="iso")

    descrizione = fields.Str(required=False, allow_none=True, validate=validate.Length(max=300))


class AppuntamentoUpdateSchema(Schema):
    paziente_id = fields.Int(required=False)
    medico_id = fields.Int(required=False)
    inizio = fields.DateTime(required=False, format="iso")
    fine = fields.DateTime(required=False, format="iso")
    descrizione = fields.Str(required=False, allow_none=True, validate=validate.Length(max=300))


class AgendaQueryArgsSchema(Schema):
    medico_id = fields.Int(required=False)
    data = fields.Str(required=False)  # YYYY-MM-DD
