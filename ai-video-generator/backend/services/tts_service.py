"""
tts_service.py – Converts narration text to MP3 audio files using gTTS.
"""

from pathlib import Path
from gtts import gTTS
from backend.config import TEMP_DIR


def generate_audio(narration: str, scene_index: int) -> Path:
    """Generate an MP3 file for the given narration and return its path."""
    audio_path = TEMP_DIR / f"scene_{scene_index}.mp3"
    tts = gTTS(text=narration, lang="en", slow=False)
    tts.save(str(audio_path))
    return audio_path
