"""Rule-based, explainable career matching.

    Total = Skills*0.40 + Interests*0.25 + Education*0.15 + Goals*0.20   (each 0-100)

* Skills    - share of the career's required skills the student has (85 pts)
              + share of nice-to-have skills (15 pts). A requirement written as
              "A|B|C" is met by any one of A, B or C.
* Interests - matches against the career's relevant interests; matching 3 (or all,
              if fewer) counts as a full score so long interest lists are not punished.
* Education - degree/field keyword fit (70) + education level adequacy (30).
* Goals     - preferred domain equals the career's domain (60) + goal keywords found
              in the short/long-term goal text (40).

Missing profile data scores 0 for that category and is reported in
`missing_fields`, with a low `confidence` flag - no fake precision.
The AI layer never changes any of these numbers.
"""
import re

from backend.utils.validators import LEVEL_RANK

WEIGHTS = {"skills": 0.40, "interests": 0.25, "education": 0.15, "goals": 0.20}

ALIASES = {
    "js": "javascript", "java script": "javascript", "node": "node.js", "nodejs": "node.js", "node js": "node.js",
    "py": "python", "python3": "python", "cpp": "c++", "c plus plus": "c++", "ml": "machine learning",
    "dl": "deep learning", "reactjs": "react", "react.js": "react", "html5": "html", "css3": "css",
    "mongo": "mongodb", "mongo db": "mongodb", "postgres": "postgresql", "mysql": "sql", "oracle sql": "sql",
    "postgresql": "sql", "sqlite": "sql", "rest": "rest apis", "rest api": "rest apis", "restful apis": "rest apis",
    "api": "rest apis", "apis": "rest apis", "api design": "rest apis", "dsa": "data structures",
    "data structure": "data structures", "oops": "oop", "object oriented programming": "oop",
    "object-oriented programming": "oop", "algorithm": "algorithms", "github": "git", "git/github": "git",
    "aws": "cloud computing", "azure": "cloud computing", "gcp": "cloud computing", "cloud": "cloud computing",
    "ms excel": "excel", "microsoft excel": "excel", "powerbi": "power bi", "dataviz": "data visualization",
    "data viz": "data visualization", "visualisation": "data visualization", "data visualisation": "data visualization",
    "stats": "statistics", "network": "networking", "computer networks": "networking", "tcp ip": "tcp/ip",
    "kali linux": "linux", "ubuntu": "linux", "bash": "scripting", "shell scripting": "scripting",
    "powershell": "scripting", "ci cd": "ci/cd", "cicd": "ci/cd", "jenkins": "ci/cd", "github actions": "ci/cd",
    "ux": "ux research", "ui": "ui design", "ui/ux": "ui design", "user research": "ux research",
    "wireframes": "wireframing", "prototype": "prototyping", "security": "security fundamentals",
    "cyber security": "security fundamentals", "cybersecurity": "security fundamentals", "pentesting": "penetration testing",
    "requirements analysis": "requirement analysis", "requirements gathering": "requirement analysis",
    "docs": "documentation", "problem-solving": "problem solving", "critical-thinking": "critical thinking",
    "responsive web design": "responsive design", "tensorflow": "deep learning", "pytorch": "deep learning",
    "keras": "deep learning", "scikit learn": "scikit-learn", "sklearn": "scikit-learn", "numpy": "numpy", "pandas": "pandas",
}


def norm(s):
    s = re.sub(r"\s+", " ", str(s or "").strip().lower())
    return ALIASES.get(s, s)


def _user_set(skills):
    return {norm(s) for s in skills if s}


def _req_met(req, have):
    """True if the user covers requirement `req` (may be 'A|B|C')."""
    return any(norm(opt) in have for opt in req.split("|"))


def req_label(req):
    opts = [o.strip() for o in req.split("|")]
    return opts[0] if len(opts) == 1 else "one of: " + ", ".join(opts)


def score_skills(user_skills, career):
    have = _user_set(user_skills)
    required = career.get("required_skills", [])
    nice = career.get("nice_to_have_skills", [])
    matched = [r for r in required if _req_met(r, have)]
    missing = [r for r in required if not _req_met(r, have)]
    nice_matched = [n for n in nice if _req_met(n, have)]
    if not have:
        return 0.0, [], [req_label(r) for r in missing], []
    req_part = (len(matched) / len(required) * 85) if required else 0
    nice_part = (len(nice_matched) / len(nice) * 15) if nice else 0
    return min(100.0, req_part + nice_part), [req_label(m) if "|" not in m else _which(m, have) for m in matched], [req_label(r) for r in missing], nice_matched


