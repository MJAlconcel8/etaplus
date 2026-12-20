from datetime import datetime, timedelta

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy.exc import IntegrityError

from auth.users import User
from extensions import db
from userpreferences.travel_time import calculate_travel_duration
from userpreferences.userpreferences import UserPreference


userpreferences_bp = Blueprint('userpreferences', __name__, url_prefix='/userpreferences')

VALID_MODES = ('walking', 'running', 'cycling')
PACE_FIELDS = {
    'walking': 'walking_pace_min_per_km',
    'running': 'running_pace_min_per_km',
    'cycling': 'cycling_pace_km_per_hour',
}


def _get_authenticated_user():
    try:
        user_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        return None
    return db.session.get(User, user_id)


def _get_preferences(user):
    return UserPreference.query.filter_by(user_id=user.id).first()


def _serialize_preferences(preferences):
    if preferences is None:
        return {
            'preference': 'walking',
            'distance_unit': 'km',
            'walking_pace_min_per_km': None,
            'running_pace_min_per_km': None,
            'cycling_pace_km_per_hour': None,
        }

    return {
        'preference': preferences.perferred_mode or 'walking',
        'distance_unit': preferences.distance_unit or 'km',
        'walking_pace_min_per_km': preferences.walking_pace_min_per_km,
        'running_pace_min_per_km': preferences.running_pace_min_per_km,
        'cycling_pace_km_per_hour': preferences.cycling_pace_km_per_hour,
    }


def _save_user_preferences(partial=False):
    user = _get_authenticated_user()
    if user is None:
        return jsonify(error='User not found.'), 404

    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(error='Request body must be a JSON object.'), 400

    if not partial or 'preference' in body:
        preference = body.get('preference', 'walking')
        if preference not in VALID_MODES:
            return jsonify(error='Invalid preference. Must be "walking", "running", or "cycling".'), 400

    if not partial or 'distance_unit' in body:
        distance_unit = body.get('distance_unit', 'km')
        if distance_unit not in ('km', 'miles'):
            return jsonify(error='Invalid distance_unit. Must be "km" or "miles".'), 400

    user_preference = _get_preferences(user)
    if user_preference is None:
        user_preference = UserPreference(user_id=user.id)
        db.session.add(user_preference)

    if not partial or 'preference' in body:
        user_preference.preferred_mode = preference
    if not partial or 'distance_unit' in body:
        user_preference.distance_unit = distance_unit

    for field_name in PACE_FIELDS.values():
        if not partial or field_name in body:
            value = body.get(field_name)
            if value is not None:
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    return jsonify(error=f'{field_name} must be a number.'), 400
                if value <= 0:
                    return jsonify(error=f'{field_name} must be greater than zero.'), 400
            setattr(user_preference, field_name, value)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error='Failed to update preferences due to a database error.'), 500

    return jsonify(
        message='Preferences updated successfully.',
        preferences=_serialize_preferences(user_preference),
    ), 200


@userpreferences_bp.route('/preferences', methods=['POST'])
@jwt_required()
def set_user_preferences():
    return _save_user_preferences()


@userpreferences_bp.route('/preferences', methods=['GET'])
@jwt_required()
def get_user_preferences():
    user = _get_authenticated_user()
    if user is None:
        return jsonify(error='User not found.'), 404

    return jsonify(preferences=_serialize_preferences(_get_preferences(user))), 200


@userpreferences_bp.route('/preferences', methods=['PATCH'])
@jwt_required()
def update_user_preferences():
    return _save_user_preferences(partial=True)


@userpreferences_bp.route('/estimate', methods=['POST'])
@jwt_required()
def estimate_finish_time():
    user = _get_authenticated_user()
    if user is None:
        return jsonify(error='User not found.'), 404

    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(error='Request body must be a JSON object.'), 400

    distance = body.get('distance_km', body.get('distance'))
    if isinstance(distance, bool) or not isinstance(distance, (int, float)):
        return jsonify(error='distance_km must be a number.'), 400

    preferences = _get_preferences(user)
    mode = body.get('mode', preferences.perferred_mode if preferences else 'walking')
    if mode not in VALID_MODES:
        return jsonify(error='Invalid mode. Must be "walking", "running", or "cycling".'), 400

    distance_unit = body.get('distance_unit')
    if distance_unit is None:
        distance_unit = preferences.distance_unit if preferences else 'km'
    if distance_unit not in ('km', 'miles'):
        return jsonify(error='Invalid distance_unit. Must be "km" or "miles".'), 400

    distance_km = float(distance) * 1.609344 if distance_unit == 'miles' else float(distance)

    try:
        estimate = calculate_travel_duration(distance_km, mode, preferences)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400

    start_time = body.get('start_time')
    finish_time = None
    if start_time:
        try:
            parsed_start = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            finish_time = parsed_start + timedelta(minutes=estimate['duration_minutes'])
            finish_time = finish_time.isoformat()
        except (AttributeError, TypeError, ValueError):
            return jsonify(error='start_time must be an ISO-8601 datetime.'), 400

    return jsonify(
        mode=mode,
        distance_km=round(distance_km, 6),
        distance_unit=distance_unit,
        duration_minutes=round(estimate['duration_minutes'], 2),
        duration_seconds=estimate['duration_seconds'],
        pace_or_speed_used=estimate['pace_or_speed_used'],
        finish_time=finish_time,
    ), 200