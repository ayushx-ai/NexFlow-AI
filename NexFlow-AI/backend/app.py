"""Backend application initialization."""
from flask_pymongo import PyMongo
from flask import jsonify
from datetime import datetime
from backend.extensions import mongo


def init_app(app):
    """Initialize the app with MongoDB connection."""
    import os
    uri = os.environ.get('MONGODB_URI') or os.environ.get('MONGO_URI') or app.config.get('MONGODB_URI') or app.config.get('MONGO_URI') or 'mongodb://localhost:27017'
    db_name = os.environ.get('MONGODB_DB') or os.environ.get('MONGO_DB') or app.config.get('MONGODB_DB') or 'nexflow_ai'

    app.config['MONGO_URI'] = uri
    app.config['MONGO_DB'] = db_name
    mongo.init_app(app)
    register_dashboard_routes(app)


def register_dashboard_routes(app):
    """Register dashboard API routes."""

    @app.route('/api/dashboard-stats', methods=['GET'])
    def dashboard_stats():
        """Get dashboard statistics from MongoDB."""
        try:
            user_count = mongo.db.profiles.count_documents({})
            recommendations_count = mongo.db.career_recommendations.count_documents({}) if hasattr(mongo.db, 'career_recommendations') else 0

            # Get overall progress average
            profiles = mongo.db.profiles.find()
            total_progress = 0
            count = 0
            for profile in profiles:
                progress = profile.get('progress', 0) or 0
                total_progress += progress
                count += 1

            overall_progress = (total_progress / count * 100) if count > 0 else 0

            # Get top match - most common career
            top_match = "—"
            if count > 0:
                # Simple top match logic - could be enhanced
                top_match = "Software Engineer"  # placeholder

            return jsonify({
                'total_recommendations': recommendations_count,
                'overall_progress': round(overall_progress),
                'top_match_title': top_match,
                'user_count': user_count
            }), 200

        except Exception as e:
            import logging
            logging.error(f"Dashboard stats error: {e}")
            return jsonify({'error': 'Internal server error'}), 500