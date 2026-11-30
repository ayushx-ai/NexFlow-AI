"""MongoDB connection (PyMongo). One client per app, indexes created once."""
import logging
from flask import current_app
from pymongo import ASCENDING, DESCENDING, MongoClient

log = logging.getLogger("nexflow.db")


def _make_client(app):
    if app.config.get("TESTING") and app.config.get("USE_MONGOMOCK"):
        import mongomock  # test-only dependency
        return mongomock.MongoClient()
    return MongoClient(app.config["MONGODB_URI"], serverSelectionTimeoutMS=8000, connectTimeoutMS=8000)


def init_db(app):
    client = _make_client(app)
    db = client[app.config["MONGODB_DB"]]
    app.extensions["nexflow_db"] = db
    app.extensions["nexflow_db_ready"] = False
    try:
        create_indexes(db)
        from database.seed_data import seed_careers
        n = seed_careers(db)
        app.extensions["nexflow_db_ready"] = True
        log.info("MongoDB connected; %s careers ready", n)
    except Exception as exc:  # keep the site up so /api/health can report the problem
        log.error("MongoDB not ready at start-up: %s", exc)
    return db


def create_indexes(db):
    db.users.create_index("email", unique=True)
    db.profiles.create_index("user_id", unique=True)
    db.careers.create_index("slug", unique=True)
    db.recommendations.create_index([("user_id", ASCENDING), ("rank", ASCENDING)])
    db.roadmaps.create_index([("user_id", ASCENDING), ("career_slug", ASCENDING)], unique=True)
    db.progress.create_index([("user_id", ASCENDING), ("career_slug", ASCENDING)], unique=True)
    db.progress.create_index([("user_id", ASCENDING), ("updated_at", DESCENDING)])


def get_db():
    return current_app.extensions["nexflow_db"]


def ensure_ready():
    """Lazy retry if the database was unreachable at start-up."""
    if current_app.extensions.get("nexflow_db_ready"):
        return True
    try:
        db = get_db()
        create_indexes(db)
        from database.seed_data import seed_careers
        seed_careers(db)
        current_app.extensions["nexflow_db_ready"] = True
        return True
    except Exception as exc:
        log.error("MongoDB still unavailable: %s", exc)
        return False
