<div align="center">

<img width="1672" height="941" alt="NexFlow-AI Dino Tech Emblem" src="https://github.com/user-attachments/assets/d2ddc6c9-b11c-42b8-9648-5dcdd191f651" />

# NexFlow AI 🧭
### Navigate Your Next

**An AI-powered career pathway and decision-support system for students.**

🔗 **Live Application:** https://nexflow-ai-6yu1.onrender.com

![Status](https://img.shields.io/badge/status-live-2EA44F)
![Access](https://img.shields.io/badge/repository-private-BF1D2D)
![License](https://img.shields.io/badge/license-all%20rights%20reserved-0B0B0B)

</div>

---

> 🔒 **Private Project.** This repository and its source code are proprietary and are not open source. See the [Copyright](#-copyright--usage) section.

---

## 📖 Overview

NexFlow AI helps students decide which career path suits them. Instead of generic advice, it studies the student's own **skills, interests, education and goals**, scores career pathways with a transparent rule-based engine, and uses AI to explain the result in simple language.

Core workflow:

> **Profile → Score → Rank → AI Explain → Guide**

---

## 🎯 Problem Statement

- Students face too many career options and do not know which one fits them.
- Generic career advice ignores each student's individual profile.
- Students often do not know which skills they are missing or what to learn next.

## 💡 Our Solution

NexFlow AI provides:

1. **Personalised matching** using the student's actual profile
2. **Explainable ranking** with a visible score breakdown
3. **AI-generated explanations** of why a career fits and what is missing
4. **Practical roadmaps** with projects, milestones and progress tracking

---

## ✨ Key Features

| | Feature | Description |
|---|---|---|
| 🔐 | Authentication | JWT in HttpOnly cookies, CSRF protection, salted password hashing |
| 👤 | Student Profile | Education, skills, interests, goals and profile completion percentage |
| 🎯 | Career Matcher | Rule-based scoring of 15 career pathways on a 0 to 100 scale |
| 🏆 | Career Ranking | Best matches first, with category-wise score breakdown |
| 🤖 | AI Guidance | Explanations, skill gaps, learning steps and project ideas |
| 🗺️ | Learning Roadmap | Personalised stages built from the student's own skill gaps |
| ✅ | Progress Tracking | Tick off steps, save progress and resume anytime |
| 📊 | Dashboard | Match comparison, skill breakdown and roadmap completion |
| 🌗 | Light and Dark Theme | Saved preference, no flash on page load |
| 📱 | Responsive Design | Works on desktop, tablet and mobile |

---

## 🧮 Scoring Model

Each career receives four category scores (0 to 100). The final suitability score is a weighted total:

| Category | Weight | Basis |
|---|---|---|
| 🛠️ Skills Match | **40%** | Share of the career's required skills the student already has |
| 💡 Interest Alignment | **25%** | Overlap between student interests and the career field |
| 🎓 Education Relevance | **15%** | Degree and education level fit |
| 🚀 Goal / Preference Fit | **20%** | Preferred domain and written goals |

```
Total = (Skills × 0.40) + (Interests × 0.25) + (Education × 0.15) + (Goals × 0.20)
```

**Design principles**

- The **rules decide** the score and ranking. The **AI only explains** them and never changes any number.
- If profile data is missing, that category scores 0 and the app shows a **confidence level** (low, medium, high) instead of pretending to be precise.
- If the AI service is unavailable, a clearly labelled **rule-based explanation** is shown, and the user can retry.

---

## 🧰 Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Backend | Python, Flask (modular Blueprints) |
| Database | MongoDB, PyMongo |
| Authentication | JWT (HttpOnly cookies + CSRF) |
| AI Layer | Rule-based engine + AI API (Gemini, OpenAI-compatible or Anthropic) |
| Communication | REST API (JSON) |
| Hosting | Render (application), MongoDB Atlas (database) |
| Version Control | Git, GitHub |

---

## 🏗️ System Architecture

```
┌──────────────┐    REST (JSON)    ┌─────────────────────────────┐
│   Browser    │ ────────────────▶ │        Flask Backend        │
│ HTML/CSS/JS  │ ◀──────────────── │  Routes → Services → Models │
└──────────────┘                   └──────┬───────────────┬──────┘
                                          │               │
                              ┌───────────▼───┐   ┌───────▼────────┐
                              │ MongoDB Atlas │   │   AI Provider  │
                              │ users, profiles│  │ explanations   │
                              │ careers, recs  │  │ (with fallback)│
                              │ roadmaps, prog │  └────────────────┘
                              └───────────────┘
```

**Request flow:** the profile is stored in MongoDB, the recommendation engine scores and ranks careers, the AI service explains the result, and the roadmap service turns skill gaps into learning stages.

---

## 🧩 Modules

| Module | Purpose |
|---|---|
| 🔐 Auth | Signup, login, logout, session handling, account settings |
| 👤 Profile | Create, edit and store the student profile |
| 💼 Career Database | 15 structured career pathways, seeded automatically |
| 🎯 Recommendation Engine | Weighted scoring and ranking |
| 🤖 AI Service | Provider abstraction, structured JSON output, validation and fallback |
| 🗺️ Roadmap Service | Personalised stages, topics, projects and milestones |
| 📈 Progress Service | Completion tracking per user and pathway |
| 📊 Dashboard | Aggregated overview from live database data |

---

## 💼 Career Pathways Covered

Software Developer · Frontend Developer · Backend Developer · Full Stack Developer · Data Analyst · Data Scientist · AI/ML Engineer · Cybersecurity Analyst · Cloud Engineer · Database Administrator · UI/UX Designer · Business Analyst · Mobile App Developer · DevOps Engineer · Network Engineer

---

## 📁 Project Structure

```
NexFlow-AI/
├── app.py                  # Flask app factory (entry point: app:application)
├── config.py               # Environment-based configuration
├── requirements.txt
├── render.yaml
├── backend/
│   ├── routes/             # auth, profile, career, recommendation, guidance, progress, dashboard, pages
│   ├── services/           # recommendation_engine, ai_service, roadmap_service, progress_service
│   ├── models/             # user, profile, career
│   └── utils/              # validators, decorators, responses, rate limiter
├── database/
│   ├── connection.py       # MongoDB connection and indexes
│   └── seed_data.py        # Career dataset
├── templates/              # Landing, authentication and dashboard pages
├── static/
│   ├── css/                # Design system (tokens, components, pages)
│   ├── js/                 # Vanilla JavaScript modules
│   └── images/logo/
└── tests/                  # Automated test suite
```

---

## 🔌 API Overview

| Group | Endpoints |
|---|---|
| 🔐 Auth | `POST /api/auth/signup` · `POST /api/auth/login` · `POST /api/auth/logout` · `GET /api/auth/me` |
| 👤 Profile | `GET /api/profile` · `POST /api/profile` · `PUT /api/profile` |
| 💼 Careers | `GET /api/careers` · `GET /api/careers/<id>` |
| 🎯 Recommendations | `POST /api/recommendations` · `GET /api/recommendations` |
| 🤖 AI Guidance | `POST /api/guidance/explain` · `POST /api/guidance/roadmap` |
| 📈 Progress | `GET /api/progress` · `POST /api/progress` · `PUT /api/progress/<id>` |
| 🗺️ Roadmap | `GET /api/roadmap` · `POST /api/roadmap/regenerate` |
| ❤️ Health | `GET /api/health` |

---

## 🗄️ Database Collections

| Collection | Stores |
|---|---|
| `users` | Name, email, password hash |
| `profiles` | Education, skills, interests, goals, selected pathway |
| `careers` | Career records with required skills, tools and learning data |
| `recommendations` | Per-user scores, ranks and saved AI explanations |
| `roadmaps` | Personalised stages and tasks per user and career |
| `progress` | Completed tasks and completion percentage |

---

## 🛡️ Security

- 🔑 Salted password hashing
- 🍪 JWT in HttpOnly cookies with CSRF header validation
- ✅ Input validation and sanitising on every write
- ⏱️ Rate limiting on login, signup and AI endpoints
- 🚫 Authorization checks so users can only access their own data
- 🔒 API keys and secrets stored only as server environment variables, never in code

---

## 🧪 Quality Assurance

The project includes **30 automated tests** covering authentication, CSRF protection, profile privacy, scoring maths and ranking, AI success, failure and fallback, roadmap and progress persistence, and per-user data isolation.

The interface was also checked in a real browser in both themes and at mobile width.

---

## ☁️ Deployment

| Item | Detail |
|---|---|
| Hosting | Render (Python web service) |
| Database | MongoDB Atlas |
| Server | Gunicorn (`app:application`) |
| Python | 3.12 |
| Configuration | Environment variables set in the Render dashboard (secrets are not stored in the repository) |

---

## 📌 Project Information

| | |
|---|---|
| **Project Name** | NexFlow AI |
| **Tagline** | Navigate Your Next |
| **Type** | Academic project (BCA) |
| **Domain** | AI, Career Guidance, Web Application |
| **Author** | Ayush Kumar Pandey |
| **Team** | *(add team members here)* |
| **Status** | Live and under active development |

---

## 🔮 Future Scope

- Resume upload and automatic skill extraction
- Course and certification recommendations
- More career pathways and job-market insights
- Mentor and peer guidance features

---

## ©️ Copyright & Usage

© 2026 NexFlow AI. **All rights reserved.**

This is a private, proprietary project. The source code, design, logo and content in this repository may not be copied, modified, distributed or used without written permission from the author.

---

<div align="center">

*NexFlow AI: Navigate Your Next* 🧭

</div>
