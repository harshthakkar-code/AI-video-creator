"""
main.py – FastAPI application entry-point.

Run with:  uvicorn backend.main:app --reload
"""

import glob
import shutil
import logging
from pathlib import Path

# Fix for MoviePy compatibility with Pillow 10+
import PIL.Image
if not hasattr(PIL.Image, 'ANTIALIAS'):
    PIL.Image.ANTIALIAS = PIL.Image.LANCZOS

from moviepy.config import change_settings
from backend.config import TEMP_DIR, OUTPUT_DIR, IMAGEMAGICK_BINARY

# Tell MoviePy where ImageMagick is
change_settings({"IMAGEMAGICK_BINARY": IMAGEMAGICK_BINARY})

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from backend.config import TEMP_DIR, OUTPUT_DIR
from backend.services.script_service import generate_script
from backend.services.tts_service import generate_audio
from backend.services.video_service import prepare_clip
from backend.services.editor_service import merge_scenes

# ── Logging ─────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s")
logger = logging.getLogger(__name__)

# ── App setup ───────────────────────────────────────────────────────────────
app = FastAPI(title="AI Video Generator", version="1.0.0")

# Allow the frontend (served from a different port / origin) to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve generated videos as static files
app.mount("/output/videos", StaticFiles(directory=str(OUTPUT_DIR)), name="videos")

# Serve the frontend
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="frontend")


# ── Request / Response models ───────────────────────────────────────────────
class GenerateRequest(BaseModel):
    prompt: str


class GenerateResponse(BaseModel):
    video_url: str


# ── Endpoints ───────────────────────────────────────────────────────────────
@app.get("/")
async def serve_frontend():
    """Serve the frontend index.html at the root."""
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.post("/generate-video", response_model=GenerateResponse)
async def generate_video(req: GenerateRequest):
    """
    Full pipeline:
      1. Generate script via Mistral
      2. TTS for each scene
      3. Download & trim Pexels videos
      4. Add subtitles & merge
      5. Return video URL
    """
    prompt = req.prompt.strip()
    if not prompt:
        raise HTTPException(status_code=400, detail="Prompt cannot be empty.")

    try:
        # ── Clean temp folder ───────────────────────────────────────────
        _clean_temp()

        # ── Step 1: Generate script ─────────────────────────────────────
        logger.info("Step 1/6 – Generating script for: %s", prompt)
        script = generate_script(prompt)
        scenes = script["scenes"]
        logger.info("  → %d scenes generated", len(scenes))

        # ── Step 2: TTS ─────────────────────────────────────────────────
        logger.info("Step 2/6 – Generating narration audio")
        audio_paths = []
        for idx, scene in enumerate(scenes):
            ap = generate_audio(scene["narration"], idx)
            audio_paths.append(ap)
            logger.info("  → Audio %d saved (%s)", idx, ap.name)

        # ── Step 3 & 4: Download / trim / attach audio ──────────────────
        logger.info("Step 3/6 – Downloading & preparing video clips")
        clip_paths = []
        for idx, scene in enumerate(scenes):
            cp = prepare_clip(scene, idx, audio_paths[idx])
            clip_paths.append(cp)
            logger.info("  → Clip %d ready (%s)", idx, cp.name)

        # ── Step 5 & 6: Subtitles + merge ───────────────────────────────
        logger.info("Step 4/6 – Adding subtitles & merging scenes")
        narrations = [s["narration"] for s in scenes]
        final_path = merge_scenes(clip_paths, narrations)
        logger.info("Step 5/6 – Final video exported → %s", final_path)

        # ── Step 7: Return URL ──────────────────────────────────────────
        video_url = f"/output/videos/{final_path.name}"
        logger.info("Step 6/6 – Done! Video URL: %s", video_url)

        return GenerateResponse(video_url=video_url)

    except Exception as exc:
        logger.exception("Pipeline failed")
        raise HTTPException(status_code=500, detail=str(exc))


# ── Helpers ─────────────────────────────────────────────────────────────────
def _clean_temp():
    """Remove leftover files from previous runs."""
    for f in glob.glob(str(TEMP_DIR / "*")):
        try:
            Path(f).unlink()
        except OSError:
            pass
