from flask import Flask
from flask_cors import CORS
from config import Config
from database.db import db
from sqlalchemy import text
from models.user import User
from models.document import Document
from models.medication import Medication
from models.scanned_medicine import ScannedMedicine
from models.document_medicine import DocumentMedicine
from routes.auth import auth_bp
from flask_jwt_extended import JWTManager
from routes.document import document_bp
from routes.medicine import medicine_bp
from models.reminder import MedicineReminder
from models.adherence import AdherenceLog
from models.caregiver import Caregiver
from routes.features import features_bp

app = Flask(__name__)

CORS(app)

app.config.from_object(Config)

db.init_app(app)

jwt = JWTManager(app)

with app.app_context():
    db.create_all()

    try:
        db.session.execute(
            text(
                "ALTER TABLE documents "
                "ADD COLUMN patient_name VARCHAR(255) NULL"
            )
        )
        db.session.commit()

    except Exception:
        db.session.rollback()

    try:
        db.session.execute(
            text(
                "ALTER TABLE documents "
                "ADD COLUMN patient_id VARCHAR(100) NULL"
            )
        )
        db.session.commit()

    except Exception:
        db.session.rollback()

    try:
        db.session.execute(
            text(
                "ALTER TABLE documents "
                "ADD COLUMN prescription_date VARCHAR(100) NULL"
            )
        )
        db.session.commit()

    except Exception:
        db.session.rollback()

app.register_blueprint(auth_bp)
app.register_blueprint(document_bp)
app.register_blueprint(medicine_bp)
app.register_blueprint(features_bp)

@app.route("/")
def home():
    return {
        "message": "Welcome to MediScan AI Backend"
    }


@app.route("/test-db")
def test_db():
    try:
        db.session.execute(text("SELECT 1"))

        return {
            "status": "success",
            "message": "MySQL Database Connected Successfully"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500


if __name__ == "__main__":
    print(app.url_map)

    app.run(debug=True)