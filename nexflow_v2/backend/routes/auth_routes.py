"""Authentication routes for user signup, login, and logout."""
import json
import hashlib
import base64
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    set_access_cookies,
    set_refresh_cookies,
    unset_jwt_cookies,
)

from backend.models.user_model import create_user_doc, verify_password
from backend.models.profile_model import create_profile_doc, add_skill, add_interest
from backend.models.career_model import get_all_careers
from backend.services.recommendation_engine import match_careers

bp = Blueprint('auth', __name__)


@bp.route('/api/auth/signup', methods=['POST'])
def signup():
    """Handle user signup."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        name = data.get('full_name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '').strip()
        confirm_password = data.get('confirm_password', '').strip()

        # Validation
        if not name:
            return jsonify({'error': 'Full name is required'}), 400
        if not email:
            return jsonify({'error': 'Email is required'}), 400
        if not password:
            return jsonify({'error': 'Password is required'}), 400
        if password != confirm_password:
            return jsonify({'error': 'Passwords do not match'}), 400

        # Check for duplicate email
        from backend.extensions import mongo
        existing = mongo.db.users.find_one({'email': email})
        if existing:
            return jsonify({'error': 'Email already registered'}), 409

        # Hash password (simple placeholder - use bcrypt in production)
        password_hash = hashlib.sha256(password.encode()).hexdigest()

        # Create user document
        user_doc = create_user_doc(name, email, password_hash)
        mongo.db.users.insert_one(user_doc)

        # Create initial profile
        profile_doc = create_profile_doc(user_id=email)
        mongo.db.profiles.insert_one(profile_doc)

        # Create access token
        access_token = create_access_token(identity=email)

        # Set cookie
        response = jsonify({
            'message': 'Account created successfully',
            'user': {'name': name, 'email': email},
        })
        set_access_cookies(response, access_token)

        return response, 201

    except Exception as e:
        current_app.logger.error(f"Signup error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/api/auth/login', methods=['POST'])
def login():
    """Handle user login."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        email = data.get('email', '').strip().lower()
        password = data.get('password', '').strip()

        if not email:
            return jsonify({'error': 'Email is required'}), 400
        if not password:
            return jsonify({'error': 'Password is required'}), 400

        # Find user by email
        from backend.extensions import mongo
        user = mongo.db.users.find_one({'email': email})

        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401

        # Verify password
        if not verify_password(user['password_hash'], password):
            return jsonify({'error': 'Invalid credentials'}), 401

        # Create access token
        access_token = create_access_token(identity=email)

        # Set cookie
        response = jsonify({
            'message': 'Login successful',
            'user': {'name': user['name'], 'email': user['email']},
        })
        set_access_cookies(response, access_token)

        return response, 200

    except Exception as e:
        current_app.logger.error(f"Login error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/api/auth/logout', methods=['POST'])
def logout():
    """Handle user logout."""
    try:
        response = jsonify({'message': 'Logout successful'})
        unset_jwt_cookies(response)
        return response, 200
    except Exception as e:
        current_app.logger.error(f"Logout error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/api/auth/me', methods=['GET'])
@jwt_required()
def me():
    """Get current user info."""
    try:
        from backend.extensions import mongo
        email = get_jwt_identity()

        user = mongo.db.users.find_one({'email': email}, {'password_hash': 0})
        profile = mongo.db.profiles.find_one({'user_id': email})

        if not user:
            return jsonify({'error': 'User not found'}), 404

        result = {
            'id': user['_id'],
            'name': user['name'],
            'email': user['email'],
            'created_at': user.get('created_at'),
        }

        if profile:
            result['profile'] = {
                'education': profile.get('education', {}),
                'skills': profile.get('skills', []),
                'interests': profile.get('interests', []),
                'career_goals': profile.get('career_goals', []),
                'preferences': profile.get('preferences', {}),
            }

        return jsonify(result), 200

    except Exception as e:
        current_app.logger.error(f"Get current user error: {e}")
        return jsonify({'error': 'Internal server error'}), 500