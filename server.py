from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
import os
import json

app = Flask(__name__)
CORS(app)  # allows your browser (index.html) to call this backend

# Create OpenAI client using your API key from environment variable
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@app.post("/interpret")
def interpret():
    data = request.get_json() or {}
    text = data.get("text", "")

    prompt = f"""
Interpret this food description and return JSON only.
Fields:
- normalizedQuery: a short, clean food name (e.g. "raw chicken breast")
- quantity: a number (e.g. 2 for "two chicken breasts")

User said: "{text}"
Return ONLY valid JSON, no explanation.
"""

    ai = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    raw = ai.choices[0].message.content.strip()

    # Try to parse the AI response as JSON
    try:
        parsed = json.loads(raw)
    except Exception:
        parsed = {
            "normalizedQuery": text,
            "quantity": 1
        }

    normalized = parsed.get("normalizedQuery", text)
    quantity = parsed.get("quantity", 1)

    return jsonify({
        "normalizedQuery": normalized,
        "quantity": quantity
    })

if __name__ == "__main__":
    # Runs on http://localhost:5000
    app.run(host="0.0.0.0", port=5000, debug=True)
