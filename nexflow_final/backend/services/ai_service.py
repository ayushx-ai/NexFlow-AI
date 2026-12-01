"""AI explanation layer.

The rule-based engine decides scores and ranking. This module only *explains*
them. It never changes a score. If the provider is not configured or the call
fails, a structured rule-based fallback is returned and clearly labelled
(`source: "fallback"`) - the app never pretends an AI answer was generated.

Providers (AI_PROVIDER): gemini (default), openai (any OpenAI-compatible API via
AI_BASE_URL), anthropic. Only the standard library is used for HTTP.
"""
import json
import logging
import re
import time
import urllib.error
import urllib.request

log = logging.getLogger("nexflow.ai")

GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"
OPENAI_BASE = "https://api.openai.com/v1"
ANTHROPIC_BASE = "https://api.anthropic.com/v1"
DEFAULT_MODELS = {"openai": "gpt-4o-mini", "anthropic": "claude-haiku-4-5"}
RETIRED_GEMINI = re.compile(r"^gemini-(1\.\d|2\.0)")  # shut down by Google; auto-replaced

_discovered = {}  # cache: api-key-hash -> model name

FIELDS = ("career_explanation", "strengths", "skill_gaps", "recommended_skills", "learning_steps", "project_suggestions", "roadmap_summary")
LIST_FIELDS = ("strengths", "skill_gaps", "recommended_skills", "learning_steps", "project_suggestions")


class AIError(Exception):
    pass


# ----------------------------------------------------------------- helpers
def _clean(s, n=600):
    return re.sub(r"[<>]", "", str(s or "")).strip()[:n]


def _http(url, payload=None, headers=None, timeout=30, method="POST"):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode()[:300]
        except Exception:
            pass
        raise AIError(f"HTTP {e.code}: {body}") from e
    except Exception as e:  # timeouts, DNS, bad JSON...
        raise AIError(str(e)) from e


def explain_error(text):
    """Map a raw provider error to a short, safe, human reason (never echoes keys or response bodies)."""
    t = (text or "").lower()
    if "api key not valid" in t or "api_key_invalid" in t or "invalid api key" in t or "incorrect api key" in t or "http 401" in t:
        return "key_invalid", "The API key was rejected as invalid or expired. Create a new key and update AI_API_KEY."
    if "http 403" in t or "permission" in t or "not enabled" in t:
        return "key_forbidden", "The API key is not allowed to use this AI service. Create a new key in Google AI Studio."
    if "high demand" in t or "unavailable" in t or "http 503" in t:
        return "busy", "Google's AI model is under heavy demand right now (temporary). Please retry in a minute."
    if "http 429" in t or "quota" in t or "rate limit" in t or "resource_exhausted" in t:
        return "quota", "AI usage limit reached for now. Wait a minute and retry."
    if "http 404" in t or "not found" in t or "no gemini model" in t or "no longer available" in t:
        return "model", "No usable AI model was found for this key."
    if "timed out" in t or "timeout" in t:
        return "timeout", "The AI service took too long to answer."
    if "http 5" in t:
        return "provider", "The AI provider is having problems right now."
    if "did not return json" in t or "invalid json" in t or "missing explanation" in t or "unexpected" in t:
        return "format", "The AI answer was not in the expected format."
    return "network", "The AI service could not be reached."


def is_configured(cfg):
    return bool(cfg.get("AI_API_KEY"))


def provider_name(cfg):
    p = cfg.get("AI_PROVIDER", "gemini")
    if p in ("google", "gemini", "google_genai", "google-genai", "google_ai_studio"):
        return "gemini"
    if p in ("openai", "openai-compatible", "openai_compatible"):
        return "openai"
    if p in ("anthropic", "claude"):
        return "anthropic"
    return "gemini"


