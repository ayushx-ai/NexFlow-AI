"""Career recommendations (rule-based scoring, ranking)."""
from flask import Blueprint, g

from backend.models import profile_model as pm
from backend.services import recommendation_service as rs
from backend.utils.decorators import auth_required
from backend.utils.responses import fail, ok

bp = Blueprint("recommendations", __name__, url_prefix="/api/recommendations")


@bp.post("")
@auth_required
def create():
    profile = pm.get_profile(g.user_id)
    if not profile["skills"] and not profile["interests"]:
        return fail("Add at least a few skills or interests to your profile first, then generate recommendations.", 400,
                    {"missing_fields": ["skills", "interests"]})
    recs = rs.generate(g.user_id, profile)
    return ok({"recommendations": [rs.public(r) for r in recs], **rs.meta(profile, g.user.get("name", ""))}, 201,
              "Recommendations generated from your latest profile.")


@bp.get("")
@auth_required
def list_():
    profile = pm.get_profile(g.user_id)
    recs = rs.stored(g.user_id)
    stale = False
    if recs and profile.get("updated_at") and hasattr(recs[0].get("created_at"), "isoformat"):
        stale = str(profile["updated_at"]) > recs[0]["created_at"].isoformat()
    return ok({"recommendations": [rs.public(r) for r in recs], "stale": stale, **rs.meta(profile, g.user.get("name", ""))})
