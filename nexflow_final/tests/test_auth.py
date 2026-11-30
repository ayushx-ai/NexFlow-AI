from tests.conftest import Client, make_client


def test_signup_login_logout_flow(app):
    cl = make_client(app)
    me = cl.get("/api/auth/me").get_json()
    assert me["success"] and me["data"]["user"]["email"] == "ayush@example.com"
    assert cl.post("/api/auth/logout").status_code == 200
    assert cl.get("/api/auth/me").status_code == 401
    r = cl.post("/api/auth/login", {"email": "ayush@example.com", "password": "Passw0rd1"})
    assert r.status_code == 200 and cl.get("/api/auth/me").status_code == 200


def test_wrong_credentials_rejected(app, client):
    a = Client(app)
    assert a.post("/api/auth/login", {"email": "ayush@example.com", "password": "nope12345"}).status_code == 401
    assert a.post("/api/auth/login", {"email": "ghost@example.com", "password": "Passw0rd1"}).status_code == 401


def test_duplicate_email_and_validation(app, client):
    a = Client(app)
    base = {"full_name": "Other Person", "email": "ayush@example.com", "password": "Passw0rd1", "confirm_password": "Passw0rd1"}
    assert a.post("/api/auth/signup", base).status_code == 409
    assert a.post("/api/auth/signup", {**base, "email": "bad-email"}).status_code == 400
    assert a.post("/api/auth/signup", {**base, "email": "x@y.com", "password": "short", "confirm_password": "short"}).status_code == 400
    assert a.post("/api/auth/signup", {**base, "email": "x@y.com", "password": "onlyletters", "confirm_password": "onlyletters"}).status_code == 400
    assert a.post("/api/auth/signup", {**base, "email": "x@y.com", "confirm_password": "Different1"}).status_code == 400
    assert a.post("/api/auth/signup", {**base, "email": "x@y.com", "full_name": "A"}).status_code == 400


def test_passwords_are_hashed_not_plain(app, client):
    from database.connection import get_db
    with app.app_context():
        u = get_db().users.find_one({"email": "ayush@example.com"})
    assert u["password_hash"] != "Passw0rd1" and len(u["password_hash"]) > 40 and not u["password_hash"] == __import__("hashlib").sha256(b"Passw0rd1").hexdigest()


def test_legacy_sha256_account_can_login_and_is_upgraded(app):
    import hashlib
    from database.connection import get_db
    with app.app_context():
        get_db().users.insert_one({"_id": "old@example.com", "name": "Old User", "email": "old@example.com",
                                   "password_hash": hashlib.sha256(b"oldpass123").hexdigest()})
    a = Client(app)
    assert a.post("/api/auth/login", {"email": "old@example.com", "password": "oldpass123"}).status_code == 200
    assert a.get("/api/auth/me").status_code == 200
    with app.app_context():
        assert not len(get_db().users.find_one({"email": "old@example.com"})["password_hash"]) == 64


def test_protected_api_and_pages_reject_anonymous(app):
    a = Client(app)
    for url in ["/api/profile", "/api/recommendations", "/api/progress", "/api/dashboard", "/api/roadmap", "/api/auth/me"]:
        assert a.get(url).status_code == 401, url
    for url in ["/dashboard", "/profile", "/recommendations", "/guidance", "/roadmap", "/progress", "/settings"]:
        r = a.get(url)
        assert r.status_code == 302 and "/login" in r.headers["Location"], url


def test_csrf_required_on_writes(app, client):
    r = client.c.post("/api/profile", json={"skills": ["Python"]})  # no CSRF header
    assert r.status_code == 401
    assert client.post("/api/profile", {"skills": ["Python"]}).status_code == 200


def test_change_password_and_delete_account(app, client):
    assert client.post("/api/auth/change-password", {"current_password": "wrong", "new_password": "NewPass123"}).status_code == 403
    assert client.post("/api/auth/change-password", {"current_password": "Passw0rd1", "new_password": "NewPass123"}).status_code == 200
    a = Client(app)
    assert a.post("/api/auth/login", {"email": "ayush@example.com", "password": "NewPass123"}).status_code == 200
    assert client.delete("/api/auth/me", {"password": "bad"}).status_code == 403
    assert client.delete("/api/auth/me", {"password": "NewPass123"}).status_code == 200
    assert Client(app).post("/api/auth/login", {"email": "ayush@example.com", "password": "NewPass123"}).status_code == 401
