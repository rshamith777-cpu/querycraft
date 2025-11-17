"""
Simple wrapper to call Google Generative API using your API key.
Make sure you set GOOGLE_API_KEY in environment or config.
This is a minimal example using REST. Adjust model endpoint if needed.
"""

import os
import requests
import json
from config import Config

GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", Config.GOOGLE_API_KEY)

def call_google_generate(prompt, max_tokens=256):
    """
    Sends prompt to Google Generative API (text-bison) — adjust endpoint if using other models.
    Returns generated text (string).
    """
    if not GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY not set in environment")

    # Example using the Text-Bison (or generative) REST API endpoint.
    # Replace model name/endpoint according to the Google GenAI product you're using.
    url = "https://generative.googleapis.com/v1beta2/models/text-bison-001:generate"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {GOOGLE_API_KEY}"
    }
    payload = {
        "prompt": {
            "text": prompt
        },
        "temperature": 0.1,
        "maxOutputTokens": max_tokens
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=20)
    if resp.status_code != 200:
        raise RuntimeError(f"Google API returned {resp.status_code}: {resp.text}")
    data = resp.json()
    # Extract text depending on API response structure
    # for v1beta2 may be data['candidates'][0]['output'] or similar
    # We'll attempt a couple of keys
    text = None
    if "candidates" in data and isinstance(data["candidates"], list) and data["candidates"]:
        text = data["candidates"][0].get("output", "")
    elif "result" in data and "content" in data["result"]:
        text = data["result"]["content"][0].get("text", "")
    else:
        # as fallback, stringified JSON
        text = json.dumps(data)
    return text
