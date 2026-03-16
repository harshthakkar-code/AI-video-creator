"""
editor_service.py – Adds subtitles to clips and merges them into one final video.
"""

import textwrap
from pathlib import Path
from moviepy.editor import (
    VideoFileClip,
    TextClip,
    CompositeVideoClip,
    concatenate_videoclips,
)

from backend.config import OUTPUT_DIR, TEMP_DIR


def _add_subtitles(clip_path: Path, narration: str, scene_index: int) -> VideoFileClip:
    """Overlay word-wrapped subtitle text on the bottom of the clip."""
    video = VideoFileClip(str(clip_path))

    # Wrap narration for portrait (narrower width)
    wrapped = "\n".join(textwrap.wrap(narration, width=30))

    txt_clip = (
        TextClip(
            wrapped,
            fontsize=32,
            color="white",
            font="Arial-Bold",
            stroke_color="black",
            stroke_width=2.0,
            method="caption",
            size=(video.w - 100, None),
            align="center",
        )
        .set_position(("center", video.h - 300))
        .set_duration(video.duration)
    )

    composite = CompositeVideoClip([video, txt_clip])
    return composite


def merge_scenes(clip_paths: list[Path], narrations: list[str]) -> Path:
    """
    Add subtitles to each clip, concatenate them, and export the final video.
    Returns the path to the final MP4.
    """
    composites = []
    for idx, (cp, narration) in enumerate(zip(clip_paths, narrations)):
        composites.append(_add_subtitles(cp, narration, idx))

    final = concatenate_videoclips(composites, method="compose")

    output_path = OUTPUT_DIR / "generated_video.mp4"
    final.write_videofile(
        str(output_path),
        codec="libx264",
        audio_codec="aac",
        fps=24,
        logger=None,
    )

    # Cleanup composites
    for c in composites:
        c.close()
    final.close()

    return output_path
