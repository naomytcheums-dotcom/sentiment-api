# Sentiment API

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=flat&logo=pydantic&logoColor=white)
![OpenAI SDK](https://img.shields.io/badge/OpenAI_SDK-412991?style=flat&logo=openai&logoColor=white)
![Render](https://img.shields.io/badge/Render-46E3B7?style=flat&logo=render&logoColor=white)

**[Live API](https://sentiment-api-dt21.onrender.com)** — try it interactively at **[/docs](https://sentiment-api-dt21.onrender.com/docs)**

A small, focused REST API: send it text, get back a sentiment verdict, a confidence score, descriptive tone tags, and a short explanation. Built as a standalone backend service — no frontend, no database. Interactive documentation (Swagger UI) is generated automatically by FastAPI.

## Endpoint

### `POST /api/analyze-sentiment`

**Headers**
- `X-API-Key` — required only if `API_ACCESS_KEY` is set on the server
- `Content-Type: application/json`

**Body**
```json
{
  "text": "The text you want analyzed..."
}
```

- `text` — required, 1 to 20,000 characters

**Response**
```json
{
  "sentiment": "positive",
  "confidence": 0.92,
  "tone": ["enthusiastic", "informal"],
  "explanation": "The text expresses clear excitement and satisfaction."
}
```

`sentiment` is always one of `"positive"`, `"neutral"`, or `"negative"`. `confidence` is a 0-1 score. `tone` is a list of short descriptive tags (e.g. "sarcastic", "urgent", "formal") — it can be empty.

**Errors**
- `422` — invalid request body (missing/empty text, out-of-range values)
- `401` — missing or invalid `X-API-Key` (only if access control is enabled)
- `502` — the LLM request failed (quota, network, misconfigured key) — the response includes a clean, truncated reason

### `GET /api/health`

Returns `{"status": "ok"}`. Useful for uptime checks.

### `GET /docs`

Interactive Swagger UI — try the API directly from your browser.

## Example

```bash
curl -X POST https://sentiment-api-dt21.onrender.com/api/analyze-sentiment \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-key-if-set" \
  -d '{"text": "This is the best purchase I have made all year!"}'
```

## Tech stack

FastAPI, Pydantic, OpenAI-compatible LLM client (works with OpenAI, Google Gemini, Groq, or any OpenAI-compatible endpoint).

## Running locally

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # fill in your own LLM key
uvicorn app.main:app --reload --port 8096
```

Then open `http://localhost:8096/docs` to try it interactively.

## Deploying

**Render:**
- New Web Service, root directory: repo root (no subfolder)
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Environment variables: `LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`, `API_ACCESS_KEY` (optional), `CORS_ORIGINS`

No frontend, no database — this is a pure backend API, deployable on its own.

## Status

This is an MVP built for portfolio purposes. It requires your own LLM API key — no credentials are shared or included. `API_ACCESS_KEY` is optional; leave it empty for an open demo, or set it to require callers to authenticate.
