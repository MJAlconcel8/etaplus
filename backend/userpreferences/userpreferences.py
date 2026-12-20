from datetime import datetime
from extensions import db


class UserPreference(db.Model):
    __tablename__ = 'user_preferences'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    running_pace_min_per_km = db.Column(db.Float, nullable=True)
    walking_pace_min_per_km = db.Column(db.Float, nullable=True)
    cycling_pace_km_per_hour = db.Column(db.Float, nullable=True)
    distance_unit = db.Column(db.String(10), nullable=True)  # e.g., 'km' or 'miles'
    perferred_mode = db.Column(db.String(20), nullable=True)  # kept for database compatibility
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('preferences', lazy=True))

    @property
    def preferred_mode(self):
        return self.perferred_mode

    @preferred_mode.setter
    def preferred_mode(self, value):
        self.perferred_mode = value