"""Student profile: read, create/update, completion."""
from flask import Blueprint, g, request

from backend.models import profile_model as pm
from backend.utils.decorators import auth_required
from backend.utils.responses import fail, ok
from backend.utils.validators import EDU_LEVELS, clean_list, clean_text

bp = Blueprint("profile", __name__, url_prefix="/api/profile")


def _payload(profile):
    return {"profile": profile, "completion": pm.completeness(profile, g.user.get("name", "")),
            "user": {"name": g.user.get("name", ""), "email": g.user.get("email", "")}}


@bp.get("")
@auth_required
def get_profile():
    return ok(_payload(pm.get_profile(g.user_id)))


@bp.route("", methods=["POST", "PUT"])
@auth_required
def save_profile():
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        return fail("Please send your profile as JSON.")
    cur = pm.get_profile(g.user_id)
    fields = {}
    if "education" in d and isinstance(d["education"], dict):
        e = d["education"]
        level = clean_text(e.get("level"), 30)
        if level and level not in EDU_LEVELS:
            return fail("Please choose a valid education level.")
        year = clean_text(e.get("year"), 20)
        fields["education"] = {"level": level, "degree": clean_text(e.get("degree"), 80), "year": year,
                               "institution": clean_text(e.get("institution"), 120)}
    if "skills" in d:
        fields["skills"] = clean_list(d["skills"])
    if "interests" in d:
        fields["interests"] = clean_list(d["interests"])
    if "career_goals" in d and isinstance(d["career_goals"], dict):
        g_ = d["career_goals"]
        fields["career_goals"] = {k: clean_text(g_.get(k), 500 if k in ("short_term", "long_term", "notes") else 80)
                                  for k in ("preferred_domain", "short_term", "long_term", "learning_preference", "notes")}
    if not fields:
        return fail("Nothing to update.")
    cur_final = pm.save_profile(g.user_id, fields)
    return ok(_payload(cur_final), message="Profile saved.")
