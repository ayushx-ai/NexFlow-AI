"""Input validation and sanitising helpers."""
import re

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
CTRL_RE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f<>]")
EDU_LEVELS = ["High School", "Diploma", "Undergraduate", "Postgraduate", "PhD"]
LEVEL_RANK = {l.lower(): i for i, l in enumerate(EDU_LEVELS)}


def clean_text(value, max_len=200):
    if value is None:
        return ""
    return CTRL_RE.sub("", str(value)).strip()[:max_len]


def clean_list(values, max_items=40, max_len=60):
    """Unique, trimmed, case-insensitively de-duplicated list of short strings."""
    out, seen = [], set()
    if not isinstance(values, (list, tuple)):
        return out
    for v in values:
        s = clean_text(v, max_len)
        if s and s.lower() not in seen:
            seen.add(s.lower())
            out.append(s)
        if len(out) >= max_items:
            break
    return out


def validate_email(email):
    email = clean_text(email, 254).lower()
    if not EMAIL_RE.match(email):
        return None, "Please enter a valid email address."
    return email, None


def validate_password(password):
    if not isinstance(password, str) or len(password) < 8:
        return "Password must be at least 8 characters long."
    if len(password) > 128:
        return "Password is too long (max 128 characters)."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return "Password must contain at least one letter and one number."
    return None


def validate_name(name):
    name = clean_text(name, 80)
    if len(name) < 2:
        return None, "Please enter your full name (at least 2 characters)."
    return name, None
