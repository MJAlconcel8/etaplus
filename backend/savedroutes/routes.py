from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy.exc import IntegrityError

from auth.users import User
from savedroutes.savedroutes import SavedRoute
from extensions import db

savedroutes_bp = Blueprint('savedroutes', __name__, url_prefix='/savedroutes')


def _get_authenticated_user():
    try:
        user_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        return None
    return db.session.get(User, user_id)


#This route creates a route for a user and saves it to the database. It requires authentication via JWT.
@savedroutes_bp.route('routes', methods=['POST'])
@jwt_required()
def create_saved_route():
    user = _get_authenticated_user()
    if user is None:
        return jsonify({"error": "User not found."}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    origin_place_id = data.get('origin_place_id')
    destination_place_id = data.get('destination_place_id')
    origin_label = data.get('origin_label')
    destination_label = data.get('destination_label')

    if not origin_place_id or not destination_place_id:
        return jsonify({"error": "Origin and destination place IDs are required."}), 400

    new_saved_route = SavedRoute(
        origin_place_id=origin_place_id,
        destination_place_id=destination_place_id,
        origin_label=origin_label,
        destination_label=destination_label
    )
    user.saved_routes.append(new_saved_route)

    try:
        db.session.add(new_saved_route)
        db.session.commit()
        return jsonify({"message": "Route saved successfully.", "route": {
            "id": new_saved_route.id,
            "origin_place_id": new_saved_route.origin_place_id,
            "destination_place_id": new_saved_route.destination_place_id,
            "origin_label": new_saved_route.origin_label,
            "destination_label": new_saved_route.destination_label,
            "created_at": new_saved_route.created_at.isoformat()
        }}), 201
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Failed to save the route. Please try again."}), 500

# This route retrieves all saved routes for the authenticated user. It requires authentication via JWT.
@savedroutes_bp.route('routes', methods=['GET'])
@jwt_required()
def get_saved_routes():
    user = _get_authenticated_user()
    if user is None:
        return jsonify({"error": "User not found."}), 404

    saved_routes = user.saved_routes

    routes_list = [{
        "id": route.id,
        "origin_place_id": route.origin_place_id,
        "destination_place_id": route.destination_place_id,
        "origin_label": route.origin_label,
        "destination_label": route.destination_label,
        "created_at": route.created_at.isoformat()
    } for route in saved_routes]

    return jsonify({"saved_routes": routes_list}), 200

# This route deletes a specific saved route for the authenticated user. It requires authentication via JWT.
@savedroutes_bp.route('routes/<int:route_id>', methods=['DELETE'])
@jwt_required()
def delete_saved_route(route_id):
    user = _get_authenticated_user()
    if user is None:
        return jsonify({"error": "User not found."}), 404

    saved_route = next((route for route in user.saved_routes if route.id == route_id), None)

    if not saved_route:
        return jsonify({"error": "Saved route not found."}), 404

    try:
        db.session.delete(saved_route)
        db.session.commit()
        return jsonify({"message": "Saved route deleted successfully."}), 200
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Failed to delete the saved route. Please try again."}), 500

# This route deletes all saved routes for the authenticated user. It requires authentication via JWT.
@savedroutes_bp.route('routes/delete_all', methods=['DELETE'])
@jwt_required()
def delete_all_saved_routes():
    user = _get_authenticated_user()
    if user is None:
        return jsonify({"error": "User not found."}), 404

    saved_routes = user.saved_routes

    if not saved_routes:
        return jsonify({"error": "No saved routes found for the user."}), 404

    try:
        for route in saved_routes:
            db.session.delete(route)
        db.session.commit()
        return jsonify({"message": "All saved routes deleted successfully."}), 200
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Failed to delete all saved routes. Please try again."}), 500

# This route updates a specific saved route for the authenticated user. It requires authentication via JWT.
@savedroutes_bp.route('routes/<int:route_id>', methods=['PATCH'])
@jwt_required()
def update_saved_route(route_id):
    user = _get_authenticated_user()
    if user is None:
        return jsonify({"error": "User not found."}), 404

    saved_route = next((route for route in user.saved_routes if route.id == route_id), None)

    if not saved_route:
        return jsonify({"error": "Saved route not found."}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400
    origin_place_id = data.get('origin_place_id')
    destination_place_id = data.get('destination_place_id')
    origin_label = data.get('origin_label')
    destination_label = data.get('destination_label')

    if origin_place_id:
        saved_route.origin_place_id = origin_place_id
    if destination_place_id:
        saved_route.destination_place_id = destination_place_id
    if origin_label:
        saved_route.origin_label = origin_label
    if destination_label:
        saved_route.destination_label = destination_label

    try:
        db.session.commit()
        return jsonify({"message": "Saved route updated successfully.", "route": {
            "id": saved_route.id,
            "origin_place_id": saved_route.origin_place_id,
            "destination_place_id": saved_route.destination_place_id,
            "origin_label": saved_route.origin_label,
            "destination_label": saved_route.destination_label,
            "created_at": saved_route.created_at.isoformat()
        }}), 200
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Failed to update the saved route. Please try again."}), 500