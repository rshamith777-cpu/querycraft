import requests
import os

API_KEY = os.environ.get("GOOGLE_API_KEY")

if not API_KEY:
    print("❌ GOOGLE_API_KEY not set")
    exit()

url = "https://generativelanguage.googleapis.com/v1beta/models/text-bison-001:generate?key=" + API_KEY

payload = {
    "prompt": {"text": "Hello from test"}
}

res = requests.post(url, json=payload)

print("Status:", res.status_code)
print("Response:", res.text)
