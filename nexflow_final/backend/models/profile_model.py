"""Profile documents. Tolerates the older prototype shape (career_goals as a list)."""
from datetime import datetime, timezone

from database.connection import get_db


def _now():
    return datetime.now(timezone.utc)


def empty_profile(user_id):
    return {
        "user_id": user_id,
        "education": {"level": "", "degree": "", "year": "", "institution": ""},
        "skills": [], "interests": [],
        "career_goals": {"preferred_domain": "", "short_term": "", "long_term": "", "learning_preference": "", "notes": ""},
        "selected_career": "", "recent_views": [],
    }


def normalize(doc, user_id):
    """Return a profile dict with every key present, whatever shape is stored."""
    base = empty_profile(user_id)
    if not doc:
        return base
    edu = doc.get("education") or {}
    base["education"] = {
        "level": edu.get("level") or edu.get("education_level") or "",
        "degree": edu.get("degree") or "",
        "year": str(edu.get("year") or edu.get("current_academic_year") or ""),
        "institution": edu.get("institution") or "",
    }
    base["skills"] = [s for s in (doc.get("skills") or []) if isinstance(s, str)]
    base["interests"] = [s for s in (doc.get("interests") or []) if isinstance(s, str)]
    goals = doc.get("career_goals")
    if isinstance(goals, dict):
        base["career_goals"].update({k: (goals.get(k) or "") for k in base["career_goals"]})
    elif isinstance(goals, list):
        base["career_goals"]["short_term"] = ", ".join(str(g) for g in goals)
    prefs = doc.get("preferences")
    if isinstance(prefs, dict) and not base["career_goals"]["learning_preference"]:
        base["career_goals"]["learning_preference"] = str(prefs.get("learning_preference") or "")
    base["selected_career"] = doc.get("selected_career") or ""
    base["recent_views"] = doc.get("recent_views") or []
    base["updated_at"] = doc["updated_at"].isoformat() if hasattr(doc.get("updated_at"), "isoformat") else doc.get("updated_at")
    return base


def get_profile(user_id):
    return normalize(get_db().profiles.find_one({"user_id": user_id}), user_id)


def save_profile(user_id, fields):
    fields = dict(fields)
    fields["updated_at"] = _now()
    get_db().profiles.update_one({"user_id": user_id}, {"$set": fields}, upsert=True)
    return get_profile(user_id)


def record_view(user_id, slug, title):
    prof = get_profile(user_id)
    views = [v for v in prof["recent_views"] if v.get("slug") != slug]
    views.insert(0, {"slug": slug, "title": title, "at": _now().isoformat()})
    get_db().profiles.update_one({"user_id": user_id}, {"$set": {"recent_views": views[:5]}}, upsert=True)


def completeness(profile, user_name=""):
    """0-100 completion score based on how much useful context the student gave."""
    e, g = profile["education"], profile["career_goals"]
    pts = 0
    pts += 10 if user_name else 0
    pts += 10 if e["level"] else 0
    pts += 10 if e["degree"] else 0
    pts += 5 if e["year"] else 0
    pts += 20 if len(profile["skills"]) >= 3 else (10 if profile["skills"] else 0)
    pts += 15 if len(profile["interests"]) >= 2 else (7 if profile["interests"] else 0)
    pts += 10 if g["preferred_domain"] else 0
    pts += 10 if g["short_term"] else 0
    pts += 5 if g["long_term"] else 0
    pts += 5 if g["learning_preference"] else 0
    return min(100, pts)
