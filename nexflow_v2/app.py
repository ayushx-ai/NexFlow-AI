"""Main Flask application for NexFlow AI - Google AI Studio compatible."""
import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

# Register blueprints
from backend.routes.auth_routes import bp as auth_bp
from backend.routes.profile_routes import bp as profile_bp
from backend.routes.career_routes import bp as career_bp
from backend.routes.guidance_routes import bp as guidance_bp


def create_app(test_config=None):
    """Application factory pattern."""
    app = Flask(__name__)
    CORS(app, supports_credentials=True, origins="*")

    # Load configuration
    app.config.from_object('config.Config')

    if test_config:
        app.config.from_mapping(test_config)

    # Force set MONGO_URI for flask_pymongo
    app.config['MONGO_URI'] = os.environ.get('MONGODB_URI') or os.environ.get('MONGO_URI') or 'mongodb://localhost:27017'
    app.config['MONGO_DB'] = os.environ.get('MONGODB_DB') or os.environ.get('MONGO_DB') or 'nexflow_ai'

    # Initialize JWT (was missing - auth routes need it)
    JWTManager(app)

    # Initialize MongoDB connection
    from backend.app import init_app as init_mongo
    init_mongo(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(career_bp)
    app.register_blueprint(guidance_bp)

    # Health check route
    @app.route('/api/health', methods=['GET'])
    def health():
        return jsonify({'status': 'ok', 'message': 'NexFlow AI API is running'}), 200

    # Page routes (HTML templates)
    from flask import render_template, redirect

    def page(template):
        return render_template(template, theme_name='light')

    @app.route('/')
    def index():
        return page('index.html')

    @app.route('/login')
    def login_page():
        return page('login.html')

    @app.route('/signup')
    def signup_page():
        return page('signup.html')

    @app.route('/dashboard')
    def dashboard_page():
        return page('dashboard.html')

    @app.route('/profile')
    def profile_page():
        return page('profile.html')

    @app.route('/roadmap')
    def roadmap_page():
        return page('roadmap.html')

    @app.route('/progress')
    def progress_page():
        return page('progress.html')

    @app.route('/recommendations')
    @app.route('/guidance')
    @app.route('/settings')
    def other_pages():
        return redirect('/dashboard')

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