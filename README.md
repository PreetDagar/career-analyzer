# AI-Powered Career & Resume Analyzer

Upload a PDF resume, paste a job description, and get a compatibility score, a skill-gap breakdown, and AI-written suggestions for improving your resume. Every analysis is saved so you can track progress on a dashboard.

**Stack:** React + Vite · FastAPI · PostgreSQL · SQLAlchemy · scikit-learn (TF-IDF + cosine similarity) · Pandas/NumPy · Google Gemini · PyMuPDF · JWT auth

## Features

1. Register and log in (bcrypt-hashed passwords, JWT bearer tokens)
2. Upload PDF resumes (type, size and magic-byte validation)
3. Extract text with PyMuPDF and detect technical skills (~90 skills with aliases, in `backend/app/data/skills.csv`)
4. Compute a resume-to-job compatibility score
5. Compare resume skills against the skills in a job description
6. List missing skills
7. Generate resume improvement suggestions with Gemini (rule-based fallback if no API key)
8. Persist resumes and analyses in PostgreSQL
9. Dashboard with stats, score trend and analysis history
10. Bonus: rank 13 career paths against your resume

## How the score works

```
text_score  = min(1, tfidf_cosine(resume, job) / 0.45)
skill_score = matched_skills / skills_in_job_description
match_score = 100 × (0.6 × skill_score + 0.4 × text_score)
```

TF-IDF cosine similarity between a resume and a job post is rarely above ~0.5, so it is rescaled before blending. If no known skills are found in the posting, the score falls back to `text_score` alone. Weights live in `backend/app/services/matcher.py`.

## Project layout

```
career-analyzer/
├── backend/
│   ├── app/
│   │   ├── main.py            FastAPI app, CORS, table creation
│   │   ├── config.py          Settings from .env
│   │   ├── database.py        SQLAlchemy engine/session
│   │   ├── models.py          User, Resume, Analysis
│   │   ├── schemas.py         Pydantic request/response models
│   │   ├── security.py        bcrypt + JWT
│   │   ├── deps.py            get_current_user
│   │   ├── routers/           auth, resumes, analysis
│   │   ├── services/          pdf_parser, skills, matcher, gemini_service
│   │   └── data/              skills.csv, job_roles.csv
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                  React + Vite SPA
├── docker-compose.yml         Local PostgreSQL
├── render.yaml                Backend + DB deploy blueprint
└── .github/workflows/ci.yml
```

## Run locally (MacBook Air M2)

Prerequisites: Python 3.11+, Node 18+, and either Docker Desktop or Homebrew PostgreSQL.

```bash
brew install python node            # skip what you already have
```

### 1. Database

Option A, Docker:

```bash
docker compose up -d db
```

Option B, Homebrew:

```bash
brew install postgresql@16 && brew services start postgresql@16
createdb career_analyzer
# then set DATABASE_URL in backend/.env to postgresql+psycopg://<your-mac-username>@localhost:5432/career_analyzer
```

### 2. Backend

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`: set `JWT_SECRET` (generate with `python -c "import secrets; print(secrets.token_urlsafe(48))"`) and optionally `GEMINI_API_KEY` from https://aistudio.google.com/apikey.

```bash
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs · health: http://localhost:8000/api/health

Run tests: `pytest -q`

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Vite proxies `/api` to the backend, so no extra config is needed locally.

## API

| Method | Path | Description |
|---|---|---|
| POST | `/api/auth/register` | Create account, returns JWT |
| POST | `/api/auth/login` | Log in, returns JWT |
| GET | `/api/auth/me` | Current user |
| POST | `/api/resumes` | Upload PDF (multipart `file`) |
| GET | `/api/resumes` | List your resumes |
| DELETE | `/api/resumes/{id}` | Delete resume and its analyses |
| POST | `/api/analyses` | Analyze `{resume_id, job_title, job_description}` |
| GET | `/api/analyses` | Analysis history |
| GET | `/api/analyses/{id}` | One full analysis |
| DELETE | `/api/analyses/{id}` | Delete analysis |
| POST | `/api/career-paths` | Rank roles for a resume |
| GET | `/api/stats` | Dashboard numbers |

All routes except register/login need `Authorization: Bearer <token>`. Users can only access their own data.

## Publish to GitHub

```bash
cd career-analyzer
git init -b main
git add .
git commit -m "Initial commit: AI career and resume analyzer"
```

Create an empty repository on github.com (no README), then:

```bash
git remote add origin https://github.com/<your-username>/career-analyzer.git
git push -u origin main
```

Or with the GitHub CLI: `brew install gh && gh auth login && gh repo create career-analyzer --public --source=. --push`

Confirm `.env` is not in the commit (`git ls-files | grep .env` should only show `.env.example` files). Never commit real keys.

## Deploy

**Backend + database on Render**

1. Push the repo to GitHub.
2. In Render: New → Blueprint → select the repo. It reads `render.yaml` and creates the API and a PostgreSQL database.
3. When prompted, set `GEMINI_API_KEY`. Leave `CORS_ORIGINS` for after step 5.
4. Note the API URL (e.g. `https://career-analyzer-api.onrender.com`). Check `/api/health`.

**Frontend on Vercel**

5. In Vercel: Add New → Project → import the repo, set **Root Directory** to `frontend`, and add env var `VITE_API_URL` = your Render API URL (no trailing slash). Deploy.
6. Back in Render, set `CORS_ORIGINS` to your Vercel URL and redeploy the API.

Notes: Render's free tier sleeps after inactivity (first request is slow) and its free PostgreSQL has an expiry window, so check Render's current free-tier terms before relying on it for a portfolio demo.

## Production hardening ideas

- Replace `create_all` with Alembic migrations
- Rate-limit login and analysis endpoints
- Store JWTs in httpOnly cookies instead of localStorage
- Add OCR (e.g. Tesseract) for scanned PDFs
- Expand `skills.csv` for non-technical fields