def _which(req, have):
    for opt in req.split("|"):
        if norm(opt) in have:
            return opt.strip()
    return req


def score_interests(user_interests, career):
    ci = {norm(i): i for i in career.get("relevant_interests", [])}
    ui = _user_set(user_interests)
    if not ui or not ci:
        return 0.0, []
    matched = [orig for key, orig in ci.items() if key in ui]
    target = min(3, len(ci))
    return min(100.0, len(matched) / target * 100), matched


def score_education(education, career):
    level, degree = (education.get("level") or "").strip(), (education.get("degree") or "").strip().lower()
    if not level and not degree:
        return 0.0, None
    pts, note = 0.0, []
    if degree:
        if any(k in degree for k in career.get("education_fields", [])):
            pts += 70
            note.append("your degree is relevant to this field")
        else:
            pts += 25
            note.append("your degree is not a typical match, but many people switch in")
    if level:
        need = LEVEL_RANK.get(career.get("min_education_level", "Undergraduate").lower(), 2)
        have = LEVEL_RANK.get(level.lower(), 0)
        if have >= need:
            pts += 30
            note.append("your education level meets the usual entry level")
        else:
            pts += 15
            note.append("this role usually expects a higher education level")
    return min(100.0, pts), "; ".join(note)


def score_goals(goals, career):
    domain = (goals.get("preferred_domain") or "").strip().lower()
    text = " ".join([goals.get("short_term", ""), goals.get("long_term", ""), goals.get("notes", "")]).lower()
    if not domain and not text.strip():
        return 0.0, []
    pts, reasons = 0.0, []
    if domain and domain == career.get("domain", "").lower():
        pts += 60
        reasons.append(f"matches your preferred domain ({career['domain']})")
    hits = [k for k in career.get("goal_keywords", []) if k.lower() in text]
    if hits:
        pts += 40 if len(hits) >= 2 else 25
        reasons.append("your goals mention: " + ", ".join(hits[:3]))
    if career["title"].lower() in text:
        pts = max(pts, 70) + (30 if pts >= 70 else 0)
        reasons.append("you named this career directly")
    return min(100.0, pts), reasons


def total_score(cat):
    return round(sum(cat[k] * WEIGHTS[k] for k in WEIGHTS), 1)


def missing_fields(profile):
    miss = []
    if not profile["skills"]:
        miss.append("skills")
    if not profile["interests"]:
        miss.append("interests")
    e = profile["education"]
    if not e.get("level") and not e.get("degree"):
        miss.append("education")
    g = profile["career_goals"]
    if not g.get("preferred_domain") and not (g.get("short_term") or g.get("long_term")):
        miss.append("career goals")
    return miss


def score_career(profile, career):
    s, m_sk, miss_sk, nice = score_skills(profile["skills"], career)
    i, m_int = score_interests(profile["interests"], career)
    e, e_note = score_education(profile["education"], career)
    g, g_reasons = score_goals(profile["career_goals"], career)
    cat = {"skills": round(s, 1), "interests": round(i, 1), "education": round(e, 1), "goals": round(g, 1)}
    factors = []
    if m_sk:
        factors.append(f"You already have {len(m_sk)} of {len(career['required_skills'])} core skills: {', '.join(m_sk)}.")
    if m_int:
        factors.append("Your interests line up: " + ", ".join(m_int) + ".")
    if e_note:
        factors.append(e_note.capitalize() + ".")
    factors.extend(x[0].upper() + x[1:] + "." for x in g_reasons)
    return {
        "career_slug": career["slug"], "career_title": career["title"], "domain": career["domain"],
        "description": career["description"], "category_scores": cat, "total_score": total_score(cat),
        "matched_skills": m_sk + nice, "missing_skills": miss_sk, "matched_interests": m_int, "factors": factors,
    }


def rank_careers(profile, careers):
    """Score every career and return them best-first (ties broken by title)."""
    results = [score_career(profile, c) for c in careers]
    results.sort(key=lambda r: (-r["total_score"], r["career_title"]))
    for idx, r in enumerate(results, 1):
        r["rank"] = idx
    return results
