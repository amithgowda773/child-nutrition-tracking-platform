from datetime import datetime, date, timezone
from models import db

class Child(db.Model):
    """
    Child Model
    Stores personal, demographic, and contact information for a registered child.
    """
    __tablename__ = 'children'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    child_name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    parent_name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # 1-to-many relationship: One child has multiple growth records
    growth_records = db.relationship(
        'GrowthRecord',
        backref='child_profile',
        lazy=True,
        cascade='all, delete-orphan',
        order_by='(GrowthRecord.record_date.asc(), GrowthRecord.id.asc())'
    )

    @property
    def age(self):
        """Calculate and return child's age formatted as a readable string."""
        if not self.date_of_birth:
            return "N/A"
        today = date.today()
        if self.date_of_birth > today:
            return "Newborn"

        years = today.year - self.date_of_birth.year
        months = today.month - self.date_of_birth.month
        days = today.day - self.date_of_birth.day

        if days < 0:
            months -= 1
        if months < 0:
            years -= 1
            months += 12

        if years <= 0:
            return f"{max(months, 0)} months"
        elif months == 0:
            return f"{years} yrs"
        else:
            return f"{years} yrs {months} mos"

    @property
    def latest_growth(self):
        """Get the most recent growth record for this child."""
        if self.growth_records:
            return sorted(self.growth_records, key=lambda r: (r.record_date, r.id), reverse=True)[0]
        return None

    def __repr__(self):
        return f"<Child id={self.id} name='{self.child_name}' parent_id={self.user_id}>"
