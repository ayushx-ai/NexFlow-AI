"""Roadmap persistence and progress tracking (all data is per user)."""
from datetime import datetime, timezone

from bson import ObjectId

from backend.models import profile_model
from backend.services.roadmap_service import build_roadmap, percentage
from database.connection import get_db


def _now():
    return datetime.now(timezone.utc)


def _iso(v):
    return v.isoformat() if hasattr(v, "isoformat") else v


def ensure_roadmap(user_id, profile, career, regenerate=False):
    db = get_db()
    doc = db.roadmaps.find_one({"user_id": user_id, "career_slug": career["slug"]})
    if doc and not regenerate:
        return doc
    stages = build_roadmap(profile, career)
    prog = db.progress.find_one({"user_id": user_id, "career_slug": career["slug"]})
    done = [t for t in (prog or {}).get("completed_tasks", [])]
    valid = {t["id"] for s in stages for t in s["tasks"]}
    done = [t for t in done if t in valid]  # keep progress for tasks that still exist
    pct = percentage(stages, done)
    db.roadmaps.update_one(
        {"user_id": user_id, "career_slug": career["slug"]},
        {"$set": {"career_title": career["title"], "stages": stages, "completion_status": pct, "updated_at": _now()},
         "$setOnInsert": {"created_at": _now()}}, upsert=True)
    db.progress.update_one(
        {"user_id": user_id, "career_slug": career["slug"]},
        {"$set": {"career_title": career["title"], "completed_tasks": done, "completion_percentage": pct, "updated_at": _now()},
         "$setOnInsert": {"started_at": _now()}}, upsert=True)
    return db.roadmaps.find_one({"user_id": user_id, "career_slug": career["slug"]})


def progress_doc_public(p):
    return {"id": str(p["_id"]), "career_slug": p["career_slug"], "career_title": p.get("career_title", ""),
            "completed_tasks": p.get("completed_tasks", []), "completion_percentage": p.get("completion_percentage", 0),
            "updated_at": _iso(p.get("updated_at")), "started_at": _iso(p.get("started_at"))}


def roadmap_public(r, progress):
    return {"career_slug": r["career_slug"], "career_title": r.get("career_title", ""), "stages": r["stages"],
            "completed_tasks": progress.get("completed_tasks", []) if progress else [],
            "completion_percentage": progress.get("completion_percentage", 0) if progress else 0,
            "progress_id": str(progress["_id"]) if progress else None, "updated_at": _iso(r.get("updated_at"))}


def select_pathway(user_id, profile, career):
    roadmap = ensure_roadmap(user_id, profile, career)
    profile_model.save_profile(user_id, {"selected_career": career["slug"]})
    profile_model.record_view(user_id, career["slug"], career["title"])
    progress = get_db().progress.find_one({"user_id": user_id, "career_slug": career["slug"]})
    return roadmap, progress


def set_task(user_id, progress_id, task_id, completed):
    db = get_db()
    try:
        prog = db.progress.find_one({"_id": ObjectId(progress_id), "user_id": user_id})
    except Exception:
        prog = None
    if not prog:
        return None
    road = db.roadmaps.find_one({"user_id": user_id, "career_slug": prog["career_slug"]})
    valid = {t["id"] for s in (road or {}).get("stages", []) for t in s["tasks"]}
    if task_id not in valid:
        return False
    done = set(prog.get("completed_tasks", []))
    done.add(task_id) if completed else done.discard(task_id)
    done = sorted(done)
    pct = percentage(road["stages"], done)
    db.progress.update_one({"_id": prog["_id"]}, {"$set": {"completed_tasks": done, "completion_percentage": pct, "updated_at": _now()}})
    db.roadmaps.update_one({"_id": road["_id"]}, {"$set": {"completion_status": pct, "updated_at": _now()}})
    return db.progress.find_one({"_id": prog["_id"]})


def summary(user_id):
    db = get_db()
    items = []
    for p in db.progress.find({"user_id": user_id}).sort("updated_at", -1):
        item = progress_doc_public(p)
        road = db.roadmaps.find_one({"user_id": user_id, "career_slug": p["career_slug"]})
        item["total_tasks"] = sum(len(s["tasks"]) for s in road["stages"]) if road else 0
        items.append(item)
    overall = round(sum(i["completion_percentage"] for i in items) / len(items)) if items else 0
    return items, overall
