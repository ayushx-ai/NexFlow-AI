"""Pathway selection, roadmap and progress tracking."""
from flask import Blueprint, g, request

from backend.models import profile_model as pm
from backend.models.career_model import get_career
from backend.services import progress_service as ps
from backend.utils.decorators import auth_required
from backend.utils.responses import fail, ok
from database.connection import get_db

bp = Blueprint("progress", __name__, url_prefix="/api")


@bp.get("/progress")
@auth_required
def get_progress():
    items, overall = ps.summary(g.user_id)
    prof = pm.get_profile(g.user_id)
    return ok({"selected_career": prof.get("selected_career", ""), "items": items, "overall_percentage": overall,
               "tasks_completed": sum(len(i["completed_tasks"]) for i in items)})


@bp.post("/progress")
@auth_required
def select_pathway():
    d = request.get_json(silent=True) or {}
    career = get_career(str(d.get("career_slug") or d.get("career_id") or ""))
    if not career:
        return fail("Career not found.", 404)
    profile = pm.get_profile(g.user_id)
    roadmap, prog = ps.select_pathway(g.user_id, profile, career)
    return ok({"roadmap": ps.roadmap_public(roadmap, prog), "selected_career": career["slug"]}, 201, f"{career['title']} is now your selected pathway.")


@bp.put("/progress/<progress_id>")
@auth_required
def update_progress(progress_id):
    d = request.get_json(silent=True) or {}
    task_id = d.get("task_id")
    if not isinstance(task_id, str) or not isinstance(d.get("completed"), bool):
        return fail("Please send task_id and completed (true/false).")
    prog = ps.set_task(g.user_id, progress_id, task_id, d["completed"])
    if prog is None:
        return fail("Progress record not found.", 404)
    if prog is False:
        return fail("That task is not part of this roadmap.", 400)
    return ok({"progress": ps.progress_doc_public(prog)})


@bp.get("/roadmap")
@auth_required
def get_roadmap():
    slug = request.args.get("career") or pm.get_profile(g.user_id).get("selected_career")
    if not slug:
        return ok({"roadmap": None, "selected_career": ""})
    db = get_db()
    road = db.roadmaps.find_one({"user_id": g.user_id, "career_slug": slug})
    if not road:
        career = get_career(slug)
        if not career:
            return fail("Career not found.", 404)
        road = ps.ensure_roadmap(g.user_id, pm.get_profile(g.user_id), career)
    prog = db.progress.find_one({"user_id": g.user_id, "career_slug": slug})
    return ok({"roadmap": ps.roadmap_public(road, prog), "selected_career": slug})


@bp.post("/roadmap/regenerate")
@auth_required
def regenerate():
    d = request.get_json(silent=True) or {}
    career = get_career(str(d.get("career_slug") or pm.get_profile(g.user_id).get("selected_career") or ""))
    if not career:
        return fail("Career not found.", 404)
    road = ps.ensure_roadmap(g.user_id, pm.get_profile(g.user_id), career, regenerate=True)
    prog = get_db().progress.find_one({"user_id": g.user_id, "career_slug": career["slug"]})
    return ok({"roadmap": ps.roadmap_public(road, prog)}, message="Roadmap refreshed from your latest profile.")
