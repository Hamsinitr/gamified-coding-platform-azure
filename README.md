# Gamified Coding Platform (Azure App Service)

A minimal, ready-to-deploy **gamified coding platform** built with **Flask + SQLite** and deployable to **Microsoft Azure App Service** (one Azure service).

## Features
- Username-based lightweight login (no passwords in this demo)
- Challenges (MCQ + short-answer) with instant validation
- Points, badges (Bronze/Silver/Gold), and leaderboard
- SQLite storage (no extra Azure services)
- Simple, clean UI (Vanilla HTML/CSS)
- Ready for Azure App Service via Gunicorn Procfile

## Tech Stack
- **Backend:** Flask, SQLAlchemy (SQLite)
- **Frontend:** Jinja2 templates, Vanilla CSS
- **Azure:** Azure App Service (Linux, Python)

---

## Quickstart (Local)
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
export FLASK_APP=app.py   # Windows PowerShell: $Env:FLASK_APP = "app.py"
flask run
```
App runs on http://127.0.0.1:5000

---

## Deploy to Azure App Service (one Azure service)
> This app is designed to use **only Azure App Service**. SQLite file persists on the container filesystem but may reset on restarts/scales—use Cosmos DB/SQL for production.

### 1) Create a GitHub repo
Create a new repo, e.g. `gamified-coding-platform-azure`, and push these files.

### 2) Create Azure resources (CLI)
```bash
# Variables
APP_NAME="gamified-coding-platform-$(date +%s)"
RESOURCE_GROUP="rg-gamified-coding"
LOCATION="centralindia"  # or your nearest region

# Login & create RG
az login
az group create -n $RESOURCE_GROUP -l $LOCATION

# Create Web App with Python
az appservice plan create -g $RESOURCE_GROUP -n "${APP_NAME}-plan" --sku B1 --is-linux
az webapp create -g $RESOURCE_GROUP -p "${APP_NAME}-plan" -n $APP_NAME --runtime "PYTHON|3.12"
```

### 3) Deploy code
**Option A: Zip deploy**
```bash
# from repo root
zip -r app.zip .
az webapp deploy -g $RESOURCE_GROUP -n $APP_NAME --type zip --src-path app.zip
```

**Option B: GitHub Actions (CI/CD)**
- In Azure Portal > your Web App > **Deployment Center** > **GitHub** > Choose repo & branch
- Azure generates a workflow that builds & deploys automatically on push

### 4) Configure Startup (if needed)
App Service (Python 3.12) auto-detects `gunicorn` via `Procfile`:
```
web: gunicorn app:app
```
Main module is `app.py` and Flask variable is `app`.

### 5) App Settings (optional)
- `FLASK_ENV=production`

---

## Project Structure
```
.
├── app.py
├── challenges.json
├── requirements.txt
├── Procfile
├── runtime.txt
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── challenge.html
│   ├── leaderboard.html
│   └── profile.html
├── static/
│   └── style.css
└── README.md
```

---

## Notes
- This is a demo. For real workloads: add proper auth (Azure AD B2C), use a managed database, enable HTTPS, and write tests.
- To reset the database locally, delete `app.db` and restart.

## License
MIT
