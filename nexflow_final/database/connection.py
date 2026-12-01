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
    app.extensions["nexflow_db_ready"] = False
    try:
        client = _make_client(app)
    except Exception as exc:  # e.g. malformed MONGODB_URI: keep the site up, report a safe hint on /api/health
        app.extensions["nexflow_db"] = None
        app.extensions["nexflow_db_error"] = type(exc).__name__
        log.error("MongoDB URI/config problem: %s", exc)
        return None
    db = client[app.config["MONGODB_DB"]]
    app.extensions["nexflow_db"] = db
    try:
        create_indexes(db)
        from database.seed_data import seed_careers
        n = seed_careers(db)
        app.extensions["nexflow_db_ready"] = True
        log.info("MongoDB connected; %s careers ready", n)
    except Exception as exc:  # keep the site up so /api/health can report the problem
        app.extensions["nexflow_db_error"] = type(exc).__name__
        log.error("MongoDB not ready at start-up: %s", exc)
    return db


def _index(coll, keys, **kw):
    """Create one index; never let a single index problem take the whole site down."""
    try:
        coll.create_index(keys, **kw)
    except Exception as exc:
        log.warning("Index on %s skipped: %s", coll.name, str(exc)[:160])


def create_indexes(db):
    # Records from the earlier prototype (no slug) would break the unique index, so clear them first.
    db.careers.delete_many({"slug": {"$exists": False}})
    str_ = lambda *f: {"partialFilterExpression": {k: {"$type": "string"} for k in f}}  # ignore legacy docs missing these fields
    _index(db.users, "email", unique=True, **str_("email"))
    _index(db.profiles, "user_id", unique=True, **str_("user_id"))
    _index(db.careers, "slug", unique=True, **str_("slug"))
    _index(db.recommendations, [("user_id", ASCENDING), ("rank", ASCENDING)])
    _index(db.roadmaps, [("user_id", ASCENDING), ("career_slug", ASCENDING)], unique=True, **str_("user_id", "career_slug"))
    _index(db.progress, [("user_id", ASCENDING), ("career_slug", ASCENDING)], unique=True, **str_("user_id", "career_slug"))
    _index(db.progress, [("user_id", ASCENDING), ("updated_at", DESCENDING)])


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
        current_app.extensions["nexflow_db_error"] = type(exc).__name__
        log.error("MongoDB still unavailable: %s", exc)
        return False
