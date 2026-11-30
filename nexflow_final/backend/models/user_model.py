"""User documents + password hashing.

Passwords use Werkzeug (scrypt/pbkdf2 with salt). Accounts created by the
earlier prototype stored a bare SHA-256 hex digest; those still log in once and
are transparently upgraded to the new hash.
"""
import hashlib
import hmac
import re
from datetime import datetime, timezone

from bson import ObjectId
from werkzeug.security import check_password_hash, generate_password_hash

from database.connection import get_db

_LEGACY = re.compile(r"^[0-9a-f]{64}$")


def now():
    return datetime.now(timezone.utc)


def hash_password(password):
    return generate_password_hash(password)


def verify_password(stored_hash, password):
    """Returns (is_valid, needs_upgrade)."""
    if not stored_hash:
        return False, False
    if _LEGACY.match(stored_hash):
        digest = hashlib.sha256(password.encode()).hexdigest()
        ok = hmac.compare_digest(stored_hash, digest)
        return ok, ok
    return check_password_hash(stored_hash, password), False


def get_user(identity):
    if not identity:
        return None
    db = get_db()
    try:
        user = db.users.find_one({"_id": ObjectId(str(identity))})
        if user:
            return user
    except Exception:
        pass
    return db.users.find_one({"_id": str(identity)})  # legacy users used the email as _id


def get_user_by_email(email):
    return get_db().users.find_one({"email": email})


def create_user(name, email, password):
    doc = {"name": name, "email": email, "password_hash": hash_password(password), "created_at": now(), "updated_at": now()}
    res = get_db().users.insert_one(doc)
    doc["_id"] = res.inserted_id
    return doc


def public_user(user):
    return {"id": str(user["_id"]), "name": user.get("name", ""), "email": user.get("email", ""),
            "created_at": user["created_at"].isoformat() if hasattr(user.get("created_at"), "isoformat") else user.get("created_at")}
