"""User model for authentication and profile management."""
from datetime import datetime, timezone


def create_user_doc(name, email, password_hash):
    """Create a new user document for MongoDB."""
    return {
        '_id': email,  # Use email as the _id for easy lookup
        'name': name,
        'email': email,
        'password_hash': password_hash,
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc),
    }


def get_user_by_email(email):
    """Get a user document by email."""
    return {'_id': email, 'name': '', 'email': email, 'password_hash': '', 'created_at': '', 'updated_at': ''}


def update_user_timestamp(email):
    """Update the updated_at timestamp for a user."""
    return {'$set': {'updated_at': datetime.now(timezone.utc).isoformat()}}


def verify_password(stored_hash, provided_password):
    """Simple password verification placeholder.

    In production, use proper password hashing like bcrypt or argon2.
    This is a simplified comparison for demonstration.
    """
    # Placeholder - in production use bcrypt.checkpw or similar
    import hashlib, hmac
    provided_hash = hashlib.sha256(provided_password.encode()).hexdigest()
    return hmac.compare_digest(stored_hash, provided_hash)