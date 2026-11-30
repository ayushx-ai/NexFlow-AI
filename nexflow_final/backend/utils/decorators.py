"""Auth decorators for API routes and HTML pages."""
from functools import wraps

from flask import g, redirect, request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request

from backend.models.user_model import get_user
from backend.utils.responses import fail


def auth_required(fn):
    """API routes: valid JWT cookie (+CSRF header on writes) and an existing user."""
    @wraps(fn)
    def wrapper(*a, **kw):
        verify_jwt_in_request()
        user = get_user(get_jwt_identity())
        if not user:
            return fail("Account not found. Please log in again.", 401)
        g.user = user
        g.user_id = str(user["_id"])
        return fn(*a, **kw)
    return wrapper


def page_login_required(fn):
    """HTML pages: redirect visitors without a valid session to /login."""
    @wraps(fn)
    def wrapper(*a, **kw):
        try:
            verify_jwt_in_request()
            user = get_user(get_jwt_identity())
        except Exception:
            user = None
        if not user:
            return redirect("/login?next=" + request.path)
        g.user = user
        g.user_id = str(user["_id"])
        return fn(*a, **kw)
    return wrapper
