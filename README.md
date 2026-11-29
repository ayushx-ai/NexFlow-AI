# NEXFLOW AI 
<img width="1672" height="941" alt="NexFlow-AI Dino Tech Emblem" src="https://github.com/user-attachments/assets/d2ddc6c9-b11c-42b8-9648-5dcdd191f651" />

## 📋 PROJECT OVERVIEW
**NexFlow AI** - AI-Powered Career Pathway & Decision Support System for Students 🎓

### 🔄 Core Workflow
👤 Profile → 📊 Score → 🏆 Rank → 🤖 AI Explain → 📘 Guide

### 🛠️ Technology Stack
- 🌐 **Frontend:** HTML5, CSS3, Vanilla JavaScript
- 🐍 **Backend:** Python, Flask
- 🗄️ **Database:** MongoDB
- 🧠 **AI Layer:** Rule-based engine + AI API (Anthropic Claude)
- 📡 **Communication:** REST API
- 🔐 **Authentication:** JWT (JSON Web Tokens)
- 🎨 **Styling:** Custom CSS with Firelight Minimal color palette

### ⭐ Key Features
1. 🔐 **User Authentication** - Secure signup/login with JWT
2. 👨‍🎓 **Student Profile** - Education, skills, interests, career goals
3. 📊 **Rule-based Recommendation Engine** - Weighted scoring system (Skills 40%, Interest 25%, Education 15%, Goals 20%)
4. 🤖 **AI-powered Explanations** - Personalized career guidance using Anthropic Claude API
5. 🗺️ **Personalized Learning Roadmaps** - Step-by-step learning paths with milestones
6. 📈 **Progress Tracking** - Track roadmap completion and learning milestones
7. 🌙 **Light/Dark Themes** - Firelight Minimal color palette with persistent theme switching
8. 📱 **Responsive Design** - Works on desktop, tablet, and mobile

### 📁 Project Structure
```
NexFlow-AI/
├── app.py                      # Main Flask application 📂
├── config.py                   # Configuration settings 📂
├── requirements.txt            # Python dependencies 📦
├── .env.example              # Environment variable examples 📝
├── README.md                   # This file 📖

├── backend/
│   ├── app.py                  # MongoDB initialization 🗄️
│   ├── routes/
│   │   ├── auth_routes.py     # Authentication (signup, login, logout) 🔐
│   │   ├── profile_routes.py  # Profile management 👤
│   │   ├── career_routes.py   # Career pathways and recommendations 💼
│   │   └── guidance_routes.py # AI guidance and roadmaps 🧠
│   ├── models/
│   │   ├── user_model.py      # User document model 👤
│   │   ├── profile_model.py   # Profile document model 📝
│   │   └── career_model.py    # Career dataset model 📊
│   ├── services/
│   │   ├── recommendation_engine.py  # Rule-based scoring engine 📊
│   │   └── ai_service.py         # AI provider abstraction 🤖
│   └── utils/                # (Future use) 🔜

├── database/
│   └── seed_data.py          # Career dataset seeding 🌱

├── templates/                # HTML templates (Jinja2) 📄
│   ├── base.html            # Base layout with theme toggle 🎨
│   ├── login.html           # Login page 🔑
│   ├── signup.html          # Signup page 📝
│   ├── dashboard.html       # User dashboard 📊
│   ├── profile.html         # Profile management 👤
│   ├── roadmap.html         # Learning roadmap 🗺️
│   └── progress.html        # Progress tracking 📈

├── static/
│   ├── css/
│   │   ├── variables.css     # Design system variables 🎨
│   │   ├── components.css    # Reusable components (buttons, cards, etc.) 🧩
│   │   ├── landing.css       # Landing page styles 🏠
│   │   ├── auth.css          # Authentication page styles 🔐
│   │   ├── dashboard.css     # Dashboard page styles 📊
│   │   ├── profile.css       # Profile page styles 👤
│   │   ├── roadmap.css       # Roadmap page styles 🗺️
│   │   └── progress.css      # Progress tracking page styles 📈
│
├── js/
│   ├── theme.js          # Theme manager (light/dark persistence) 🌙↔️🌞
│   ├── landing.js        # Landing page interactions 🏠
│   ├── auth.js           # Auth page JS 🔐
│   ├── dashboard.js      # Dashboard interactions 📊
│   ├── profile.js        # Profile management JS 👤
│   ├── roadmap.js        # Roadmap interactions 🗺️
│   └── progress.js       # Progress tracking JS 📈

└── static/
    └── images/
        └── logo/             # Logo assets (nexflow-logo.png) 🖼️

### 🛠️ Installation

#### 🔧 Prerequisites
- 🐍 Python 3.10+
- 🗄️ MongoDB (local or Atlas)
- 🎯 Node.js (optional, for frontend development)

#### 📦 Step 1: Clone and Setup
```bash
# 📥 Clone the repository
git clone <repository-url>
cd NexFlow-AI

