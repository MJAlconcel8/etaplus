from datetime import datetime
from extensions import db

class RouteHistory(db.Model):
    __tablename__ = 'route_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    origin_place_id = db.Column(db.String(255), nullable=True)
    destination_place_id = db.Column(db.String(255), nullable=True)
    transport_mode = db.Column(db.String(50), nullable=True)  # e.g. 'driving', 'walking', 'cycling'
    pace_or_speed_used = db.Column(db.Float, nullable=True)  # e.g. pace in min/km or speed in km/h
    calculated_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('route_history', lazy=True))