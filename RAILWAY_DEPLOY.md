# Deploying Barter Marketplace on Railway

This repository supports **two deployment layouts** on [Railway](https://railway.app):

1. **Single-Service Deployment (Recommended / Quickest)** — Deploys the React frontend, Django REST API, Django Admin, and Channels WebSockets together from the repository root (`/`), backed by Railway PostgreSQL and Redis.
2. **Multi-Service Deployment** — Deploys `backend/` and `frontend/` as separate Railway services (plus an optional Celery worker service).

---

## Option 1: Single-Service Deployment (Repo Root)

Because the root `Dockerfile` and `railway.toml` build the React app and serve it through Django + Daphne + WhiteNoise, everything runs on a single Railway domain with zero CORS or WebSocket origin issues.

### 1. Create the Railway Project
1. In Railway, click **New Project → Deploy from GitHub repo** and select this repository (keep the Root Directory as `/`).
2. Add **PostgreSQL** (**+ New → Database → Add PostgreSQL**).
3. Add **Redis** (**+ New → Database → Add Redis**).

### 2. Configure Environment Variables
In your main web service's **Variables** tab, add:

| Variable | Value | Required |
|---|---|---|
| `ENVIRONMENT` | `production` | Yes |
| `DEBUG` | `False` | Yes |
| `SECRET_KEY` | Strong random string (e.g. `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`) | Yes |
| `DATABASE_URL` | `${{Postgres.DATABASE_URL}}` | Yes |
| `REDIS_URL` | `${{Redis.REDIS_URL}}` | Recommended (required for multi-worker WebSockets & Celery) |
| `CLOUDINARY_CLOUD_NAME` | Your Cloudinary cloud name | Recommended (for persistent image uploads) |
| `CLOUDINARY_API_KEY` | Your Cloudinary API key | Recommended |
| `CLOUDINARY_API_SECRET` | Your Cloudinary API secret | Recommended |
| `GEMINI_API_KEY` | Your Google Gemini API key | Optional (for AI matching) |
| `RAZORPAY_KEY_ID` | Your Razorpay key ID | Optional |
| `RAZORPAY_KEY_SECRET` | Your Razorpay key secret | Optional |
| `REACT_APP_GOOGLE_CLIENT_ID` | Your Google OAuth Client ID (build-time) | Optional |

> **Note:** On Railway, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, and `CSRF_TRUSTED_ORIGINS` automatically include `RAILWAY_PUBLIC_DOMAIN` when deployed on Railway. Add custom domains to `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, and `CSRF_TRUSTED_ORIGINS` if you attach one.

### 3. Generate Public Domain
In the web service **Settings → Networking**, click **Generate Domain**. Railway routes HTTPS and WSS traffic directly to Daphne on `$PORT` and checks `/api/health/`.

### 4. Media Persistence (If Not Using Cloudinary)
Railway container filesystems are ephemeral. Either configure the `CLOUDINARY_*` variables above (recommended), or attach a **Railway Volume** mounted at `/app/media`.

---

## Option 2: Separate Frontend & Backend Services

If you prefer separate services from the same repo:

1. **PostgreSQL** & **Redis** services (same as above).
2. **Backend Service**:
   - **Settings → Source → Root Directory**: `backend`
   - Uses `backend/Dockerfile` and `backend/railway.toml`.
   - Set `ENVIRONMENT=production`, `DEBUG=False`, `SECRET_KEY`, `DATABASE_URL=${{Postgres.DATABASE_URL}}`, `REDIS_URL=${{Redis.REDIS_URL}}`, and `CORS_ALLOWED_ORIGINS=https://<your-frontend-domain>`.
   - Generate a public domain (e.g. `https://barter-api.up.railway.app`).
3. **Frontend Service**:
   - **Settings → Source → Root Directory**: `frontend`
   - Uses `frontend/Dockerfile` and `frontend/railway.toml`.
   - Set build-time variable: `REACT_APP_BACKEND_URL=https://<your-backend-domain>` (WebSocket URL is automatically derived as `wss://<your-backend-domain>`, or override with `REACT_APP_WS_URL`).
   - Generate a public domain and add it to the backend's `CORS_ALLOWED_ORIGINS` / `FRONTEND_URL`.

---

## Optional: Celery Worker & Beat Service

To run scheduled background tasks (expired boost cleanup, hourly recommendation refresh, monthly interaction archival):

1. Add another service from the same GitHub repo with **Root Directory** set to `backend`.
2. Share the same `ENVIRONMENT`, `DEBUG`, `SECRET_KEY`, `DATABASE_URL`, and `REDIS_URL` variables.
3. In **Settings → Deploy → Custom Start Command**, set:
   ```sh
   celery -A config worker -B --loglevel=info
   ```
4. Clear the healthcheck path for the worker service (workers do not expose an HTTP server).
