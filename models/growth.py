from datetime import datetime, timezone
from models import db

class GrowthRecord(db.Model):
    """
    GrowthRecord Model
    Stores historical anthropometric measurements (height, weight, BMI) for a child.
    """
    __tablename__ = 'growth_records'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    child_id = db.Column(db.Integer, db.ForeignKey('children.id', ondelete='CASCADE'), nullable=False, index=True)
    record_date = db.Column(db.Date, nullable=False)
    height = db.Column(db.Float, nullable=False)  # in centimeters (cm)
    weight = db.Column(db.Float, nullable=False)  # in kilograms (kg)
    bmi = db.Column(db.Float, nullable=False)     # Body Mass Index: kg / (m^2)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    @staticmethod
    def compute_bmi(height_cm, weight_kg):
        """
        Compute Body Mass Index (BMI).
        Formula: weight (kg) / [height (m)]^2
        """
        try:
            h = float(height_cm)
            w = float(weight_kg)
            if h <= 0 or w <= 0:
                return 0.0
            height_m = h / 100.0
            bmi_val = w / (height_m ** 2)
            return round(bmi_val, 2)
        except (ValueError, ZeroDivisionError, TypeError):
            return 0.0

    @property
    def bmi_category(self):
        """Return clinical interpretation category for the calculated BMI."""
        if not self.bmi or self.bmi <= 0:
            return "Unknown"
        if self.bmi < 18.5:
            return "Underweight"
        elif 18.5 <= self.bmi < 25.0:
            return "Normal weight"
        elif 25.0 <= self.bmi < 30.0:
            return "Overweight"
        else:
            return "Obese"

    @property
    def bmi_badge_class(self):
        """Return corresponding Bootstrap 5 badge color class."""
        cat = self.bmi_category
        if cat == "Normal weight":
            return "bg-success"
        elif cat == "Underweight":
            return "bg-warning text-dark"
        elif cat == "Overweight":
            return "bg-warning text-dark"
        elif cat == "Obese":
            return "bg-danger"
        return "bg-secondary"

    def __repr__(self):
        return f"<GrowthRecord id={self.id} child_id={self.child_id} date={self.record_date} bmi={self.bmi}>"
