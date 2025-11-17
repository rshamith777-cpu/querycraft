from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from extensions import db
from models.query_history import QueryHistory

from services.rule_based import generate_sql_from_text, sample_rows_for_sql
from services.ai_groq import call_groq_ai

import json
import traceback

query_bp = Blueprint("query", __name__)

@query_bp.route("/run", methods=["POST"])
@login_required
def run():

    data = request.get_json() or {}
    mode = data.get("mode", "model")
    text = (data.get("text") or "").strip()

    if not text:
        return jsonify({"error": "Text is empty"}), 400

    try:

        if mode == "ai":
            prompt = (
                f"Generate a clean SQL query for:\n{text}\n"
                f"Assume table 'sales' with columns: id, date, region, product, customer_id, revenue, units."
            )

            try:
                sql = call_groq_ai(prompt)
            except Exception as e:
                print("⚠ Groq failed → using model SQL:", e)
                sql = generate_sql_from_text(text)

        else:
            sql = generate_sql_from_text(text)

        rows = sample_rows_for_sql(sql, max_rows=20)
        cols = list(rows[0].keys()) if rows else []

        preview = json.dumps(rows[:10], default=str)
        record = QueryHistory(
            user_id=current_user.id,
            user_email=current_user.email,
            question=text,
            sql=sql,
            result_preview=preview,
        )

        db.session.add(record)
        db.session.commit()

        return jsonify({"sql": sql, "rows": rows, "cols": cols})

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500
