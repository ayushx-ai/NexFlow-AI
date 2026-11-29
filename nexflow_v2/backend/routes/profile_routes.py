"""Profile management routes."""
from flask import Blueprint, request, jsonify, current_app, g
from flask_jwt_extended import jwt_required

from backend.models.profile_model import (
    create_profile_doc, update_profile_doc, add_skill, add_interest,
    remove_skill, remove_interest
)
from backend.extensions import mongo

bp = Blueprint('profile', __name__)


@bp.route('/get_profile', methods=['GET'])
@bp.route('/api/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user's profile."""
    try:
        email = get_jwt_identity()

        profile = mongo.db.profiles.find_one({'user_id': email})

        if not profile:
            # Return empty profile structure
            return jsonify({
                'education': {},
                'skills': [],
                'interests': [],
                'career_goals': [],
                'preferences': {},
                'is_new': True
            }), 200

        return jsonify({
            'education': profile.get('education', {}),
            'skills': profile.get('skills', []),
            'interests': profile.get('interests', []),
            'career_goals': profile.get('career_goals', []),
            'preferences': profile.get('preferences', {}),
            'is_new': False
        }), 200

    except Exception as e:
        current_app.logger.error(f"Get profile error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/update_profile', methods=['POST', 'PUT'])
@bp.route('/api/profile', methods=['POST', 'PUT'])
@jwt_required()
def update_profile():
    """Update current user's profile."""
    try:
        email = get_jwt_identity()
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        updates = {}

        # Education fields
        edu = data.get('education')
        if edu:
            updates['education'] = edu

        # Skills
        skills = data.get('skills')
        if skills:
            if isinstance(skills, list):
                for skill in skills:
                    if skill and skill.strip():
                        mongo.db.profiles.update_one(
                            {'user_id': email},
                            {'$push': {'skills': skill}, '$set': {'updated_at': datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')}},
                            upsert=True
                        )

        # Interests
        interests = data.get('interests')
        if interests:
            for interest in interests:
                if interest and interest.strip():
                    mongo.db.profiles.update_one(
                        {'user_id': email},
                        {'$push': {'interests': interest}, '$set': {'updated_at': datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')}},
                        upsert=True
                    )

        # Career goals
        career_goals = data.get('career_goals')
        if career_goals:
            updates['career_goals'] = career_goals

        # Preferences
        preferences = data.get('preferences')
        if preferences:
            updates['preferences'] = preferences

        # Update profile
        if updates:
            update_result = mongo.db.profiles.update_one(
                {'user_id': email},
                {'$set': updates, '$set': {'updated_at': datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')}}
            )

            if update_result.matched_count == 0:
                # Create new profile if doesn't exist
                profile_doc = create_profile_doc(user_id=email, **updates)
                mongo.db.profiles.insert_one(profile_doc)

        # Return updated profile
        return get_profile()

    except Exception as e:
        current_app.logger.error(f"Update profile error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/add_skill', methods=['POST'])
@jwt_required()
def add_skill_endpoint():
    """Add a skill to the user's profile."""
    try:
        email = get_jwt_identity()
        data = request.get_json()
        skill = data.get('skill', '').strip() if data else ''

        if not skill:
            return jsonify({'error': 'Skill name is required'}), 400

        # Add skill to profile
        mongo.db.profiles.update_one(
            {'user_id': email},
            {'$push': {'skills': skill}, '$set': {'updated_at': datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')}},
            upsert=True
        )

        # Return updated profile
        return get_profile()

    except Exception as e:
        current_app.logger.error(f"Add skill error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/remove_skill/<skill_name>', methods=['DELETE'])
@jwt_required()
def remove_skill_endpoint(skill_name):
    """Remove a skill from the user's profile."""
    try:
        email = get_jwt_identity()

        mongo.db.profiles.update_one(
            {'user_id': email},
            {'$pull': {'skills': skill_name}}
        )

        # Return updated profile
        return get_profile()

    except Exception as e:
        current_app.logger.error(f"Remove skill error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/add_interest', methods=['POST'])
@jwt_required()
def add_interest_endpoint():
    """Add an interest to the user's profile."""
    try:
        email = get_jwt_identity()
        data = request.get_json()
        interest = data.get('interest', '').strip() if data else ''

        if not interest:
            return jsonify({'error': 'Interest name is required'}), 400

        # Add interest to profile
        mongo.db.profiles.update_one(
            {'user_id': email},
            {'$push': {'interests': interest}, '$set': {'updated_at': datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')}},
            upsert=True
        )

        # Return updated profile
        return get_profile()

    except Exception as e:
        current_app.logger.error(f"Add interest error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/remove_interest/<interest_name>', methods=['DELETE'])
@jwt_required()
def remove_interest_endpoint(interest_name):
    """Remove an interest from the user's profile."""
    try:
        email = get_jwt_identity()

        mongo.db.profiles.update_one(
            {'user_id': email},
            {'$pull': {'interests': interest_name}}
        )

        # Return updated profile
        return get_profile()

    except Exception as e:
        current_app.logger.error(f"Remove interest error: {e}")
        return jsonify({'error': 'Internal server error'}), 500