# ----------------------------------------------------------------- prompt
def build_prompt(profile, career, rec):
    facts = {
        "student": {
            "education": profile["education"], "skills": profile["skills"], "interests": profile["interests"],
            "goals": profile["career_goals"],
        },
        "career": {"title": career["title"], "description": career["description"], "required_skills": career["required_skills"],
                   "tools": career.get("tools", []), "project_ideas": career.get("project_ideas", [])},
        "rule_based_result": {
            "rank": rec["rank"], "total_score": rec["total_score"], "category_scores": rec["category_scores"],
            "matched_skills": rec["matched_skills"], "missing_skills": rec["missing_skills"],
            "matched_interests": rec["matched_interests"], "factors": rec["factors"],
        },
    }
    return (
        "You are a friendly, honest career counsellor for a college student. "
        "A rule-based engine has ALREADY scored and ranked careers. Explain its result; "
        "do NOT change, recompute or invent any score or rank, and do not promise jobs or salaries.\n"
        "Respond with ONE JSON object only (no markdown, no code fences) with exactly these keys:\n"
        '{"career_explanation": string (3-4 simple sentences: why this career fits, using the facts), '
        '"strengths": [string] (profile skills/interests that support it), '
        '"skill_gaps": [string] (use the missing_skills given), '
        '"recommended_skills": [string] (what to learn next, in order), '
        '"learning_steps": [string] (4-6 concrete steps), '
        '"project_suggestions": [string] (3 practical projects), '
        '"roadmap_summary": string (2-3 sentences on how to move toward this career)}\n'
        "Keep each list item under 25 words. Use plain, encouraging language.\n\nFACTS:\n" + json.dumps(facts, ensure_ascii=False)
    )


def parse_and_validate(text):
    text = (text or "").strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise AIError("AI did not return JSON")
    try:
        raw = json.loads(text[start:end + 1])
    except json.JSONDecodeError as e:
        raise AIError("AI returned invalid JSON") from e
    out = {}
    for f in FIELDS:
        v = raw.get(f)
        if f in LIST_FIELDS:
            out[f] = [_clean(x, 220) for x in v if str(x).strip()][:8] if isinstance(v, list) else []
        else:
            out[f] = _clean(v, 900)
    if not out["career_explanation"]:
        raise AIError("AI response missing explanation")
    return out


# ----------------------------------------------------------------- providers
RETRYABLE = ("http 503", "http 429", "http 500", "http 502", "http 504", "unavailable", "high demand", "timed out", "timeout", "resource_exhausted")


def _gemini_models(cfg, base, timeout=10):
    """Models this key can use, best first: newest Flash, then newest Flash-Lite (extra fallbacks)."""
    data = _http(f"{base}/models?pageSize=200", headers={"x-goog-api-key": cfg["AI_API_KEY"]}, method="GET", timeout=timeout)
    found = []
    for m in data.get("models", []):
        name = m.get("name", "").replace("models/", "")
        if "generateContent" not in m.get("supportedGenerationMethods", []):
            continue
        match = re.fullmatch(r"gemini-(\d+(?:\.\d+)?)-flash(-lite)?", name)
        if match:
            found.append((bool(match.group(2)), -float(match.group(1)), name))
    found.sort()
    return [n for _, _, n in found]


