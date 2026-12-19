from datetime import datetime
from extensions import db

class UserPreference(db.Model):
    __tablename__ = 'user_preferences'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    origin_place_id = db.Column(db.String(255), nullable=True)
    destination_place_id = db.Column(db.String(255), nullable=True)
    origin_label = db.Column(db.String(255), nullable=True)
    destination_label = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('preferences', lazy=True))