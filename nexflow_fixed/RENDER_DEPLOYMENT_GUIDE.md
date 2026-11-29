# NexFlow AI - Production Deployment Guide

## Overview
This guide explains how to deploy the NexFlow AI application on [Render](https://render.com) using MongoDB Atlas for the database.

## Prerequisites
- GitHub account with the NexFlow AI repository
- MongoDB Atlas account
- Anthropic API key (or desired AI provider)

## Step 1: Set up MongoDB Atlas

1. Go to [MongoDB Atlas](https://www.mongodb.com/atlas/login) and create a free account
2. Click "New Project" and name it "NexFlow-AI"
3. Click "Build Database" → "Shared Cluster" → "Free M0"
4. Create a database user with a strong password
5. Click "Connect" → "Add your current IP address" → "Allow Access"
6. Click "Connect" → "Connect your application"
7. Copy the connection string (it will look like:
   `mongodb+srv://username:password@cluster0.xxx.mongodb.net/nexflow_ai`)
8. **Important**: Replace the password with your actual database user password
9. This connection string is your `MONGODB_URI` environment variable

## Step 2: Create a GitHub Repository

1. Push your NexFlow AI code to a new GitHub repository
2. Ensure the `.gitignore` is included (created in this project)

## Step 3: Deploy on Render

### 3a. Create New Web Service
1. Go to [Render](https://render.com) and create an account
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure the service:

| Setting | Value |
|---------|-------|
| **Name** | `nexflow-ai` (or your preference) |
| **Environment** | `Python` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `python run_dev.py` |
| **Root Directory** | `/opt/render/project/src` (or leave blank) |
| **Service Plan** | `Free` (or starter for production) |

### 3b. Environment Variables
In the Render dashboard, click "Environment" and add these variables:

| Variable | Value | Description |
|----------|-------|-------------|
| `SECRET_KEY` | `your-secure-random-key` | Flask session secret |
| `JWT_SECRET_KEY` | `your-secure-jwt-secret` | JWT token signing secret |
| `MONGODB_URI` | `mongodb+srv://username:password@cluster0.mongodb.net/nexflow_ai` | MongoDB Atlas connection string |
| `AI_PROVIDER` | `gemini` | AI provider ( Anthropic, OpenAI, or Gemini) |
| `AI_API_KEY` | `your-google-ai-studio-key` | Your Google AI Studio API key |
| `AI_MODEL` | `gemini-1.5-flash` | Gemini model to use (Google AI Studio) |
| `FLASK_DEBUG` | `False` | Disable debug mode in production |
| `JWT_COOKIE_SECURE` | `True` | Ensure cookies only sent over HTTPS |
| `PORT` | `10000` | Render sets this port automatically |

### 3c. Important Notes
- Render automatically sets the `PORT` environment variable - your app already reads it via `config.py`
- Set `FLASK_DEBUG=False` for production security
- `JWT_COOKIE_SECURE=True` ensures cookies only work over HTTPS (Render provides HTTPS)
- The `SECRET_KEY` and `JWT_SECRET_KEY` must be secure, random values - change them from the defaults

## Step 4: Local Development Setup

1. Create a `.env` file (will be ignored by git due to .gitignore):
   ```
   SECRET_KEY=your-secure-random-key
   JWT_SECRET_KEY=your-secure-jwt-secret
   MONGODB_URI=mongodb://localhost:27017
   AI_API_KEY=your-anthropic-api-key
   FLASK_DEBUG=True
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python run_dev.py
   # or
   python app.py
   ```

4. Access the app at `http://localhost:5000` (or the PORT specified)

## Step 5: Production Checklist

- [ ] Set `FLASK_DEBUG=False` in Render environment
- [ ] Set `JWT_COOKIE_SECURE=True` in Render environment
- [ ] Use strong, unique `SECRET_KEY` and `JWT_SECRET_KEY`
- [ ] Configure MongoDB Atlas IP access whitelist (or allow all from 0.0.0.0/0)
- [ ] Test all API endpoints work correctly
- [ ] Verify frontend loads at the Render URL
- [ ] Test user signup/login flow
- [ ] Test career recommendations flow
- [ ] Verify theme toggle works
- [ ] Confirm dashboard statistics load from MongoDB

## Troubleshooting

### Common Issues:

1. **App crashes on startup**
   - Check Render logs (`Settings` → `Logs`)
   - Verify all environment variables are set
   - Ensure `MONGODB_URI` is correct

2. **Database connection fails**
   - Verify MongoDB Atlas user password
   - Ensure IP access list includes Render's IPs or `0.0.0.0/0`
   - Check `MONGODB_URI` format

3. **JWT cookies not working**
   - Ensure `JWT_COOKIE_SECURE=True` is set
   - Ensure the site is served over HTTPS (Render provides this)
   - Check that the domain matches across sessions

4. **AI API errors**
   - Verify `AI_API_KEY` is valid
   - Check `AI_MODEL` is supported
   - Review Render logs for error details

### Render Logs
- View logs in the Render dashboard: `Settings` → `Logs`
- Look for Python startup errors, import errors, etc.
- Common fix: missing dependencies in `requirements.txt`

## Development vs Production

**Development** (`python app.py` or `python run_dev.py`):
- Uses `FLASK_DEBUG=True` by default
- Runs on port 5000
- Debug mode provides auto-reload and error details

**Production** (Render):
- Uses Gunicorn via `run_dev()` function
- Reads `PORT` from environment (Render sets this)
- `FLASK_DEBUG=False`
- `JWT_COOKIE_SECURE=True`
- Served over HTTPS automatically

## Render Build/Start Commands

**Build Command:**
```
pip install -r requirements.txt
```

**Start Command:**
```
python run_dev.py
```

Or alternatively, Render can use the standard Gunicorn approach:
- **Start Command**: `gunicorn app:application`
- This works because `app.py` creates `application = create_app()` at module level

## File Structure After Changes
```
NexFlow-AI/
├── .gitignore          # New - excludes sensitive/cache files
├── requirements.txt    # Updated - added gunicorn
├── config.py           # Updated - production-ready env var handling
├── app.py              # Updated - application factory + run_dev()
├── backend/
│   ├── app.py          # MongoDB init + dashboard routes
│   ├── routes/         # All API blueprints
│   ├── models/         # Data models
│   ├── services/       # AI + recommendation services
│   └── seed_data.py    # Database seeder
├── static/             # Frontend assets (CSS, JS, images)
│   ├── css/
│   ├── js/
│   └── images/
├── templates/          # HTML templates
├── .env               # Local dev only - NOT committed to git
└── RENDER_DEPLOYMENT_GUIDE.md  # This guide
```

---

**⚠️ Security Reminders:**
- Never commit `.env` files or secret values to GitHub
- Rotate secrets regularly
- Keep MongoDB Atlas IP access restricted when possible
- Use strong, unique secrets for `SECRET_KEY` and `JWT_SECRET_KEY`
- Enable HTTPS (Render provides this automatically)