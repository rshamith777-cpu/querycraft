# QueryCraft - Minimal full-stack demo

## Features
- Flask backend + SQLite
- Authentication (signup/login)
- Mode toggle: model (rule-based) and ai (Google Generative API)
- Endpoint: POST /query/run returns {sql, rows, cols}
- Simple frontend dashboard with SQL view, table and chart

## Setup
1. Copy `.env.example` to `.env` and set values (SECRET_KEY, GOOGLE_API_KEY if using AI mode).
2. Create virtualenv and install:
   python -m venv .venv
   .venv\\Scripts\\activate   (Windows)
   source .venv/bin/activate  (mac/linux)
   pip install -r requirements.txt
3. Run app:
   python app.py
4. Open http://127.0.0.1:5000/auth/login and create account.

## Notes
- The AI mode expects a valid Google API key and a compatible Generative API endpoint. Update `services/google_ai.py` if your endpoint or auth changes.
- `services/rule_based.py` is a simple example; extend rules to match your real schema.
- For production, use a proper DB, migrations, and secure handling of API keys.
