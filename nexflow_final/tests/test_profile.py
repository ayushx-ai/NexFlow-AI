from tests.conftest import GOOD_PROFILE, make_client


def test_profile_create_edit_persist(client):
    r = client.post("/api/profile", GOOD_PROFILE)
    assert r.status_code == 200
    d = client.get("/api/profile").get_json()["data"]
    assert d["profile"]["skills"][:2] == ["Python", "SQL"]
    assert d["profile"]["education"]["degree"] == "BCA"
    assert d["completion"] >= 90
    client.put("/api/profile", {"skills": ["Python", "python", " Java ", ""]})
    assert client.get("/api/profile").get_json()["data"]["profile"]["skills"] == ["Python", "Java"]  # de-duplicated + trimmed


def test_profile_validation_and_sanitising(client):
    assert client.post("/api/profile", {"education": {"level": "Wizard"}}).status_code == 400
    assert client.post("/api/profile", {}).status_code == 400
    client.post("/api/profile", {"career_goals": {"short_term": "<script>alert(1)</script>become dev"}})
    goal = client.get("/api/profile").get_json()["data"]["profile"]["career_goals"]["short_term"]
    assert "<" not in goal and ">" not in goal


def test_each_user_sees_only_their_own_profile(app):
    a = make_client(app, "a@example.com", "User Alpha")
    b = make_client(app, "b@example.com", "User Beta")
    a.post("/api/profile", {"skills": ["Python"], "interests": ["Cybersecurity"]})
    assert b.get("/api/profile").get_json()["data"]["profile"]["skills"] == []
    assert a.get("/api/profile").get_json()["data"]["profile"]["skills"] == ["Python"]
