# Hotspot Radar · 全网热点雷达

Aggregate real-time trending lists from multiple platforms (Weibo, Zhihu, Bilibili, Douyin, Toutiao, YouTube …) and analyze them with AI: **categorization · cross-platform comparison · summaries · trend insights**.

> **Zero-cost design (BYOK).** Browsing trending lists and viewing the last cached AI analysis is free for every visitor. Generating/refreshing AI analysis uses **the visitor's own Claude API Key** — billed to the visitor, and **the site never stores any key**. Owner-side AI cost = $0.

Highlights:
- 🔥 Real multi-platform trending data (no fake/demo by default)
- 🤖 BYOK AI analysis: categorize / compare / summarize / trends
- 🔎 Client-side search: one-click cross-platform topic search
- 🎨 Nordic-minimalist UI with **light/dark** toggle
- 🌐 **Chinese / English** toggle (AI output follows the selected language)
- ♻️ Refresh button + "last updated" indicator

---

## Architecture

```
Scheduled worker ──fetch──> 60s API / self-hosted DailyHotApi / Bilibili / YouTube
                              │ normalize
                              ▼
                    SQLite (local) / Postgres (prod)  ── snapshots + cached analysis
                              ▲
      visitor browser ──> Flask (Jinja2 templates + REST API)
         • board / lists / cached analysis: free
         • generate analysis: visitor key → /api/analyze → Claude, used transiently, only the RESULT is cached
```

- **Backend:** Python 3.12 + [Flask](https://flask.palletsprojects.com/) (blueprints, Jinja2 templates)
- **DB:** SQLite locally (zero-dep); Postgres for production via [Flask-SQLAlchemy](https://flask-sqlalchemy.palletsprojects.com/)
- **AI:** [`anthropic`](https://pypi.org/project/anthropic/) Python SDK, visitor key only (BYOK)
- **Worker scheduler:** [APScheduler](https://apscheduler.readthedocs.io/)
- **Frontend:** Vanilla JS + [Tailwind CSS CDN](https://tailwindcss.com/docs/installation/play-cdn) (no build step)

---

## Data sources

Selectable via `HOTLIST_PROVIDER`:

| Provider | Platforms | Notes |
|---|---|---|
| `60s` (default, public) | Weibo · Zhihu · Douyin · Toutiao | via [vikiboss/60s](https://github.com/vikiboss/60s) public API — real data, no deploy needed |
| `60s` | **Bilibili** | via official `api.bilibili.com` popular endpoint |
| `dailyhot` (recommended for prod) | 40+ lists | via self-hosted [imsyy/DailyHotApi](https://github.com/imsyy/DailyHotApi) |
| (both) | **YouTube** | official Data API v3 — needs a free key, see below |
| — | Xiaohongshu (RED) | no public list, disabled by default |

**Enable YouTube (free):** [Google Cloud Console](https://console.cloud.google.com/) → enable *YouTube Data API v3* → create an API key → put it in `.env` as `YOUTUBE_API_KEY` (and `YOUTUBE_REGION`, e.g. `US`/`HK`).

---

## Quick start (local, no Docker)

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env        # edit if needed (defaults work out of the box)

python worker/run_once.py   # fetch REAL trending data once
python app.py               # open http://localhost:3000
```

- Default `.env` uses `HOTLIST_PROVIDER=60s`, so `python worker/run_once.py` pulls **real** trending data immediately.
- Offline / no network? `python worker/seed_mock.py` fills realistic demo data instead.
- Try AI: top-right **🔑 Key** → paste your [Claude API key](https://console.anthropic.com/settings/keys) → open Summary/Categories/Compare/Trends → **Generate with my key**.

UI controls (top-right): **↻ refresh** · **⌕ search** · **EN/中** language · **☀/☾** theme · model selector · key.

---

## Running the background worker separately

```bash
# Keep fetching on an interval (reads AGGREGATE_INTERVAL_MINUTES from .env)
python worker/cron.py
```

Or trigger a single fetch via the API:

```bash
curl -X POST http://localhost:3000/api/aggregate
# With token protection:
curl -X POST "http://localhost:3000/api/aggregate?token=YOUR_TOKEN"
```

---

## Production (docker-compose)

```bash
cp .env.example .env        # fill YOUTUBE_API_KEY etc. as needed
docker compose up -d --build
```

Starts two services:
- `dailyhot-api` — trending data source (`http://dailyhot-api:6688` inside the network)
- `app` — Flask web + gunicorn + built-in APScheduler cron; SQLite on the `hotspot-data` volume

Open `http://<server-ip>:3000`. Put Nginx/Caddy in front for HTTPS (BYOK keys travel over HTTPS). The compose default uses `HOTLIST_PROVIDER=dailyhot`; set it to `60s` in `.env` to use the public API instead.

### Switch to Postgres (higher concurrency)

1. `pip install psycopg2-binary` (already in `requirements.txt`)
2. Set `DATABASE_URL=postgresql://user:pass@host:5432/hotspot` in `.env`
3. Add a Postgres service to `docker-compose.yml`

SQLAlchemy handles the rest — no schema changes needed.

---

## BYOK & security

- The visitor key lives only in the browser `localStorage`, sent per-request over HTTPS to `/api/analyze`, and **discarded after use** — never persisted, never logged (`routes/api.py` → `analyze()`).
- The server **does not and must not** set `ANTHROPIC_API_KEY`.
- Model selectable in the header: Opus 4.6 (best) / Sonnet 4.6 (balanced) / Haiku 4.5 (cheapest) — cost controlled by the visitor.

---

## Python scripts reference

| Command | Purpose |
|---|---|
| `python app.py` | Development server (port 3000) |
| `python worker/run_once.py` | Fetch trending data once into the DB |
| `python worker/cron.py` | Keep fetching on an interval (`AGGREGATE_INTERVAL_MINUTES`) |
| `python worker/seed_mock.py` | Load demo data (offline) |

---

## REST API

| Method | Path | Description |
|---|---|---|
| `GET` | `/` | Main web UI |
| `GET` | `/api/trending` | Latest snapshot per platform (JSON) |
| `POST` | `/api/aggregate` | Trigger a data fetch (optional `?token=`) |
| `POST` | `/api/analyze` | BYOK AI analysis — body: `{apiKey, type, language, model, force}` |
| `GET` | `/api/analysis/cached` | Latest cached result per analysis type (`?language=en\|zh`) |
| `GET` | `/api/search?q=` | Search trending items |

---

## Project structure

```
hotspot-analyzer/
├── app.py                        # Flask app factory
├── db.py                         # SQLAlchemy setup
├── models.py                     # TrendingSnapshot, AnalysisCache
├── requirements.txt
├── .env / .env.example
├── Dockerfile
├── docker-compose.yml
├── docker-entrypoint.sh
├── routes/
│   ├── api.py                    # /api/* endpoints
│   └── views.py                  # / → index.html
├── worker/
│   ├── aggregator.py             # Orchestrates all providers
│   ├── cron.py                   # APScheduler loop
│   ├── run_once.py               # One-shot fetch
│   ├── seed_mock.py              # Demo data
│   └── providers/
│       ├── sixtys.py             # vikiboss/60s API
│       ├── dailyhot.py           # imsyy/DailyHotApi
│       ├── bilibili.py           # Bilibili official API
│       └── youtube.py            # YouTube Data API v3
├── templates/
│   └── index.html                # Jinja2 template (single page)
└── static/
    ├── css/style.css             # Theme variables + component styles
    └── js/app.js                 # All frontend logic (i18n, API calls, rendering)
```
