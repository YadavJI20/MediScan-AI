from datetime import datetime
from database.db import db

class AdherenceLog(db.Model):
    __tablename__ = "adherence_logs"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey("scanned_medicines.id"), nullable=True)
    scheduled_date = db.Column(db.String(20), nullable=False)
    scheduled_time = db.Column(db.String(20), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="taken")
    notes = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
