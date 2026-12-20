import os
from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2 import id_token
from extensions import db
from auth.users import User
from sqlalchemy.exc import IntegrityError

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


# This route handles the Google OAuth login process. It checks if the user exists in the database based on their Google sub (unique identifier). If the user exists, it returns their information. If not, it creates a new user entry in the database and returns the new user's information.
@auth_bp.route('/google', methods=['POST'])
def google_login():
	body = request.get_json(silent=True)
	if not isinstance(body, dict):
		return jsonify(error='Request body must be a JSON object.'), 400

	token = body.get('id_token')
	if not isinstance(token, str) or not token.strip():
		return jsonify(error='A Google ID token is required.'), 400

	client_id = current_app.config.get('GOOGLE_CLIENT_ID')
	if not client_id:
		current_app.logger.error('GOOGLE_CLIENT_ID is not configured.')
		return jsonify(error='Google sign-in is not configured.'), 503
	if not current_app.config.get('JWT_SECRET_KEY'):
		current_app.logger.error('JWT_SECRET_KEY is not configured.')
		return jsonify(error='Authentication is not configured.'), 503

	try:
		claims = id_token.verify_oauth2_token(
			token.strip(), GoogleRequest(), audience=client_id
		)
	except (ValueError, GoogleAuthError):
		return jsonify(error='The Google ID token is invalid or expired.'), 401

	google_sub = claims.get('sub')
	email = claims.get('email')
	name = claims.get('name') or email
	if (
		not isinstance(google_sub, str)
		or not isinstance(email, str)
		or not email
		or claims.get('email_verified') is not True
	):
		return jsonify(error='Google did not provide a verified email address.'), 401

	user = User.query.filter_by(google_sub=google_sub).first()
	is_new_user = user is None
	email_owner = User.query.filter_by(email=email).first()
	if email_owner is not None and email_owner != user:
		return jsonify(error='This email is already associated with another account.'), 409

	if is_new_user:
		user = User(google_sub=google_sub, email=email, name=name)
		db.session.add(user)
	else:
		user.email = email
		user.name = name

	try:
		db.session.commit()
	except IntegrityError:
		db.session.rollback()
		# A concurrent login may have created this Google user first.
		user = User.query.filter_by(google_sub=google_sub).first()
		if user is None:
			return jsonify(error='An account already exists for this email.'), 409

	access_token = create_access_token(identity=str(user.id))
	return jsonify(
		access_token=access_token,
		token_type='Bearer',
		is_new_user=is_new_user,
		user={'id': user.id, 'email': user.email, 'name': user.name},
	), 200
 
# This endpoint returns the authenticated user's information using their JWT access token.
@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
	try:
		user_id = int(get_jwt_identity())
	except (TypeError, ValueError):
		return jsonify(error='Invalid access token identity.'), 401

	user = db.session.get(User, user_id)
	if user is None:
		return jsonify(error='User not found.'), 404

	return jsonify(user={
		'id': user.id,
		'email': user.email,
		'name': user.name,
	}), 200

