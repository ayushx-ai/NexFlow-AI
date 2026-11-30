import os
import sys

os.environ["NEXFLOW_SKIP_APP"] = "1"
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest

from app import create_app


@pytest.fixture()
def app():
    return create_app({"TESTING": True, "USE_MONGOMOCK": True, "RATELIMIT_ENABLED": False, "AI_API_KEY": "", "AI_MODEL": "gemini-3.6-flash", "JWT_COOKIE_SECURE": False})


class Client:
    """Test client that automatically sends the CSRF header like the browser JS does."""
    def __init__(self, app):
        self.c = app.test_client()

    def _h(self):
        ck = self.c.get_cookie("csrf_access_token")
        return {"X-CSRF-TOKEN": ck.value} if ck else {}

    def get(self, url, **kw):
        return self.c.get(url, **kw)

    def post(self, url, json=None, **kw):
        return self.c.post(url, json=json, headers=self._h(), **kw)

    def put(self, url, json=None, **kw):
        return self.c.put(url, json=json, headers=self._h(), **kw)

    def delete(self, url, json=None, **kw):
        return self.c.delete(url, json=json, headers=self._h(), **kw)


def make_client(app, email="ayush@example.com", name="Ayush Pandey", pw="Passw0rd1"):
    cl = Client(app)
    r = cl.post("/api/auth/signup", {"full_name": name, "email": email, "password": pw, "confirm_password": pw})
    assert r.status_code == 201, r.get_json()
    return cl


@pytest.fixture()
def client(app):
    return make_client(app)


@pytest.fixture()
def anon(app):
    return Client(app)


GOOD_PROFILE = {
    "education": {"level": "Undergraduate", "degree": "BCA", "year": "3rd", "institution": "ITM GIDA"},
    "skills": ["Python", "SQL", "Git", "HTML", "CSS", "JavaScript"],
    "interests": ["Web Development", "Data Science"],
    "career_goals": {"preferred_domain": "Software Development", "short_term": "become a full stack developer", "long_term": "", "learning_preference": "Hands-on projects"},
}