def _call_gemini(cfg, prompt):
    """Try the configured/cached model first; on 'model busy' (503/429) or 'model gone' (404) move to the next
    available model. Total time is capped below the web server's 30 s worker limit."""
    base = (cfg.get("AI_BASE_URL") or GEMINI_BASE).rstrip("/")
    key = cfg["AI_API_KEY"]
    configured = cfg.get("AI_MODEL", "").strip()
    cached = _discovered.get(key[-8:])
    order = [m for m in (configured if configured and not RETIRED_GEMINI.match(configured) else None, cached) if m]
    order = list(dict.fromkeys(order))
    deadline = time.monotonic() + cfg.get("AI_BUDGET", 22)
    discovered, last, i = False, None, 0
    while True:
        if i >= len(order):
            if discovered:
                raise last or AIError("No Gemini model available for this API key")
            discovered = True  # ask Google which models exist right now
            for m in _gemini_models(cfg, base, max(3, min(10, deadline - time.monotonic()))):
                if m not in order:
                    order.append(m)
            order = order[:6]
            if i >= len(order):
                raise last or AIError("No Gemini model available for this API key")
        model = order[i]
        i += 1
        remaining = deadline - time.monotonic()
        if remaining < 4:
            raise last or AIError("The AI request timed out")
        try:
            data = _http(f"{base}/models/{model}:generateContent",
                         {"contents": [{"parts": [{"text": prompt}]}],
                          "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4}},
                         {"x-goog-api-key": key}, min(cfg.get("AI_TIMEOUT", 30), remaining))
            parts = data["candidates"][0]["content"]["parts"]
            _discovered[key[-8:]] = model
            return "".join(p.get("text", "") for p in parts), model
        except AIError as e:
            last = e
            low = str(e).lower()
            gone = any(c in low for c in ("http 404", "not found", "no longer available")) or ("http 400" in low and "api key" not in low)
            if not (gone or any(c in low for c in RETRYABLE)):
                raise
            log.info("Gemini model %s skipped (%s); trying next", model, str(e)[:60].replace("\n", " "))
        except (KeyError, IndexError, TypeError) as e:
            raise AIError("Unexpected Gemini response format") from e


def _call_openai(cfg, prompt):
    base = (cfg.get("AI_BASE_URL") or OPENAI_BASE).rstrip("/")
    model = cfg.get("AI_MODEL") or DEFAULT_MODELS["openai"]
    data = _http(f"{base}/chat/completions",
                 {"model": model, "temperature": 0.4, "response_format": {"type": "json_object"},
                  "messages": [{"role": "user", "content": prompt}]},
                 {"Authorization": "Bearer " + cfg["AI_API_KEY"]}, cfg.get("AI_TIMEOUT", 30))
    try:
        return data["choices"][0]["message"]["content"], model
    except (KeyError, IndexError) as e:
        raise AIError("Unexpected OpenAI response format") from e


def _call_anthropic(cfg, prompt):
    base = (cfg.get("AI_BASE_URL") or ANTHROPIC_BASE).rstrip("/")
    model = cfg.get("AI_MODEL") or DEFAULT_MODELS["anthropic"]
    data = _http(f"{base}/messages",
                 {"model": model, "max_tokens": 1500, "messages": [{"role": "user", "content": prompt}]},
                 {"x-api-key": cfg["AI_API_KEY"], "anthropic-version": "2023-06-01"}, cfg.get("AI_TIMEOUT", 30))
    try:
        return "".join(b.get("text", "") for b in data["content"] if b.get("type") == "text"), model
    except (KeyError, TypeError) as e:
        raise AIError("Unexpected Anthropic response format") from e


_CALLERS = {"gemini": _call_gemini, "openai": _call_openai, "anthropic": _call_anthropic}


# ----------------------------------------------------------------- fallback
def fallback_guidance(profile, career, rec):
    """Structured, rule-based explanation built only from the engine's facts."""
    sk = rec["matched_skills"]
    gaps = rec["missing_skills"]
    parts = [f"{career['title']} is ranked #{rec['rank']} for you with a suitability score of {rec['total_score']:g}/100."]
    parts.extend(rec["factors"][:3])
    if gaps:
        parts.append(f"The main things to work on are: {', '.join(gaps[:3])}.")
    steps = [f"Learn {g}" for g in gaps[:3]] + career.get("next_steps", [])[:3]
    return {
        "career_explanation": " ".join(parts),
        "strengths": ([f"You already know {s}" for s in sk[:4]] + [f"Interest in {i}" for i in rec["matched_interests"][:2]]) or ["Add skills and interests to your profile to see your strengths here."],
        "skill_gaps": gaps[:6],
        "recommended_skills": gaps[:5] or career["required_skills"][:3],
        "learning_steps": steps[:6],
        "project_suggestions": career.get("project_ideas", [])[:3],
        "roadmap_summary": f"Start with the skill gaps above, build {career.get('project_ideas', ['a project'])[0]}, then publish your work and prepare for interviews.",
    }


# ----------------------------------------------------------------- public API
def generate_guidance(cfg, profile, career, rec):
    """Returns {source: 'ai'|'fallback', provider, model, message, data}."""
    prov = provider_name(cfg)
    if not is_configured(cfg):
        return {"source": "fallback", "provider": prov, "model": None, "data": fallback_guidance(profile, career, rec),
                "message": "AI is not configured (no AI_API_KEY). Showing a rule-based explanation instead."}
    try:
        text, model = _CALLERS[prov](cfg, build_prompt(profile, career, rec))
        return {"source": "ai", "provider": prov, "model": model, "data": parse_and_validate(text), "message": None}
    except AIError as exc:
        code, reason = explain_error(str(exc))
        log.warning("AI call failed (%s, %s): %s", prov, code, str(exc)[:200])
        return {"source": "fallback", "provider": prov, "model": None, "error_code": code, "data": fallback_guidance(profile, career, rec),
                "message": f"AI is unavailable right now: {reason} This is a rule-based explanation. You can retry."}
    except Exception as exc:  # never crash the request
        log.exception("Unexpected AI error: %s", exc)
        return {"source": "fallback", "provider": prov, "model": None, "data": fallback_guidance(profile, career, rec),
                "message": "Something went wrong with the AI service. Showing a rule-based explanation. You can retry."}
