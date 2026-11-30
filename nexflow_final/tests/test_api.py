import json
from unittest import mock

from backend.services import ai_service
from tests.conftest import GOOD_PROFILE, make_client


def test_health_and_careers_public(anon):
    h = anon.get("/api/health").get_json()
    assert h["service"] == "NexFlow AI" and "api_key" not in json.dumps(h).lower()
    careers = anon.get("/api/careers").get_json()["data"]["careers"]
    assert len(careers) >= 15 and all(c["required_skills"] and c["description"] and c["tools"] for c in careers)
    assert anon.get("/api/careers/data-analyst").get_json()["data"]["career"]["title"] == "Data Analyst"
    assert anon.get("/api/careers/nope").status_code == 404
    assert "Python" in anon.get("/api/meta/options").get_json()["data"]["skills"]


def test_pages_render_public_and_private(client, anon):
    for url in ["/", "/login", "/signup"]:
        assert anon.get(url).status_code == 200, url
    for url in ["/dashboard", "/profile", "/recommendations", "/guidance", "/roadmap", "/progress", "/settings"]:
        r = client.get(url)
        assert r.status_code == 200 and b"NexFlow" in r.data, url


def test_ai_missing_key_gives_labelled_fallback(client):
    client.post("/api/profile", GOOD_PROFILE)
    r = client.post("/api/guidance/explain", {"career_slug": "full-stack-developer"})
    g = r.get_json()["data"]["guidance"]
    assert r.status_code == 200 and g["source"] == "fallback" and g["message"] and g["data"]["career_explanation"]
    assert r.get_json()["data"]["ai_configured"] is False
    assert "Full Stack Developer" in g["data"]["career_explanation"]  # uses real recommendation data


def _gemini_ok(url, payload=None, headers=None, timeout=30, method="POST"):
    body = {"career_explanation": "You fit because of Python and SQL.", "strengths": ["Python"], "skill_gaps": ["Docker"],
            "recommended_skills": ["Docker"], "learning_steps": ["Learn Docker"], "project_suggestions": ["Deploy an app"],
            "roadmap_summary": "Build and deploy."}
    return {"candidates": [{"content": {"parts": [{"text": "```json\n" + json.dumps(body) + "\n```"}]}}]}


def test_ai_success_is_validated_and_labelled_ai(app, client):
    app.config["AI_API_KEY"] = "test-key"
    client.post("/api/profile", GOOD_PROFILE)
    with mock.patch.object(ai_service, "_http", side_effect=_gemini_ok):
        g = client.post("/api/guidance/explain", {"career_slug": "full-stack-developer"}).get_json()["data"]["guidance"]
    assert g["source"] == "ai" and g["data"]["career_explanation"].startswith("You fit") and g["model"]


def test_ai_does_not_change_scores_and_is_cached(app, client):
    app.config["AI_API_KEY"] = "test-key"
    client.post("/api/profile", GOOD_PROFILE)
    before = {r["career_slug"]: r["total_score"] for r in client.post("/api/recommendations").get_json()["data"]["recommendations"]}
    with mock.patch.object(ai_service, "_http", side_effect=_gemini_ok) as m:
        client.post("/api/guidance/explain", {"career_slug": "data-analyst"})
        again = client.post("/api/guidance/explain", {"career_slug": "data-analyst"}).get_json()["data"]["guidance"]
        assert again["cached"] is True and m.call_count == 1
    after = {r["career_slug"]: r["total_score"] for r in client.get("/api/recommendations").get_json()["data"]["recommendations"]}
    assert before == after


def test_ai_failure_falls_back_and_retry_works(app, client):
    app.config["AI_API_KEY"] = "test-key"
    client.post("/api/profile", GOOD_PROFILE)
    with mock.patch.object(ai_service, "_http", side_effect=ai_service.AIError("HTTP 500: boom")):
        g = client.post("/api/guidance/explain", {"career_slug": "data-analyst"}).get_json()["data"]["guidance"]
    assert g["source"] == "fallback" and "retry" in g["message"].lower()
    with mock.patch.object(ai_service, "_http", side_effect=_gemini_ok):
        g = client.post("/api/guidance/explain", {"career_slug": "data-analyst", "force": True}).get_json()["data"]["guidance"]
    assert g["source"] == "ai"


