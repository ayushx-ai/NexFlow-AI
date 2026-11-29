"""Career routes for fetching career pathways."""
from flask import Blueprint, request, jsonify, current_app, g
from flask_jwt_extended import jwt_required

from backend.models.career_model import get_all_careers, get_career_by_id, search_careers_by_skill, search_careers_by_interest
from backend.extensions import mongo
from backend.services.recommendation_engine import match_careers

bp = Blueprint('career', __name__)


@bp.route('/list_careers', methods=['GET'])
def list_careers():
    """Get all career pathways."""
    try:
        careers = get_all_careers()
        return jsonify({'careers': careers}), 200
    except Exception as e:
        current_app.logger.error(f"List careers error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/get_career/<career_id>', methods=['GET'])
def get_career(career_id):
    """Get a specific career by ID."""
    try:
        career = get_career_by_id(career_id)
        if not career:
            return jsonify({'error': 'Career not found'}), 404
        return jsonify({'career': career}), 200
    except Exception as e:
        current_app.logger.error(f"Get career error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/search_skill', methods=['GET'])
def search_by_skill():
    """Search careers by skill."""
    try:
        skill = request.args.get('skill', '').strip()
        if not skill:
            return jsonify({'error': 'Skill parameter required'}), 400

        careers = search_careers_by_skill(skill)
        return jsonify({'careers': careers, 'skill': skill}), 200
    except Exception as e:
        current_app.logger.error(f"Search by skill error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/search_interest', methods=['GET'])
def search_by_interest():
    """Search careers by interest."""
    try:
        interest = request.args.get('interest', '').strip()
        if not interest:
            return jsonify({'error': 'Interest parameter required'}), 400

        careers = search_careers_by_interest(interest)
        return jsonify({'careers': careers, 'interest': interest}), 200
    except Exception as e:
        current_app.logger.error(f"Search by interest error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/get_recommendations', methods=['POST'])
@jwt_required()
def get_recommendations():
    """Get career recommendations based on user profile."""
    try:
        email = get_jwt_identity()

        # Get user profile
        from backend.extensions import mongo
        profile = mongo.db.profiles.find_one({'user_id': email})

        if not profile:
            return jsonify({'error': 'Profile not found. Please complete your profile first.'}), 404

        # Get user skills, interests, education, goals
        user_skills = profile.get('skills', [])
        user_interests = profile.get('interests', [])
        user_education = profile.get('education', {})
        user_goals = profile.get('career_goals', [])

        # Build user profile dict
        user_profile = {
            'skills': user_skills,
            'interests': user_interests,
            'education': user_education,
            'career_goals': user_goals,
        }

        # Get career recommendations
        results = match_careers(user_profile)

        # Format response
        recommendations = []
        for i, result in enumerate(results):
            career = result['career']
            scores = result['category_scores']

            recommendations.append({
                'rank': i + 1,
                'career_id': career['id'],
                'title': career['title'],
                'description': career['description'],
                'total_score': result['total_score'],
                'category_scores': scores,
                'match_factors': {
                    'skills_match': scores['skills'],
                    'interest_alignment': scores['interest'],
                    'education_relevance': scores['education'],
                    'goal_fit': scores['goal'],
                },
                'recommended_skills': career.get('required_skills', []),
                'next_steps': career.get('next_steps', []),
            })

        return jsonify({
            'recommendations': recommendations,
            'total_count': len(recommendations),
        }), 200

    except Exception as e:
        current_app.logger.error(f"Get recommendations error: {e}")
        return jsonify({'error': 'Internal server error'}), 500