# 🐍 Create a virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 📦 Install dependencies
pip install -r requirements.txt
```

#### 🛠️ Step 2: Environment Configuration
Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

Edit `.env` with your configuration values:

```env
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=nexflow_ai
AI_PROVIDER=anthropic
AI_API_KEY=your-anthropic-api-key-here
AI_MODEL=claude-3-5-sonnet-20240620
FLASK_DEBUG=True
FLASK_PORT=5000
```

#### 🗄️ Step 3: Database Setup
Ensure MongoDB is running:

```bash
# 🏃‍♂️ Local MongoDB
mongod

# 🐳 Or with Docker
docker run -d -p 27017:27017 mongo:latest
```

#### 🌱 Step 4: Seed the Database
```bash
python database/seed_data.py
```

This will populate the careers collection with 15 career pathways. 🌟

#### ▶️ Step 5: Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000` 🚪

### 🔌 API Endpoints

#### 🔐 Authentication
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/signup` | POST | Register a new user 📝 |
| `/api/login` | POST | Login user 🔑 |
| `/api/logout` | POST | Logout user 🚪 |
| `/api/me` | GET | Get current user info 👤 |

#### 👨‍🎓 Profile
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/get_profile` | GET | Get user profile 👤 |
| `/api/update_profile` | POST/PUT | Update user profile ✏️ |
| `/api/add_skill` | POST | Add a skill ➕ |
| `/api/remove_skill/<name>` | DELETE | Remove a skill ❌ |
| `/api/add_interest` | POST | Add an interest ➕ |
| `/api/remove_interest/<name>` | DELETE | Remove an interest ❌ |

#### 💼 Career
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/list_careers` | GET | Get all career pathways 📋 |
| `/api/get_career/<id>` | GET | Get career by ID 🆔 |
| `/api/search_skill` | GET | Search careers by skill 🔍 |
| `/api/search_interest` | GET | Search careers by interest 🔍 |
| `/api/get_recommendations` | POST | Get career recommendations 🤖 |

#### 🧠 Guidance
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/explain` | POST | Get AI explanation for career 💭 |
| `/api/roadmap` | POST | Get learning roadmap 🗺️ |

#### 🔒 Default Credentials (for testing)
The system does not have default credentials - users must sign up first. 🆕

#### 📄 License
This project is for academic purposes as a BCA college project. 🎓

### 📜 License
This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details. 📜

### 👤 Author
Developed with ❤️ using Flask and Anthropic Claude API. 💖

### 🙏 Acknowledgments
- 🤖 [Anthropic](https://www.anthropic.com/) - Claude AI
- 🌐 [Flask](https://palletsprojects.com/p/flask/) - Web framework
- 🗄️ [MongoDB](https://www.mongodb.com/) - Database
- 🚀 [Render](https://render.com) - Hosting platform
- 🐍 [PythonAnywhere](https://www.pythonanywhere.com/) - Alternative hosting 🐍

---

**NexFlow AI** - Navigate your future with intelligent career guidance! 🧭✨
