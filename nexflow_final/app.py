"""NexFlow AI - Flask application factory.

Gunicorn entry point:  gunicorn app:application
Local development:     python app.py
"""
import logging
import os

from flask import Flask, jsonify, redirect, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_jwt_extended.exceptions import CSRFError

from config import Config
from database.connection import get_db, init_db
from backend.utils.responses import fail


def create_app(test_config=None):
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    origins = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
    CORS(app, resources={r"/api/*": {"origins": origins}}, supports_credentials=True)
    jwt = JWTManager(app)
    init_db(app)

    # ---- blueprints
    from backend.routes import (auth_routes, career_routes, dashboard_routes, guidance_routes, page_routes,
                                profile_routes, progress_routes, recommendation_routes)
    for m in (auth_routes, profile_routes, career_routes, recommendation_routes, guidance_routes, progress_routes,
              dashboard_routes, page_routes):
        app.register_blueprint(m.bp)

    # ---- JWT error handling: JSON for the API, redirect for pages
    @jwt.unauthorized_loader
    def _no_token(reason):
        return _auth_problem("Please log in to continue.")

    @jwt.invalid_token_loader
    def _bad_token(reason):
        return _auth_problem("Your session is invalid. Please log in again.")

    @jwt.expired_token_loader
    def _expired(h, p):
        return _auth_problem("Your session expired. Please log in again.")

    @app.errorhandler(CSRFError)
    def _csrf(e):
        return fail("Security check failed. Please refresh the page and try again.", 401)

    def _auth_problem(msg):
        if request.path.startswith("/api/"):
            return fail(msg, 401)
        return redirect("/login")

    @app.errorhandler(404)
    def _404(e):
        if request.path.startswith("/api/"):
            return fail("Not found.", 404)
        return redirect("/")

    @app.errorhandler(405)
    def _405(e):
        return fail("Method not allowed.", 405)

    @app.errorhandler(413)
    def _413(e):
        return fail("Request too large.", 413)

    @app.errorhandler(500)
    def _500(e):
        app.logger.exception("Unhandled error: %s", e)
        return fail("Something went wrong on our side. Please try again.", 500)

    @app.after_request
    def _headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if request.path.startswith("/api/") or request.path in ("/dashboard", "/profile", "/recommendations", "/guidance", "/roadmap", "/progress", "/settings"):
            resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.get("/api/health")
    def health():
        try:
            get_db().command("ping")
            db_ok = True
        except Exception:
            db_ok = False
        body = {"status": "ok" if db_ok else "degraded", "service": "NexFlow AI", "database": "connected" if db_ok else "unavailable",
                "ai_configured": bool(app.config.get("AI_API_KEY"))}
        if not db_ok or not app.extensions.get("nexflow_db_ready"):
            body["hint"] = app.extensions.get("nexflow_db_error", "not initialised yet")  # error type only, never secrets
        return jsonify(body), 200

    return app


# Gunicorn imports this. Tests set NEXFLOW_SKIP_APP=1 so no real DB connection is attempted at import.
application = None if os.environ.get("NEXFLOW_SKIP_APP") == "1" else create_app()

if __name__ == "__main__":
    (application or create_app()).run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=Config.DEBUG)
