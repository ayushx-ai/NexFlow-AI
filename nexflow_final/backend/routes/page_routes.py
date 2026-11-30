"""HTML pages. Public: landing, login, signup. Everything else needs a session."""
from flask import Blueprint, redirect, render_template
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from backend.models.user_model import get_user
from backend.utils.decorators import page_login_required

bp = Blueprint("pages", __name__)


def _logged_in():
    try:
        verify_jwt_in_request(optional=True)
        return bool(get_jwt_identity() and get_user(get_jwt_identity()))
    except Exception:
        return False


@bp.get("/")
def index():
    return render_template("index.html", logged_in=_logged_in())


@bp.get("/login")
def login():
    return redirect("/dashboard") if _logged_in() else render_template("login.html")


@bp.get("/signup")
def signup():
    return redirect("/dashboard") if _logged_in() else render_template("signup.html")


def _app_page(path, template, active):
    @page_login_required
    def view():
        return render_template(template, active=active)
    view.__name__ = "page_" + active
    bp.add_url_rule(path, view_func=view)


for _p, _t, _a in [("/dashboard", "dashboard.html", "dashboard"), ("/profile", "profile.html", "profile"),
                   ("/recommendations", "recommendations.html", "recommendations"), ("/guidance", "guidance.html", "guidance"),
                   ("/roadmap", "roadmap.html", "roadmap"), ("/progress", "progress.html", "progress"),
                   ("/settings", "settings.html", "settings")]:
    _app_page(_p, _t, _a)
