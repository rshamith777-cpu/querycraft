from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
from extensions import db
from models.query_history import QueryHistory
from services.rule_based import generate_sql_from_text, sample_rows_for_sql
from services.google_ai import call_google_generate
import json
import traceback

query_bp = Blueprint("query", __name__)

@query_bp.route("/run", methods=["POST"])
@login_required
def run():
    """
    Request JSON: { "mode": "ai"|"model", "text": "<nl question/SQL>" }
    Returns JSON: { sql: "<sql>", rows: [ ... ], cols: [ ... ] }
    """
    data = request.get_json() or {}
    mode = data.get("mode", "model")
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error":"Empty text"}), 400

    try:
        if mode == "ai":
            # Ask Google API to generate SQL (you must set GOOGLE_API_KEY)
            prompt = f"Generate a single SQL query answering: {text}\n Assume a table named 'sales' may exist with columns: id, date, customer_id, product, region, revenue, units, satisfaction."
            out = call_google_generate(prompt, max_tokens=300)
            # try to extract an SQL line (very naive)
            sql = out.split("```sql")[-1].split("```")[0] if "```sql" in out else out
            sql = sql.strip()
            # fallback: if too long or not SQL-looking, wrap into comment
            if not sql.lower().startswith("select"):
                # best-effort: choose last sentence
                lines = sql.splitlines()
                candidate = None
                for l in lines[::-1]:
                    if l.strip().lower().startswith("select"):
                        candidate = l.strip()
                        break
                sql = candidate or sql
        else:
            # model mode (rule-based)
            sql = generate_sql_from_text(text)
        # generate sample rows (demo) - in real app you would execute sql on user's DB
        rows = sample_rows_for_sql(sql, max_rows=20)
        cols = list(rows[0].keys()) if rows else []

        # persist to history
        preview = json.dumps(rows[:10], default=str)
        q = QueryHistory(user_id=current_user.id, user_email=current_user.email, question=text, sql=sql, result_preview=preview)
        db.session.add(q)
        db.session.commit()

        return jsonify({"sql": sql, "rows": rows, "cols": cols})
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500
