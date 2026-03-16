"""
Application configuration – loads secrets from .env and defines paths.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the project root (one level up from /backend)
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

# ── API Keys ────────────────────────────────────────────────────────────────
MISTRAL_API_KEY: str = os.getenv("MISTRAL_API_KEY", "")
PEXELS_API_KEY: str = os.getenv("PEXELS_API_KEY", "")
IMAGEMAGICK_BINARY: str = os.getenv("IMAGEMAGICK_BINARY", r"C:\Program Files\ImageMagick-7.1.1-Q16-HDRI\magick.exe")

# ── Directory Paths ─────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent
TEMP_DIR = BASE_DIR / "temp"
OUTPUT_DIR = BASE_DIR / "output" / "videos"

# Ensure directories exist on import
TEMP_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ── Mistral Settings ────────────────────────────────────────────────────────
MISTRAL_MODEL = "mistral-small-latest"
MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"

# ── Pexels Settings ─────────────────────────────────────────────────────────
PEXELS_SEARCH_URL = "https://api.pexels.com/videos/search"
