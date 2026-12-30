from datetime import datetime
from database.db import db

class MedicineReminder(db.Model):
    __tablename__ = "medicine_reminders"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    medicine_id = db.Column(db.Integer, db.ForeignKey("scanned_medicines.id"), nullable=True)
    title = db.Column(db.String(255), nullable=False)
    reminder_time = db.Column(db.String(20), nullable=False)
    frequency = db.Column(db.String(50), nullable=False, default="Daily")
    dose = db.Column(db.String(100), nullable=True)
    refill_date = db.Column(db.String(50), nullable=True)
    enabled = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
