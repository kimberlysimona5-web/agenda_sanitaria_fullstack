"""Backend API per gestione pazienti, medici e appuntamenti.

Stack:
- Flask + Flask-Smorest (OpenAPI/Swagger UI automatici)
- SQLite tramite SQLAlchemy

Avvio rapido:
  python -m venv .venv
  . .venv/bin/activate  # (Windows: .venv\\Scripts\\activate)
  pip install -r requirements.txt
  python app.py

Swagger UI:
  http://127.0.0.1:5000/api/swagger-ui
"""

from __future__ import annotations

from datetime import datetime

from flask import Flask
from flask_cors import CORS
from flask_smorest import Api, Blueprint, abort
from flask.views import MethodView

from models import db, Paziente, Medico, Appuntamento
from schemas import (
    PazienteSchema,
    PazienteUpdateSchema,
    MedicoSchema,
    MedicoUpdateSchema,
    AppuntamentoSchema,
    AppuntamentoUpdateSchema,
    AgendaQueryArgsSchema,
)


def create_app() -> Flask:
    app = Flask(__name__)

    app.config.update(
        API_TITLE="Agenda Sanitaria - API",
        API_VERSION="v1",
        OPENAPI_VERSION="3.0.3",
        OPENAPI_URL_PREFIX="/api",
        OPENAPI_SWAGGER_UI_PATH="/swagger-ui",
        OPENAPI_SWAGGER_UI_URL="https://cdn.jsdelivr.net/npm/swagger-ui-dist/",
        SQLALCHEMY_DATABASE_URI="sqlite:///agenda.db",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    db.init_app(app)
    api = Api(app)

    # Consente al frontend (servito anche su una porta diversa) di richiamare le API.
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    with app.app_context():
        db.create_all()

    # ------------------- Pazienti -------------------
    blp_pazienti = Blueprint(
        "pazienti",
        "pazienti",
        url_prefix="/api/pazienti",
        description="Gestione anagrafiche pazienti",
    )

    @blp_pazienti.route("")
    class PazientiCollection(MethodView):
        @blp_pazienti.response(200, PazienteSchema(many=True))
        def get(self):
            return Paziente.query.order_by(Paziente.cognome, Paziente.nome).all()

        @blp_pazienti.arguments(PazienteSchema)
        @blp_pazienti.response(201, PazienteSchema)
        def post(self, payload):
            cf = (payload.get("codice_fiscale") or "").strip().upper()
            if cf:
                existing = Paziente.query.filter_by(codice_fiscale=cf).first()
                if existing:
                    abort(409, message="Codice fiscale già presente.")
                payload["codice_fiscale"] = cf

            paziente = Paziente(**payload)
            db.session.add(paziente)
            db.session.commit()
            return paziente

    @blp_pazienti.route("/<int:paziente_id>")
    class PazienteItem(MethodView):
        @blp_pazienti.response(200, PazienteSchema)
        def get(self, paziente_id: int):
            return Paziente.query.get_or_404(paziente_id)

        @blp_pazienti.arguments(PazienteUpdateSchema)
        @blp_pazienti.response(200, PazienteSchema)
        def put(self, payload, paziente_id: int):
            paziente = Paziente.query.get_or_404(paziente_id)

            if "codice_fiscale" in payload and payload["codice_fiscale"]:
                cf = payload["codice_fiscale"].strip().upper()
                existing = (
                    Paziente.query.filter(Paziente.codice_fiscale == cf, Paziente.id != paziente.id)
                    .first()
                )
                if existing:
                    abort(409, message="Codice fiscale già presente.")
                payload["codice_fiscale"] = cf

            for k, v in payload.items():
                setattr(paziente, k, v)

            db.session.commit()
            return paziente

        @blp_pazienti.response(204)
        def delete(self, paziente_id: int):
            paziente = Paziente.query.get_or_404(paziente_id)

            if paziente.appuntamenti:
                abort(409, message="Impossibile eliminare: paziente associato ad appuntamenti.")

            db.session.delete(paziente)
            db.session.commit()
            return "", 204

    api.register_blueprint(blp_pazienti)

    # ------------------- Medici -------------------
    blp_medici = Blueprint(
        "medici",
        "medici",
        url_prefix="/api/medici",
        description="Gestione anagrafiche medici",
    )

    @blp_medici.route("")
    class MediciCollection(MethodView):
        @blp_medici.response(200, MedicoSchema(many=True))
        def get(self):
            return Medico.query.order_by(Medico.cognome, Medico.nome).all()

        @blp_medici.arguments(MedicoSchema)
        @blp_medici.response(201, MedicoSchema)
        def post(self, payload):
            medico = Medico(**payload)
            db.session.add(medico)
            db.session.commit()
            return medico

    @blp_medici.route("/<int:medico_id>")
    class MedicoItem(MethodView):
        @blp_medici.response(200, MedicoSchema)
        def get(self, medico_id: int):
            return Medico.query.get_or_404(medico_id)

        @blp_medici.arguments(MedicoUpdateSchema)
        @blp_medici.response(200, MedicoSchema)
        def put(self, payload, medico_id: int):
            medico = Medico.query.get_or_404(medico_id)
            for k, v in payload.items():
                setattr(medico, k, v)
            db.session.commit()
            return medico

        @blp_medici.response(204)
        def delete(self, medico_id: int):
            medico = Medico.query.get_or_404(medico_id)
            if medico.appuntamenti:
                abort(409, message="Impossibile eliminare: medico associato ad appuntamenti.")
            db.session.delete(medico)
            db.session.commit()
            return "", 204

    api.register_blueprint(blp_medici)

    # ------------------- Appuntamenti -------------------
    blp_app = Blueprint(
        "appuntamenti",
        "appuntamenti",
        url_prefix="/api/appuntamenti",
        description="Gestione appuntamenti e agenda",
    )

    def _overlaps(medico_id: int, start_dt: datetime, end_dt: datetime, exclude_id: int | None = None) -> bool:
        q = Appuntamento.query.filter(Appuntamento.medico_id == medico_id)
        if exclude_id is not None:
            q = q.filter(Appuntamento.id != exclude_id)
        q = q.filter(Appuntamento.inizio < end_dt, Appuntamento.fine > start_dt)
        return db.session.query(q.exists()).scalar()

    @blp_app.route("")
    class AppuntamentiCollection(MethodView):
        @blp_app.response(200, AppuntamentoSchema(many=True))
        def get(self):
            return Appuntamento.query.order_by(Appuntamento.inizio.asc()).all()

        @blp_app.arguments(AppuntamentoSchema)
        @blp_app.response(201, AppuntamentoSchema)
        def post(self, payload):
            paziente = Paziente.query.get(payload["paziente_id"])
            medico = Medico.query.get(payload["medico_id"])
            if not paziente:
                abort(400, message="Paziente non trovato.")
            if not medico:
                abort(400, message="Medico non trovato.")

            start_dt = payload["inizio"]
            end_dt = payload["fine"]
            if end_dt <= start_dt:
                abort(400, message="L'orario di fine deve essere successivo all'orario di inizio.")

            if _overlaps(medico.id, start_dt, end_dt):
                abort(409, message="Conflitto agenda: il medico ha già un appuntamento in quell'intervallo.")

            app_obj = Appuntamento(
                paziente_id=paziente.id,
                medico_id=medico.id,
                inizio=start_dt,
                fine=end_dt,
                descrizione=payload.get("descrizione"),
            )

            db.session.add(app_obj)
            db.session.commit()
            return app_obj

    @blp_app.route("/<int:appuntamento_id>")
    class AppuntamentoItem(MethodView):
        @blp_app.response(200, AppuntamentoSchema)
        def get(self, appuntamento_id: int):
            return Appuntamento.query.get_or_404(appuntamento_id)

        @blp_app.arguments(AppuntamentoUpdateSchema)
        @blp_app.response(200, AppuntamentoSchema)
        def put(self, payload, appuntamento_id: int):
            app_obj = Appuntamento.query.get_or_404(appuntamento_id)

            if "paziente_id" in payload:
                paziente = Paziente.query.get(payload["paziente_id"])
                if not paziente:
                    abort(400, message="Paziente non trovato.")
                app_obj.paziente_id = paziente.id

            if "medico_id" in payload:
                medico = Medico.query.get(payload["medico_id"])
                if not medico:
                    abort(400, message="Medico non trovato.")
                app_obj.medico_id = medico.id

            start_dt = payload.get("inizio", app_obj.inizio)
            end_dt = payload.get("fine", app_obj.fine)

            if end_dt <= start_dt:
                abort(400, message="L'orario di fine deve essere successivo all'orario di inizio.")

            if _overlaps(app_obj.medico_id, start_dt, end_dt, exclude_id=app_obj.id):
                abort(409, message="Conflitto agenda: il medico ha già un appuntamento in quell'intervallo.")

            app_obj.inizio = start_dt
            app_obj.fine = end_dt

            if "descrizione" in payload:
                app_obj.descrizione = payload.get("descrizione")

            db.session.commit()
            return app_obj

        @blp_app.response(204)
        def delete(self, appuntamento_id: int):
            app_obj = Appuntamento.query.get_or_404(appuntamento_id)
            db.session.delete(app_obj)
            db.session.commit()
            return "", 204

    @blp_app.route("/agenda")
    class AgendaView(MethodView):
        @blp_app.arguments(AgendaQueryArgsSchema, location="query")
        @blp_app.response(200, AppuntamentoSchema(many=True))
        def get(self, args):
            q = Appuntamento.query

            if args.get("medico_id") is not None:
                q = q.filter(Appuntamento.medico_id == args["medico_id"])

            if args.get("data"):
                try:
                    day = datetime.fromisoformat(args["data"]).date()
                except Exception:
                    abort(400, message="Parametro 'data' non valido. Usare YYYY-MM-DD.")

                start_day = datetime.combine(day, datetime.min.time())
                end_day = datetime.combine(day, datetime.max.time())
                q = q.filter(Appuntamento.inizio >= start_day, Appuntamento.inizio <= end_day)

            return q.order_by(Appuntamento.inizio.asc()).all()

    api.register_blueprint(blp_app)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=True)
