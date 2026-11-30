"""Career catalogue + UI option lists."""
from flask import Blueprint, request

from backend.models.career_model import all_careers, get_career
from backend.utils.responses import fail, ok
from backend.utils.validators import EDU_LEVELS

bp = Blueprint("careers", __name__, url_prefix="/api")

INTERESTS = ["Software Development", "Web Development", "Artificial Intelligence", "Machine Learning", "Data Science", "Data Analytics",
             "Cybersecurity", "Cloud Computing", "DevOps", "Networking", "Databases", "Mobile Apps", "Design", "Business", "Research",
             "Finance", "Management", "Problem Solving"]
DOMAINS = ["Software Development", "Data & AI", "Security", "Cloud & Infrastructure", "Design", "Business & Management"]
EXTRA_SKILLS = ["Communication", "Problem Solving", "Critical Thinking", "Leadership", "Teamwork", "Time Management"]


@bp.get("/careers")
def list_careers():
    q = (request.args.get("q") or "").strip().lower()
    items = all_careers()
    if q:
        items = [c for c in items if q in c["title"].lower() or q in c["domain"].lower() or q in c["description"].lower()]
    return ok({"careers": items, "count": len(items)})


@bp.get("/careers/<ident>")
def career_detail(ident):
    c = get_career(ident)
    return ok({"career": c}) if c else fail("Career not found.", 404)


@bp.get("/meta/options")
def options():
    skills = set(EXTRA_SKILLS)
    for c in all_careers():
        for s in c["required_skills"] + c.get("nice_to_have_skills", []):
            skills.update(x.strip() for x in s.split("|"))
    return ok({"skills": sorted(skills, key=str.lower), "interests": INTERESTS, "domains": DOMAINS, "education_levels": EDU_LEVELS,
               "learning_preferences": ["Videos & courses", "Reading & documentation", "Hands-on projects", "Mentor / group study"]})
