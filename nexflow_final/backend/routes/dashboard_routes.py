"""Aggregated numbers for the dashboard overview (all from MongoDB)."""
from flask import Blueprint, g

from backend.models import profile_model as pm
from backend.services import progress_service as ps, recommendation_service as rs
from backend.utils.decorators import auth_required
from backend.utils.responses import ok
from database.connection import get_db

bp = Blueprint("dashboard", __name__, url_prefix="/api")


@bp.get("/dashboard")
@auth_required
def overview():
    profile = pm.get_profile(g.user_id)
    recs = rs.stored(g.user_id)
    m = rs.meta(profile, g.user.get("name", ""))
    sel = profile.get("selected_career", "")
    items, overall = ps.summary(g.user_id)
    sel_prog = next((i for i in items if i["career_slug"] == sel), None)
    top = recs[0] if recs else None
    if m["profile_completion"] < 60:
        nxt = {"text": "Complete your profile for more accurate matches", "href": "/profile"}
    elif not recs:
        nxt = {"text": "Generate your career recommendations", "href": "/recommendations"}
    elif not sel:
        nxt = {"text": f"Explore {top['career_title']} and pick a pathway", "href": "/guidance"}
    else:
        nxt = {"text": "Continue your learning roadmap", "href": "/roadmap"}
    return ok({
        "name": g.user.get("name", ""), **m,
        "total_recommendations": len(recs),
        "top_match": {"title": top["career_title"], "slug": top["career_slug"], "score": top["total_score"]} if top else None,
        "top_recommendations": [{"title": r["career_title"], "slug": r["career_slug"], "score": r["total_score"], "category_scores": r["category_scores"]} for r in recs[:6]],
        "selected_career": {"slug": sel, "title": (sel_prog or {}).get("career_title", sel)} if sel else None,
        "roadmap_progress": sel_prog["completion_percentage"] if sel_prog else 0,
        "overall_progress": overall, "recent_views": profile.get("recent_views", []), "next_action": nxt,
        "skills_count": len(profile["skills"]), "interests_count": len(profile["interests"]),
    })
