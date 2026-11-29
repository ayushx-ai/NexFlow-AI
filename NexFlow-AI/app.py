"""Main Flask application for NexFlow AI."""
import os
from flask import Flask, jsonify
from flask_cors import CORS

# Register blueprints
from backend.routes.auth_routes import bp as auth_bp
from backend.routes.profile_routes import bp as profile_bp
from backend.routes.career_routes import bp as career_bp
from backend.routes.guidance_routes import bp as guidance_bp

from backend.app import mongo


def create_app(test_config=None):
    """Application factory pattern."""
    app = Flask(__name__)
    CORS(app, supports_credentials=True, origins="*")

    # Load configuration
    app.config.from_object('config')

    if test_config:
        app.config.from_mapping(test_config)

    # Initialize MongoDB connection
    from backend.app import mongo
    mongo.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(career_bp)
    app.register_blueprint(guidance_bp)

    # Health check route
    @app.route('/api/health', methods=['GET'])
    def health():
        return jsonify({'status': 'ok', 'message': 'NexFlow AI API is running'}), 200

    # Serve static files from the root directory
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve(path):
        if path.startswith('api/'):
            return jsonify({'error': 'Not found'}), 404
        return send_from_directory('static', path)

    # API info route
    @app.route('/api/info', methods=['GET'])
    def api_info():
        return jsonify({
            'name': 'NexFlow AI API',
            'version': '1.0.0',
            'description': 'AI-Powered Career Pathway & Decision Support System',
            'endpoints': {
                'auth': ['POST /signup', 'POST /login', 'POST /logout', 'GET /me'],
                'profile': ['GET /profile', 'POST /profile', 'POST /skills', 'DELETE /skills/<name>', 'POST /interests', 'DELETE /interests/<name>'],
                'career': ['GET /careers', 'GET /careers/<id>', 'GET /careers/search/skill', 'GET /careers/search/interest', 'POST /recommendations'],
                'guidance': ['POST /guidance/explain', 'POST /guidance/roadmap'],
            }
        }), 200

    return app


# Production: used by Gunicorn via "from app import create_app"
# Development: use "python app.py"
def run_dev():
    """Run the app in development mode."""
    app = create_app()
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    )


# For Gunicorn production deployment
application = create_app()

if __name__ == '__main__':
    run_dev()