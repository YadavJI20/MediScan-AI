from datetime import datetime

from database.db import db


class ScannedMedicine(db.Model):

    __tablename__ = "scanned_medicines"

    # ==========================================
    # PRIMARY KEY
    # ==========================================

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # ==========================================
    # USER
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
    # IMAGE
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

    def __repr__(self):

        return (
            f"<ScannedMedicine "
            f"{self.medicine_name}>"
        )