def test_ai_garbage_output_is_rejected_not_displayed(app, client):
    app.config["AI_API_KEY"] = "test-key"
    client.post("/api/profile", GOOD_PROFILE)
    bad = lambda *a, **k: {"candidates": [{"content": {"parts": [{"text": "sorry I cannot"}]}}]}
    with mock.patch.object(ai_service, "_http", side_effect=bad):
        g = client.post("/api/guidance/explain", {"career_slug": "data-analyst"}).get_json()["data"]["guidance"]
    assert g["source"] == "fallback"


def test_retired_gemini_model_is_auto_replaced(app, client):
    app.config.update(AI_API_KEY="test-key", AI_MODEL="gemini-1.5-flash")
    ai_service._discovered.clear()
    calls = []

    def fake(url, payload=None, headers=None, timeout=30, method="POST"):
        calls.append(url)
        if url.endswith("/models?pageSize=200"):
            return {"models": [{"name": "models/gemini-2.5-flash", "supportedGenerationMethods": ["generateContent"]},
                               {"name": "models/gemini-3.6-flash", "supportedGenerationMethods": ["generateContent"]},
                               {"name": "models/gemini-3.6-flash-lite", "supportedGenerationMethods": ["generateContent"]}]}
        return _gemini_ok(url)
    client.post("/api/profile", GOOD_PROFILE)
    with mock.patch.object(ai_service, "_http", side_effect=fake):
        g = client.post("/api/guidance/explain", {"career_slug": "data-analyst"}).get_json()["data"]["guidance"]
    assert g["source"] == "ai" and g["model"] == "gemini-3.6-flash" and not any("1.5" in c for c in calls)


def test_pathway_roadmap_progress_persist(app, client):
    client.post("/api/profile", GOOD_PROFILE)
    r = client.post("/api/progress", {"career_slug": "full-stack-developer"})
    assert r.status_code == 201
    road = r.get_json()["data"]["roadmap"]
    pid, first = road["progress_id"], road["stages"][0]["tasks"][0]["id"]
    assert client.get("/api/progress").get_json()["data"]["selected_career"] == "full-stack-developer"
    up = client.put(f"/api/progress/{pid}", {"task_id": first, "completed": True}).get_json()["data"]["progress"]
    assert up["completion_percentage"] > 0 and first in up["completed_tasks"]
    again = client.get("/api/roadmap").get_json()["data"]["roadmap"]  # "resume" - survives reload
    assert first in again["completed_tasks"] and again["completion_percentage"] == up["completion_percentage"]
    assert client.put(f"/api/progress/{pid}", {"task_id": "bogus", "completed": True}).status_code == 400
    client.put(f"/api/progress/{pid}", {"task_id": first, "completed": False})
    assert client.get("/api/progress").get_json()["data"]["overall_percentage"] == 0
    regen = client.post("/api/roadmap/regenerate", {}).get_json()["data"]["roadmap"]
    assert regen["stages"]


def test_progress_is_private_between_users(app):
    a, b = make_client(app, "a@x.com", "User Alpha"), make_client(app, "b@x.com", "User Beta")
    a.post("/api/profile", GOOD_PROFILE)
    pid = a.post("/api/progress", {"career_slug": "data-analyst"}).get_json()["data"]["roadmap"]["progress_id"]
    tid = a.get("/api/roadmap").get_json()["data"]["roadmap"]["stages"][0]["tasks"][0]["id"]
    assert b.put(f"/api/progress/{pid}", {"task_id": tid, "completed": True}).status_code == 404
    assert b.get("/api/progress").get_json()["data"]["items"] == []


def test_dashboard_empty_state_then_real_numbers(client):
    d = client.get("/api/dashboard").get_json()["data"]
    assert d["total_recommendations"] == 0 and d["top_match"] is None and d["selected_career"] is None
    client.post("/api/profile", GOOD_PROFILE); client.post("/api/recommendations")
    client.post("/api/progress", {"career_slug": "data-analyst"})
    d = client.get("/api/dashboard").get_json()["data"]
    assert d["total_recommendations"] >= 15 and d["top_match"]["score"] > 0 and d["selected_career"]["slug"] == "data-analyst"
    assert d["recent_views"][0]["slug"] == "data-analyst" and d["next_action"]["href"] == "/roadmap"
