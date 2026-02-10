# College Website Grounded Chatbot (Prototype)

This repository provides a production-friendly starter architecture for a **college website chatbot** that answers **only from approved website content**.

## Goals

- Grounded answers from college website pages only.
- Fast prototype for authority approval/demo.
- Scalable folder structure for future growth.
- Easy mounting as a widget on the college website.
- Straightforward hosting using Docker.

## Architecture

```text
frontend/widget            # embeddable JS widget
backend/app                # FastAPI API, scraping, retrieval
backend/tests              # API behavior tests
scripts                    # crawl + index helpers
data/raw, data/processed   # scraped/raw and index artifacts
```

### Retrieval approach

Current prototype uses TF-IDF + cosine similarity over chunks scraped from approved domains.
- No external knowledge base.
- If no relevant chunks are found, it returns "could not find in approved content".

This can later be upgraded to vector DB + LLM with strict citations without changing external API contracts.

## Quickstart

### 1) Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

### 2) Crawl and train index

```bash
PYTHONPATH=backend python scripts/scrape_and_train.py \
  --seed https://www.grinnell.edu \
  --domain grinnell.edu \
  --max-pages 40
```

### 3) Run API

```bash
PYTHONPATH=backend uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4) Test chat endpoint

```bash
curl -X POST http://localhost:8000/chat \
  -H 'Content-Type: application/json' \
  -d '{"question":"What is the admissions deadline?"}'
```

### 5) Mount widget on website

See `frontend/widget/README.md`.

## Deployment plan

1. Host API as container (Render, Fly.io, Azure, AWS ECS, etc.).
2. Schedule re-crawl/index job (daily or weekly).
3. Serve widget JS from college static assets/CDN.
4. Whitelist only approved college domains for scraping.
5. Add logging and human review for uncertain responses.

## Next upgrades for production

- Add robots.txt compliance + crawl policy.
- Add PostgreSQL/Redis and job queue (Celery/RQ).
- Add admin dashboard for content approval and source health.
- Add SSO + role-based controls for staff.
- Add observability (OpenTelemetry, Prometheus, Sentry).


## How to test the bot (prototype checklist)

Use this sequence to test end-to-end behavior before a stakeholder demo.

### A) Run locally (without Docker)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
PYTHONPATH=backend uvicorn app.main:app --host 0.0.0.0 --port 8000
```

In a second terminal:

```bash
./scripts/smoke_test.sh http://localhost:8000
```

### B) Run with Docker

```bash
docker compose up --build
```

In a second terminal:

```bash
./scripts/smoke_test.sh http://localhost:8000
```

### C) Validate grounding quality

For demo approval, manually check these 5 points for each answer:

1. **Answer correctness**: does the response match information visible on the cited page?
2. **Source fidelity**: are returned `sources[].url` values from approved domains only?
3. **No hallucinations**: if no matching content exists, bot should return the fallback message.
4. **Coverage sanity**: test 10-20 common questions (admissions, programs, deadlines, tuition, contacts).
5. **Edge behavior**: ask ambiguous questions and verify bot does not invent details.

### D) API unit test

```bash
PYTHONPATH=backend pytest -q backend/tests
```

### E) Frontend widget test on a sample page

Add this to a local HTML page:

```html
<script>
  window.COLLEGE_CHATBOT_API = "http://localhost:8000";
</script>
<script src="./frontend/widget/chatbot-widget.js"></script>
```

Open the page and verify:
- widget opens/closes,
- messages render,
- API answers display with a source link.
