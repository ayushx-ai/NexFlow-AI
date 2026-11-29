"""AI Guidance routes for explanations and roadmap generation."""
from flask import Blueprint, request, jsonify, current_app, g, abort
from flask_jwt_extended import jwt_required

from backend.services.ai_service import get_ai_provider

bp = Blueprint('guidance', __name__)


@bp.route('/api/explain', methods=['POST'])
@jwt_required()
def get_explanation():
    """Get AI explanation for a career recommendation."""
    try:
        email = get_jwt_identity()

        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        career_id = data.get('career_id')
        if not career_id:
            return jsonify({'error': 'career_id is required'}), 400

        from backend.extensions import mongo

        # Get user profile
        profile = mongo.db.profiles.find_one({'user_id': email})
        if not profile:
            return jsonify({'error': 'Profile not found'}), 404

        # Get the selected career
        from backend.models.career_model import get_career_by_id
        career = get_career_by_id(career_id)
        if not career:
            return jsonify({'error': 'Career not found'}), 404

        # Get category scores - we need to calculate them or get from context
        user_skills = profile.get('skills', [])
        user_interests = profile.get('interests', [])
        user_education = profile.get('education', {})
        user_goals = profile.get('career_goals', [])

        from backend.services.recommendation_engine import calculate_skills_match, calculate_interest_alignment, calculate_education_relevance, calculate_goal_fit, calculate_total_score

        # Calculate scores for this specific career
        skills_score = calculate_skills_match(user_skills, career['required_skills'])
        interest_score = calculate_interest_alignment(user_interests, career['relevant_interests'])
        education_score = calculate_education_relevance(
            user_education.get('education_level', '') if isinstance(user_education, dict) else user_education,
            career.get('education_requirements', '')
        )
        goal_score = calculate_goal_fit(user_goals, career.get('goals', ''))

        category_scores = {
            'skills': skills_score,
            'interest': interest_score,
            'education': education_score,
            'goal': goal_score,
            'total_score': calculate_total_score({
                'skills': skills_score,
                'interest': interest_score,
                'education': education_score,
                'goal': goal_score,
            }),
        }

        # Get AI explanation
        ai_provider = get_ai_provider()
        explanation = ai_provider.explain_recommendation(profile, {'career': career}, category_scores)

        return jsonify({
            'career_explanation': explanation.get('career_explanation', ''),
            'strengths': explanation.get('strengths', ''),
            'skill_gaps': explanation.get('skill_gaps', ''),
            'recommended_skills': explanation.get('recommended_skills', career.get('required_skills', [])),
            'learning_steps': explanation.get('learning_steps', ''),
            'project_suggestions': explanation.get('project_suggestions', ''),
            'roadmap_summary': explanation.get('roadmap_summary', ''),
        }), 200

    except Exception as e:
        current_app.logger.error(f"Get explanation error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@bp.route('/api/guidance/roadmap', methods=['POST'])
@jwt_required()
def get_roadmap():
    """Get AI-powered learning roadmap."""
    try:
        email = get_jwt_identity()

        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        career_id = data.get('career_id')
        if not career_id:
            return jsonify({'error': 'career_id is required'}), 400

        from backend.extensions import mongo

        # Get user profile
        profile = mongo.db.profiles.find_one({'user_id': email})
        if not profile:
            return jsonify({'error': 'Profile not found'}), 404

        # Get the selected career
        from backend.models.career_model import get_career_by_id
        career = get_career_by_id(career_id)
        if not career:
            return jsonify({'error': 'Career not found'}), 404

        # Get category scores
        user_skills = profile.get('skills', [])
        user_interests = profile.get('interests', [])
        user_education = profile.get('education', {})
        user_goals = profile.get('career_goals', [])

        from backend.services.recommendation_engine import calculate_skills_match, calculate_interest_alignment, calculate_education_relevance, calculate_goal_fit, calculate_total_score

        # Calculate scores for this specific career
        skills_score = calculate_skills_match(user_skills, career['required_skills'])
        interest_score = calculate_interest_alignment(user_interests, career['relevant_interests'])
        education_score = calculate_education_relevance(
            user_education.get('education_level', '') if isinstance(user_education, dict) else user_education,
            career.get('education_requirements', '')
        )
        goal_score = calculate_goal_fit(user_goals, career.get('goals', ''))

        category_scores = {
            'skills': skills_score,
            'interest': interest_score,
            'education': education_score,
            'goal': goal_score,
            'total_score': calculate_total_score({
                'skills': skills_score,
                'interest': interest_score,
                'education': education_score,
                'goal': goal_score,
            }),
        }

        # Get AI roadmap
        ai_provider = get_ai_provider()
        roadmap = ai_provider.generate_roadmap(profile, {'career': career}, category_scores)

        return jsonify({
            'stages': roadmap.get('stages', []),
            'completion_strategy': roadmap.get('completion_strategy', ''),
            'recommended_resources': roadmap.get('recommended_resources', ''),
        }), 200

    except Exception as e:
        current_app.logger.error(f"Get roadmap error: {e}")
        return jsonify({'error': 'Internal server error'}), 500