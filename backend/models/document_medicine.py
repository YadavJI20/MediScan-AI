from datetime import datetime

from database.db import db


class DocumentMedicine(db.Model):

    __tablename__ = "document_medicines"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    document_id = db.Column(
        db.Integer,
        db.ForeignKey("documents.id"),
        nullable=False
    )

    medicine_name = db.Column(
        db.String(255),
        nullable=True
    )

    dosage = db.Column(
        db.String(100),
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )