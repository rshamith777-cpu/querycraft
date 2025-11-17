import os
import requests

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

def call_groq_ai(prompt, model="llama3-70b-8192"):
    """
    Free Groq SQL generator using correct model.
    """

    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY not set in environment")

    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {GROQ_API_KEY}",
    }

    body = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an expert SQL generator. "
                    "Return ONLY SQL. No text. No markdown. No ```sql formatting."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.1,
        "max_tokens": 400
    }

    try:
        res = requests.post(url, headers=headers, json=body)
    except Exception as e:
        raise RuntimeError("Network error: " + str(e))

    if res.status_code != 200:
        raise RuntimeError(f"Groq Error {res.status_code}: {res.text}")

    data = res.json()
    sql = data["choices"][0]["message"]["content"]
    sql = sql.replace("```sql", "").replace("```", "").strip()
    return sql
