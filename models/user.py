from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from models import db

class User(db.Model):
    """
    User Model
    Stores parent/guardian credentials and profile details.
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='parent')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # 1-to-many relationship: One parent can have multiple registered children
    children = db.relationship(
        'Child',
        backref='parent_account',
        lazy=True,
        cascade='all, delete-orphan'
    )

    def set_password(self, raw_password):
        """Hash the plain text password securely using Werkzeug."""
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        """Verify password against the stored Werkzeug hash."""
        return check_password_hash(self.password, raw_password)

    def __repr__(self):
        return f"<User id={self.id} email='{self.email}' name='{self.name}'>"
