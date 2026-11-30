"""AI guidance: explanations and roadmap summaries for a recommended career."""
from datetime import datetime, timezone

from flask import Blueprint, current_app, g, request

from backend.models import profile_model as pm
from backend.models.career_model import get_career
from backend.services import ai_service, progress_service as ps, recommendation_service as rs
from backend.utils.decorators import auth_required
from backend.utils.ratelimit import rate_limit
from backend.utils.responses import fail, ok
from database.connection import get_db

bp = Blueprint("guidance", __name__, url_prefix="/api/guidance")


def _rec_for(user_id, profile, slug):
    recs = rs.stored(user_id) or rs.generate(user_id, profile)
    return next((r for r in recs if r["career_slug"] == slug), None)


def _guidance(user_id, profile, career, force):
    rec = _rec_for(user_id, profile, career["slug"])
    cached = rec.get("explanation")
    if cached and cached.get("source") == "ai" and not force:
        cached = dict(cached)
        cached["generated_at"] = cached["generated_at"].isoformat() if hasattr(cached.get("generated_at"), "isoformat") else cached.get("generated_at")
        return rec, {**cached, "cached": True}
    result = ai_service.generate_guidance(current_app.config, profile, career, rec)
    result["generated_at"] = datetime.now(timezone.utc)
    get_db().recommendations.update_one({"_id": rec["_id"]}, {"$set": {"explanation": result}})
    out = dict(result)
    out["generated_at"] = out["generated_at"].isoformat()
    return rec, {**out, "cached": False}


def _slug_career():
    d = request.get_json(silent=True) or {}
    career = get_career(str(d.get("career_slug") or d.get("career_id") or ""))
    return career, bool(d.get("force"))


@bp.post("/explain")
@auth_required
@rate_limit(12, 60)
def explain():
    career, force = _slug_career()
    if not career:
        return fail("Please choose a valid career.", 404)
    profile = pm.get_profile(g.user_id)
    if not profile["skills"] and not profile["interests"]:
        return fail("Add skills or interests to your profile first so the guidance can be personal.", 400)
    pm.record_view(g.user_id, career["slug"], career["title"])
    rec, guidance = _guidance(g.user_id, profile, career, force)
    return ok({"career": {"slug": career["slug"], "title": career["title"]}, "recommendation": rs.public(rec) | {"explanation": None},
               "guidance": guidance, "ai_configured": ai_service.is_configured(current_app.config)})


@bp.get("/status")
@auth_required
def status():
    return ok({"ai_configured": ai_service.is_configured(current_app.config), "provider": ai_service.provider_name(current_app.config)})


@bp.post("/roadmap")
@auth_required
@rate_limit(12, 60)
def roadmap_guidance():
    career, force = _slug_career()
    if not career:
        return fail("Please choose a valid career.", 404)
    profile = pm.get_profile(g.user_id)
    roadmap = ps.ensure_roadmap(g.user_id, profile, career)
    prog = get_db().progress.find_one({"user_id": g.user_id, "career_slug": career["slug"]})
    _, guidance = _guidance(g.user_id, profile, career, force)
    return ok({"roadmap": ps.roadmap_public(roadmap, prog), "guidance": guidance})
