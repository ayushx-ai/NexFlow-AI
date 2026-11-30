"""Career lookups."""
from bson import ObjectId

from database.connection import get_db


def _clean(doc):
    if not doc:
        return None
    doc = dict(doc)
    doc["id"] = doc["slug"]
    doc.pop("_id", None)
    for k in ("created_at", "updated_at"):
        doc.pop(k, None)
    return doc


def all_careers():
    return [_clean(c) for c in get_db().careers.find({"slug": {"$exists": True}}).sort("title", 1)]


def get_career(ident):
    db = get_db()
    doc = db.careers.find_one({"slug": ident})
    if not doc:
        try:
            doc = db.careers.find_one({"_id": ObjectId(ident)})
        except Exception:
            doc = None
    return _clean(doc)
