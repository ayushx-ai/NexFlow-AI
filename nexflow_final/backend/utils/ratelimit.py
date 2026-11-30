"""Tiny in-memory sliding-window rate limiter (per IP + endpoint).
Good enough for a single-instance deployment; swap for Redis if you scale out."""
import time
from collections import defaultdict, deque
from functools import wraps

from flask import current_app, request

from backend.utils.responses import fail

_hits = defaultdict(deque)


def rate_limit(limit=10, window=60):
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            if not current_app.config.get("RATELIMIT_ENABLED", True):
                return fn(*a, **kw)
            ip = (request.headers.get("X-Forwarded-For", request.remote_addr or "?")).split(",")[0].strip()
            key = (ip, request.endpoint)
            now = time.time()
            q = _hits[key]
            while q and now - q[0] > window:
                q.popleft()
            if len(q) >= limit:
                return fail("Too many requests. Please wait a minute and try again.", 429)
            q.append(now)
            return fn(*a, **kw)
        return wrapper
    return deco
