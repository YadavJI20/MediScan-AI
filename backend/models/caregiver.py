from datetime import datetime
from database.db import db

class Caregiver(db.Model):
    __tablename__ = "caregivers"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), nullable=True)
    phone = db.Column(db.String(30), nullable=True)
    relationship = db.Column(db.String(80), nullable=True)
    permission = db.Column(db.String(80), default="view")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
