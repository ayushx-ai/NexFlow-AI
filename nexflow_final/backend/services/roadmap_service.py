"""Personalised learning roadmap built from the career record + the student's skill gaps."""
import re

from backend.services.recommendation_engine import _req_met, _user_set, req_label


def _tid(stage_idx, text):
    return f"s{stage_idx}-" + re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40]


def _task(stage_idx, text, kind="learn"):
    return {"id": _tid(stage_idx, text), "text": text, "type": kind}


def build_roadmap(profile, career):
    have = _user_set(profile.get("skills", []))
    required = career["required_skills"]
    gaps = [req_label(r) for r in required if not _req_met(r, have)]
    known = [req_label(r) for r in required if _req_met(r, have)]
    nice_gaps = [n for n in career.get("nice_to_have_skills", []) if not _req_met(n, have)]
    stages = []

    def add(title, desc, topics, project=None, milestone=None, skills=None):
        i = len(stages)
        tasks = [_task(i, t) for t in topics]
        if project:
            tasks.append(_task(i, "Build: " + project, "project"))
        if milestone:
            tasks.append(_task(i, "Milestone: " + milestone, "milestone"))
        stages.append({"id": f"stage-{i + 1}", "title": title, "description": desc, "skills": skills or [], "tasks": tasks})

    prereq = career.get("prerequisites", [])
    add("Strengthen your foundations", "Make sure the basics are solid before going deep.",
        prereq[:3] or ["Revise core fundamentals"], milestone="You can explain the basics without notes", skills=prereq[:3])

    core_topics = [f"Learn {g}" for g in gaps[:4]] or [f"Go deeper in {k}" for k in known[:2]]
    add("Close your core skill gaps",
        "These required skills are not on your profile yet." if gaps else "You already cover the core skills - now deepen them.",
        core_topics, milestone="Use each new skill in a small exercise", skills=gaps[:4] or known[:2])

    rest = gaps[4:] + nice_gaps[:2]
    add("Learn the tools of the trade", "Tools and technologies used on the job.",
        [f"Get hands-on with {t}" for t in career.get("tools", [])[:4]] + [f"Learn {r}" for r in rest[:2]],
        milestone="Set up a working environment with these tools", skills=career.get("tools", [])[:4])

    projects = career.get("project_ideas", [])
    add("Build practical projects", "Projects prove skills far better than certificates.",
        ["Plan scope and requirements for your project", "Write clean, documented code/work and commit often"],
        project=projects[0] if projects else "A portfolio project", milestone="First project completed and published")
    if len(projects) > 1:
        add("Level up with a second project", "Show range and depth with a more advanced build.",
            ["Add one new skill or tool you have not used yet"], project=projects[1], milestone="Second project live with a README")

    steps = career.get("next_steps", [])
    add("Portfolio and Git/GitHub", "Make your work easy to find and understand.",
        ["Create a clean GitHub profile and pin your best projects", "Write case-study style READMEs"] + steps[:1],
        milestone="Portfolio link ready to share")
    add("Interview and job preparation", "Get ready to be hired or to apply for internships.",
        steps[1:3] + ["Prepare a 60-second introduction", "Practise mock interviews"],
        milestone="Apply to your first 5 roles/internships")
    return stages


def total_tasks(stages):
    return sum(len(s["tasks"]) for s in stages)


def percentage(stages, completed):
    ids = {t["id"] for s in stages for t in s["tasks"]}
    if not ids:
        return 0
    return round(len(ids & set(completed)) / len(ids) * 100)
