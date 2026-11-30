# NexFlow AI - Navigate Your Next

AI-powered career pathway and decision-support system for students.
**Flow:** Profile -> Score -> Rank -> AI Explain -> Guide

## Features
- Signup / login / logout with JWT in HttpOnly cookies (+ CSRF protection), hashed passwords
- Student profile (education, skills, interests, goals) with completion %
- **Rule-based career matcher** (15 careers): Skills 40% + Interests 25% + Education 15% + Goals 20%, scored 0-100
- **AI explanations** (Gemini / OpenAI-compatible / Anthropic). AI explains, it never changes scores. Clear fallback if AI is unavailable
- Personalised learning roadmap, task tick-off, progress tracking saved in MongoDB
- Dashboard with charts, light + dark theme (saved, no flash), fully responsive

## Tech stack
HTML5, CSS3, Vanilla JS - Python Flask - MongoDB (PyMongo) - JWT - REST API.

## Folder structure
```
app.py  config.py  requirements.txt  render.yaml  .env.example
backend/  routes/ services/ models/ utils/
database/ connection.py (PyMongo + indexes)  seed_data.py (15 careers, auto-seeded)
templates/  static/ (css, js, images/logo)  tests/
```

## Run locally
1. Install Python 3.12 and MongoDB (or create a free MongoDB Atlas cluster).
2. In the project folder:
   ```
   python -m venv venv
   venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
   pip install -r requirements.txt
   copy .env.example .env         # Mac/Linux: cp .env.example .env
   ```
3. Edit `.env` (SECRET_KEY, JWT_SECRET_KEY, MONGODB_URI, optional AI_API_KEY). Keep `JWT_COOKIE_SECURE=False` locally.
4. `python app.py` and open http://localhost:5000  (careers are seeded automatically)

## Environment variables
| Name | Meaning |
|---|---|
| SECRET_KEY, JWT_SECRET_KEY | long random strings |
| MONGODB_URI, MONGODB_DB | connection string / database name (default nexflow_ai) |
| AI_PROVIDER | gemini (default), openai, anthropic |
| AI_API_KEY | provider key (never commit it) |
| AI_MODEL | optional; retired Gemini models (e.g. gemini-1.5-flash) are auto-replaced with the newest Flash model |
| AI_BASE_URL | only for OpenAI-compatible servers |
| JWT_COOKIE_SECURE | True on HTTPS (Render), False locally |

## Deploy on Render
Build: `pip install -r requirements.txt`  Start: `gunicorn app:application --bind 0.0.0.0:$PORT`
Set PYTHON_VERSION=3.12.8 and the variables above. In MongoDB Atlas allow network access 0.0.0.0/0.

## Tests
```
pip install -r requirements-dev.txt
python -m pytest -q
```
30 tests: auth, CSRF, profile privacy, scoring maths and ranking, AI success/failure/fallback, roadmap/progress persistence, per-user data isolation (in-memory Mongo, no real DB needed).

## Troubleshooting
- "Database is unavailable": check MONGODB_URI, Atlas user/password and Network Access.
- Login loops on HTTPS: set JWT_COOKIE_SECURE=True (locally keep False).
- "Rule-based explanation (not AI)": AI_API_KEY missing/invalid or provider unreachable; press Retry AI.
- Special characters in the Mongo password: URL-encode them (@ becomes %40).
