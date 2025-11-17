"""
Simple rule-based generator responsible for quick SQL for demo.
This is intentionally simple — adapt the rules to your schema.
"""

import re
import json

def generate_sql_from_text(text):
    text_low = text.lower().strip()
    # Basic mappings
    if "top" in text_low and "by" in text_low:
        # top N by measure
        m = re.search(r"top\s+(\d+)", text_low)
        n = int(m.group(1)) if m else 5
        # try to find measure and group
        measure = "revenue" if "revenue" in text_low else "amount" if "amount" in text_low else "count(*)"
        group = "region" if "region" in text_low else "product" if "product" in text_low else "customer_id"
        sql = f"SELECT {group}, SUM({measure}) AS total FROM sales GROUP BY {group} ORDER BY total DESC LIMIT {n};"
        return sql
    # simple aggregation by date
    if "by date" in text_low or "trend" in text_low or "over time" in text_low:
        measure = "revenue" if "revenue" in text_low else "amount"
        sql = f"SELECT date, SUM({measure}) AS total FROM sales GROUP BY date ORDER BY date;"
        return sql
    # fallback: select top columns
    sql = "SELECT * FROM sales LIMIT 100;"
    return sql

def sample_rows_for_sql(sql, max_rows=10):
    # This function returns demo sample rows based on very naive parsing of sql.
    # In real system you'd run the SQL against the user's uploaded DB.
    if "GROUP BY region" in sql:
        rows = [
            {"region":"North","total":12000},
            {"region":"South","total":9500},
            {"region":"East","total":8200},
            {"region":"West","total":7200},
            {"region":"Central","total":6100},
        ]
        return rows[:max_rows]
    if "GROUP BY date" in sql or "GROUP BY date" in sql.lower():
        # generate sample dates
        rows = [{"date": f"2024-0{(i%9)+1}-01", "total": 1000 + i*200} for i in range(1, max_rows+1)]
        return rows
    # default rows
    rows = [{"id": i+1, "date":"2024-01-01", "revenue": round(100 + i*10, 2)} for i in range(max_rows)]
    return rows
