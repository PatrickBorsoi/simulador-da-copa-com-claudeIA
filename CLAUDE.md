# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Bolão Copa do Mundo 2026** — a Brazilian-style World Cup 2026 prediction pool (bolão) built with Streamlit and Supabase. Users register with name, phone, and email, select which teams they think will advance from each of the 12 groups, and have their picks saved to a cloud database.

Reference UI: `picture/tela_de_captura.png`

## Tech Stack

| Layer | Choice |
|---|---|
| Frontend | Streamlit (multipage via `st.navigation`) |
| Database | Supabase (PostgreSQL) |
| Language | Python 3.11+ |

## Project Structure

```
streamlit_app.py          # Entry point — navigation + secrets validation
app_pages/
    grupos.py             # Group standings (12 groups, 48 teams)
    participar.py         # Registration form + predictions
    ranking.py            # Leaderboard of participants
copa_data.py              # Static data: 48 teams across 12 groups (A–L)
database.py               # Supabase client + CRUD helpers
.streamlit/
    config.toml           # Brazilian green theme
    secrets.toml          # NOT committed — local dev only
requirements.txt
```

## Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally (requires .streamlit/secrets.toml)
streamlit run streamlit_app.py
```

## Supabase Schema

Two tables in the `public` schema:

- **`participantes`** — `id, nome, telefone, email, created_at`
- **`palpites`** — `id, participante_id (FK), grupo, primeiro_lugar, segundo_lugar, created_at`

## Local Secrets Setup

Create `.streamlit/secrets.toml` (already in `.gitignore`):

```toml
SUPABASE_URL = "https://yqhxclmtnsqjcghjxjcc.supabase.co"
SUPABASE_KEY = "<anon key>"
```

## Deploy to Streamlit Cloud

1. Push this repo to GitHub (secrets.toml is gitignored — safe to push)
2. Go to [share.streamlit.io](https://share.streamlit.io) → New app
3. Select the repo and set **Main file path**: `streamlit_app.py`
4. Open **Advanced settings → Secrets** and paste:

```toml
SUPABASE_URL = "https://yqhxclmtnsqjcghjxjcc.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InlxaHhjbG10bnNxamNnaGp4amNjIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODE0NTg5ODAsImV4cCI6MjA5NzAzNDk4MH0.hqD6SVoM2zinGSw-C8QPk8Qo3NiHVqwN2O2YJ7PMPO4"
```

5. Click **Deploy** — the app will be live in ~1 minute.

## Key References

- `picture/tela_de_captura.png` — reference screenshot of the target UI
- `.llm/prd.md` — product requirements
- `.claude/skills/developing-with-streamlit/` — Streamlit skill with references and templates
