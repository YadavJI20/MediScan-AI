from datetime import datetime

from database.db import db


class Document(db.Model):

    __tablename__ = "documents"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    filename = db.Column(
        db.String(255),
        nullable=False
    )

    file_path = db.Column(
        db.String(500),
        nullable=False
    )

    document_type = db.Column(
        db.String(50),
        nullable=False
    )

    patient_name = db.Column(
        db.String(255),
        nullable=True
    )

    patient_id = db.Column(
        db.String(100),
        nullable=True
    )

    prescription_date = db.Column(
        db.String(100),
        nullable=True
    )

    extracted_text = db.Column(
        db.Text,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )