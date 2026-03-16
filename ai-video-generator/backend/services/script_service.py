"""
script_service.py – Calls the Mistral API to generate a structured video script.
"""

import json
import requests
from backend.config import MISTRAL_API_KEY, MISTRAL_API_URL, MISTRAL_MODEL


SYSTEM_PROMPT = """You are a professional technical tutorial scriptwriter.
Your goal is to create a detailed, step-by-step 5-scene tutorial for a given topic.

Strict Structure:
1. Scene 1: Introduction (Show the main interface or website).
2. Scene 2: The "How-to" start (Searching or clicking the main action button).
3. Scene 3: The process/action (Downloading, configuring, or connecting).
4. Scene 4: The installation/setup (Waiting for progress or adjusting settings).
5. Scene 5: The result (Showing the successful setup or finished product).

Rules:
- Narration: Must be clear, instructional, and concise.
- Visual Query: Must be a specific search query for stock footage that represents that EXACT step.
- For software topics, use queries like: "typing on browser", "website interface", "clicking download button", "progress bar", "app dashboard".
- For hardware topics, use queries like: "unboxing product", "plugging in cable", "hardware interface", "green success LED".

Output schema (JSON only):
{
  "scenes": [
    {
      "narration": "...",
      "visual_query": "..."
    }
  ]
}"""


def generate_script(prompt: str) -> dict:
    """Call Mistral and return the parsed scene list."""
    if not MISTRAL_API_KEY:
        raise RuntimeError("MISTRAL_API_KEY is not set in .env")

    headers = {
        "Authorization": f"Bearer {MISTRAL_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MISTRAL_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Create a video script about: {prompt}"},
        ],
        "temperature": 0.7,
        "response_format": {"type": "json_object"},
    }

    response = requests.post(MISTRAL_API_URL, headers=headers, json=payload, timeout=60)
    response.raise_for_status()

    raw = response.json()["choices"][0]["message"]["content"]

    # Strip possible markdown fences just in case
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
    if raw.endswith("```"):
        raw = raw.rsplit("```", 1)[0]

    script = json.loads(raw.strip())

    if "scenes" not in script or not isinstance(script["scenes"], list):
        raise ValueError("Mistral response missing 'scenes' array")

    return script
