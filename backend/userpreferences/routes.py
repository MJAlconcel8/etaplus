import os
from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from extensions import db
from auth.users import User
from sqlalchemy.exc import IntegrityError

userpreferences_bp = Blueprint('userpreferences', __name__, url_prefix='/userpreferences')


# This route creates or updates the authenticated user's travel preferences (walking, running, or cycling).
# Defaults to walking if no preference is provided.
@userpreferences_bp.route('/preferences', methods=['POST'])
@jwt_required()
def set_user_preferences():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user is None:
        return jsonify(error='User not found.'), 404
    
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(error='Request body must be a JSON object.'), 400

    preference = body.get('preference', 'walking')
    if preference not in ['walking', 'running', 'cycling']:
        return jsonify(error='Invalid preference. Must be "walking", "running", or "cycling".'), 400
    user.preferences = preference
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error='Failed to update preferences due to a database error.'), 500

    return jsonify(message='Preferences updated successfully.', preferences=user.preferences), 200


#This route handles the rettrieval of user preferences for the authenticated user. It requires a valid JWT token to access the route. If the user is found in the database, it returns their preferences; otherwise, it returns an error message.
@userpreferences_bp.route('/preferences', methods=['GET'])
@jwt_required()
def get_user_preferences():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user is None:
        return jsonify(error='User not found.'), 404
    
    return jsonify(preferences=user.preferences), 200

# This route handles the update of user preferences for the authenticated user. It requires a valid JWT token to access the route. If the user is found in the database, it updates their preferences with the provided data; otherwise, it returns an error message.
@userpreferences_bp.route('/preferences', methods=['PUT'])
@jwt_required()
def update_user_preferences():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if user is None:
        return jsonify(error='User not found.'), 404

    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(error='Request body must be a JSON object.'), 400

    preference = body.get('preference', 'walking')
    if preference not in ['walking', 'running', 'cycling']:
        return jsonify(error='Invalid preference. Must be "walking", "running", or "cycling".'), 400

    user.preferences = preference
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(error='Failed to update preferences due to a database error.'), 500

    return jsonify(message='Preferences updated successfully.', preferences=user.preferences), 200