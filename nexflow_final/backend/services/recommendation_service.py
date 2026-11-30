"""Glue between profile, careers, the scoring engine and storage."""
from datetime import datetime, timezone

from backend.models.career_model import all_careers
from backend.models.profile_model import completeness
from backend.services.recommendation_engine import missing_fields, rank_careers
from database.connection import get_db


def _iso(v):
    return v.isoformat() if hasattr(v, "isoformat") else v


def public(rec):
    r = {k: v for k, v in rec.items() if k not in ("_id", "user_id")}
    r["id"] = str(rec["_id"])
    r["created_at"] = _iso(rec.get("created_at"))
    ex = r.get("explanation")
    if isinstance(ex, dict) and "generated_at" in ex:
        ex["generated_at"] = _iso(ex["generated_at"])
    return r


def meta(profile, user_name):
    comp = completeness(profile, user_name)
    miss = missing_fields(profile)
    return {"profile_completion": comp, "missing_fields": miss,
            "confidence": "low" if comp < 50 or len(miss) >= 2 else ("medium" if comp < 80 or miss else "high")}


def generate(user_id, profile):
    """Score all careers, replace the user's stored recommendations, return them."""
    db = get_db()
    ranked = rank_careers(profile, all_careers())
    now = datetime.now(timezone.utc)
    old = {r["career_slug"]: r.get("explanation") for r in db.recommendations.find({"user_id": user_id})}
    db.recommendations.delete_many({"user_id": user_id})
    docs = []
    for r in ranked:
        doc = {**r, "user_id": user_id, "created_at": now}
        if old.get(r["career_slug"]):  # keep any AI explanation already generated
            doc["explanation"] = old[r["career_slug"]]
        docs.append(doc)
    if docs:
        db.recommendations.insert_many(docs)
    return list(db.recommendations.find({"user_id": user_id}).sort("rank", 1))


def stored(user_id):
    return list(get_db().recommendations.find({"user_id": user_id}).sort("rank", 1))
