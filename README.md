# Aetheris — Autonomous AI Marketing Agency

An 8-agent autonomous marketing agency platform with:
- **Admin Boss Dashboard**: Live 8-agent workforce status, 1,000-lead pipeline, editable proposal queue, Google Sheets sync, and Daily Brief emailer (Agent 08 — Project Manager).
- **Client Dashboard**: Brand onboarding setup, Silver (€49) / Gold (€149) / Platinum (€349) subscriptions, €5 micro-packs, generated media counters, and raw asset/brief uploads.

## Deploy on Render
1. Push this repository to GitHub.
2. Create a **Web Service** on Render linked to your repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
