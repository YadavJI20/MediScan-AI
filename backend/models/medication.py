from datetime import datetime

from database.db import db


class Medication(db.Model):

    __tablename__ = "medications"

    # ==========================================
    # PRIMARY KEY
    # ==========================================

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # ==========================================
    # USER ID
    # ==========================================

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    # ==========================================
    # MEDICINE INFORMATION
    # ==========================================

    medicine_name = db.Column(
        db.String(255),
        nullable=True
    )

    composition = db.Column(
        db.Text,
        nullable=True
    )

    manufacturer = db.Column(
        db.String(255),
        nullable=True
    )

    strength = db.Column(
        db.String(100),
        nullable=True
    )

    batch_number = db.Column(
        db.String(100),
        nullable=True
    )

    # ==========================================
    # DATES
    # ==========================================

    manufacturing_date = db.Column(
        db.String(50),
        nullable=True
    )

    expiry_date = db.Column(
        db.String(50),
        nullable=True
    )

    # ==========================================
    # ORIGINAL IMAGE
    # ==========================================

    filename = db.Column(
        db.String(255),
        nullable=False
    )

    file_path = db.Column(
        db.String(500),
        nullable=False
    )

    # ==========================================
    # OCR TEXT
    # ==========================================

    extracted_text = db.Column(
        db.Text,
        nullable=True
    )

    # ==========================================
    # CREATED DATE
    # ==========================================

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    # ==========================================
    # REPRESENTATION
    # ==========================================

    def __repr__(self):

        return (
            f"<Medication "
            f"{self.medicine_name}>"
        )