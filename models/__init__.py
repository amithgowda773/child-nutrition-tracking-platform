from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy instance
db = SQLAlchemy()

# Import models so they are registered with SQLAlchemy
from models.user import User
from models.child import Child
from models.growth import GrowthRecord

__all__ = ['db', 'User', 'Child', 'GrowthRecord']
