import re

def generate_sql_from_text(text):
    t = text.lower()

    # TOP N
    m = re.search(r"top\s+(\d+)", t)
    if m:
        n = int(m.group(1))
        if "customer" in t:
            return f"""
                SELECT customer_id, SUM(revenue) AS total_revenue
                FROM sales
                GROUP BY customer_id
                ORDER BY total_revenue DESC
                LIMIT {n};
            """
        if "product" in t:
            return f"""
                SELECT product, SUM(revenue) AS total_revenue
                FROM sales
                GROUP BY product
                ORDER BY total_revenue DESC
                LIMIT {n};
            """
        if "region" in t:
            return f"""
                SELECT region, SUM(revenue) AS total_revenue
                FROM sales
                GROUP BY region
                ORDER BY total_revenue DESC
                LIMIT {n};
            """
        return f"SELECT * FROM sales LIMIT {n};"

    # TREND
    if "trend" in t or "over time" in t:
        return """
            SELECT date, SUM(revenue) AS total_revenue
            FROM sales
            GROUP BY date
            ORDER BY date;
        """

    # PRODUCT REVENUE
    if "product" in t and "revenue" in t:
        return """
            SELECT product, SUM(revenue) AS total_revenue
            FROM sales
            GROUP BY product
            ORDER BY total_revenue DESC;
        """

    # REGION REVENUE
    if "region" in t and "revenue" in t:
        return """
            SELECT region, SUM(revenue) AS total_revenue
            FROM sales
            GROUP BY region
            ORDER BY total_revenue DESC;
        """

    # LAST MONTH
    if "last month" in t:
        return """
            SELECT * FROM sales
            WHERE date >= DATE('now', '-30 days');
        """

    return "SELECT * FROM sales LIMIT 50;"


def sample_rows_for_sql(sql, max_rows=10):
    sql_low = sql.lower()

    if "group by product" in sql_low:
        return [{"product": f"Product {i}", "total_revenue": 2000 + i*800} for i in range(1, 6)]

    if "group by customer" in sql_low:
        return [{"customer_id": f"CUST{i}", "total_revenue": 5000 + i*1000} for i in range(1, 6)]

    if "group by region" in sql_low:
        return [
            {"region": "North", "total_revenue": 12000},
            {"region": "South", "total_revenue": 11000},
            {"region": "East", "total_revenue": 9000},
            {"region": "West", "total_revenue": 8000},
        ]

    if "group by date" in sql_low:
        return [{"date": f"2024-01-{i:02d}", "total_revenue": 1000 + i*120} for i in range(1, 8)]

    return [{"id": i, "date": "2024-01-01", "revenue": 100+i*20} for i in range(1, max_rows+1)]
