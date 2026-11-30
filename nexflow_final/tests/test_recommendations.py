import pytest

from backend.services import recommendation_engine as eng
from backend.services.roadmap_service import build_roadmap, percentage
from database.seed_data import CAREERS
from tests.conftest import GOOD_PROFILE, make_client

P = {"skills": GOOD_PROFILE["skills"], "interests": GOOD_PROFILE["interests"], "education": GOOD_PROFILE["education"],
     "career_goals": {**GOOD_PROFILE["career_goals"], "notes": ""}}
EMPTY = {"skills": [], "interests": [], "education": {"level": "", "degree": "", "year": "", "institution": ""},
         "career_goals": {"preferred_domain": "", "short_term": "", "long_term": "", "learning_preference": "", "notes": ""}}


def test_weighted_formula_is_exact():
    cat = {"skills": 80, "interests": 50, "education": 100, "goals": 25}
    assert eng.total_score(cat) == round(80 * .40 + 50 * .25 + 100 * .15 + 25 * .20, 1) == 64.5
    assert sum(eng.WEIGHTS.values()) == pytest.approx(1.0)


def test_scores_within_0_100_and_ranking_sorted():
    ranked = eng.rank_careers(P, CAREERS)
    assert len(ranked) == len(CAREERS) >= 15
    for r in ranked:
        assert 0 <= r["total_score"] <= 100
        assert all(0 <= v <= 100 for v in r["category_scores"].values())
        assert r["total_score"] == eng.total_score(r["category_scores"])
    scores = [r["total_score"] for r in ranked]
    assert scores == sorted(scores, reverse=True) and [r["rank"] for r in ranked] == list(range(1, len(ranked) + 1))


def test_personalised_results_differ_by_profile():
    web = eng.rank_careers(P, CAREERS)[0]["career_slug"]
    sec = {**EMPTY, "skills": ["Networking", "Linux", "Ethical Hacking", "Python", "Security"], "interests": ["Cybersecurity"],
           "career_goals": {**EMPTY["career_goals"], "preferred_domain": "Security", "short_term": "ethical hacking, red team"}}
    assert web in ("full-stack-developer", "frontend-developer", "software-developer", "backend-developer")
    assert eng.rank_careers(sec, CAREERS)[0]["career_slug"] == "cybersecurity-analyst"


def test_empty_profile_is_handled_without_false_precision():
    ranked = eng.rank_careers(EMPTY, CAREERS)
    assert all(r["total_score"] == 0 for r in ranked)
    assert set(eng.missing_fields(EMPTY)) == {"skills", "interests", "education", "career goals"}


def test_alternative_skill_groups_and_aliases():
    c = next(c for c in CAREERS if c["slug"] == "software-developer")
    s, matched, missing, _ = eng.score_skills(["java", "DSA", "OOPs", "github", "Problem-solving", "mysql"], c)
    assert 70 < s < 80 and "Algorithms" in " ".join(missing)  # Algorithms still missing, everything else matched via aliases/groups
    assert "Java" in matched


def test_roadmap_is_personalised_and_progress_math():
    c = next(c for c in CAREERS if c["slug"] == "data-analyst")
    road = build_roadmap(P, c)
    text = " ".join(t["text"] for s in road for t in s["tasks"])
    assert "Learn Excel" in text and "Learn SQL" not in text  # known skill (SQL) skipped, gap (Excel) included
    ids = [t["id"] for s in road for t in s["tasks"]]
    assert len(ids) == len(set(ids))
    assert percentage(road, ids[:1]) == round(1 / len(ids) * 100) and percentage(road, ids) == 100 and percentage(road, []) == 0


def test_api_requires_profile_data_then_returns_ranked(client):
    assert client.post("/api/recommendations").status_code == 400
    client.post("/api/profile", GOOD_PROFILE)
    r = client.post("/api/recommendations")
    assert r.status_code == 201
    d = r.get_json()["data"]
    assert len(d["recommendations"]) >= 15 and d["recommendations"][0]["rank"] == 1
    assert d["profile_completion"] >= 90 and d["confidence"] == "high"
    got = client.get("/api/recommendations").get_json()["data"]
    assert [x["career_slug"] for x in got["recommendations"]] == [x["career_slug"] for x in d["recommendations"]] and got["stale"] is False
    client.post("/api/profile", {"skills": ["Cryptography"]})
    assert client.get("/api/recommendations").get_json()["data"]["stale"] is True


def test_recommendations_are_per_user(app):
    a, b = make_client(app, "a@x.com", "User Alpha"), make_client(app, "b@x.com", "User Beta")
    a.post("/api/profile", GOOD_PROFILE); a.post("/api/recommendations")
    assert b.get("/api/recommendations").get_json()["data"]["recommendations"] == []
