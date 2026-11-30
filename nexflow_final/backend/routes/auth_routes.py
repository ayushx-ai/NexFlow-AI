"""Authentication: signup, login, logout, current user, account settings."""
from flask import Blueprint, g, request
from flask_jwt_extended import create_access_token, set_access_cookies, unset_jwt_cookies
from pymongo.errors import DuplicateKeyError

from backend.models import user_model
from backend.models.profile_model import empty_profile
from backend.utils.decorators import auth_required
from backend.utils.ratelimit import rate_limit
from backend.utils.responses import fail, ok
from backend.utils.validators import validate_email, validate_name, validate_password
from database.connection import ensure_ready, get_db

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _session_response(user, status=200, message=None):
    resp, code = ok({"user": user_model.public_user(user)}, status, message)
    set_access_cookies(resp, create_access_token(identity=str(user["_id"])))
    return resp, code


@bp.post("/signup")
@rate_limit(10, 60)
def signup():
    if not ensure_ready():
        return fail("Database is unavailable right now. Please try again shortly.", 503)
    d = request.get_json(silent=True) or {}
    name, err = validate_name(d.get("full_name") or d.get("name"))
    if err:
        return fail(err)
    email, err = validate_email(d.get("email"))
    if err:
        return fail(err)
    pw = d.get("password") or ""
    err = validate_password(pw)
    if err:
        return fail(err)
    if pw != (d.get("confirm_password") if d.get("confirm_password") is not None else pw):
        return fail("Passwords do not match.")
    if user_model.get_user_by_email(email):
        return fail("An account with this email already exists. Please log in.", 409)
    try:
        user = user_model.create_user(name, email, pw)
    except DuplicateKeyError:
        return fail("An account with this email already exists. Please log in.", 409)
    get_db().profiles.update_one({"user_id": str(user["_id"])}, {"$setOnInsert": {k: v for k, v in empty_profile(str(user["_id"])).items() if k != "user_id"}}, upsert=True)
    return _session_response(user, 201, "Account created successfully.")


@bp.post("/login")
@rate_limit(15, 60)
def login():
    if not ensure_ready():
        return fail("Database is unavailable right now. Please try again shortly.", 503)
    d = request.get_json(silent=True) or {}
    email, _ = validate_email(d.get("email"))
    pw = d.get("password") or ""
    user = user_model.get_user_by_email(email) if email else None
    valid, upgrade = user_model.verify_password(user.get("password_hash") if user else None, pw) if user else (False, False)
    if not valid:
        return fail("Incorrect email or password.", 401)
    if upgrade:  # legacy SHA-256 account -> modern salted hash
        get_db().users.update_one({"_id": user["_id"]}, {"$set": {"password_hash": user_model.hash_password(pw)}})
    return _session_response(user, 200, "Login successful.")


@bp.post("/logout")
def logout():
    resp, code = ok(message="Logged out.")
    unset_jwt_cookies(resp)
    return resp, code


@bp.get("/me")
@auth_required
def me():
    return ok({"user": user_model.public_user(g.user)})


@bp.put("/me")
@auth_required
def update_me():
    name, err = validate_name((request.get_json(silent=True) or {}).get("name"))
    if err:
        return fail(err)
    get_db().users.update_one({"_id": g.user["_id"]}, {"$set": {"name": name, "updated_at": user_model.now()}})
    return ok({"user": user_model.public_user(user_model.get_user(g.user_id))}, message="Name updated.")


@bp.post("/change-password")
@auth_required
@rate_limit(10, 60)
def change_password():
    d = request.get_json(silent=True) or {}
    valid, _ = user_model.verify_password(g.user.get("password_hash"), d.get("current_password") or "")
    if not valid:
        return fail("Current password is incorrect.", 403)
    err = validate_password(d.get("new_password") or "")
    if err:
        return fail(err)
    get_db().users.update_one({"_id": g.user["_id"]}, {"$set": {"password_hash": user_model.hash_password(d["new_password"]), "updated_at": user_model.now()}})
    return ok(message="Password changed.")


@bp.delete("/me")
@auth_required
def delete_account():
    d = request.get_json(silent=True) or {}
    valid, _ = user_model.verify_password(g.user.get("password_hash"), d.get("password") or "")
    if not valid:
        return fail("Password is incorrect.", 403)
    db, uid = get_db(), g.user_id
    for coll in ("profiles", "recommendations", "roadmaps", "progress"):
        db[coll].delete_many({"user_id": uid})
    db.users.delete_one({"_id": g.user["_id"]})
    resp, code = ok(message="Account deleted.")
    unset_jwt_cookies(resp)
    return resp, code
