"""
video_service.py – Downloads a Pexels video, trims it to match audio duration,
and attaches the narration audio track.
"""

from pathlib import Path
from moviepy.editor import VideoFileClip, AudioFileClip

from backend.config import TEMP_DIR
from backend.services.pexels_service import search_video
from backend.utils.downloader import download_file


def prepare_clip(scene: dict, scene_index: int, audio_path: Path) -> Path:
    """
    1. Search Pexels for the visual_query and variations.
    2. Download the best scored HD video.
    3. Trim / loop it to match audio duration.
    4. Set the narration audio.
    5. Write a temp clip and return its path.
    """
    visual_query = scene.get("visual_query", "modern technology")

    video_url = search_video(visual_query, scene_index)
    if not video_url:
        raise RuntimeError(f"Could not find any suitable Pexels video for scene {scene_index}")

    raw_video_path = TEMP_DIR / f"raw_scene_{scene_index}.mp4"
    download_file(video_url, raw_video_path)

    audio_clip = AudioFileClip(str(audio_path))
    audio_duration = audio_clip.duration

    video_clip = VideoFileClip(str(raw_video_path))

    # If the stock video is shorter than the audio, loop it
    if video_clip.duration < audio_duration:
        video_clip = video_clip.loop(duration=audio_duration)
    else:
        video_clip = video_clip.subclip(0, audio_duration)

    # Resize and crop to 720x1280 (Portrait 9:16)
    # If the video is landscape, we crop the center 9:16 area
    target_w, target_h = 720, 1280
    
    # Calculate aspect ratios
    video_ratio = video_clip.w / video_clip.h
    target_ratio = target_w / target_h

    if video_ratio > target_ratio:
        # Video is wider than target – crop sides
        new_w = int(video_clip.h * target_ratio)
        video_clip = video_clip.crop(x_center=video_clip.w/2, width=new_w)
    elif video_ratio < target_ratio:
        # Video is narrower than target – crop top/bottom
        new_h = int(video_clip.w / target_ratio)
        video_clip = video_clip.crop(y_center=video_clip.h/2, height=new_h)

    video_clip = video_clip.resize(width=target_w)

    # Attach narration
    video_clip = video_clip.set_audio(audio_clip)

    trimmed_path = TEMP_DIR / f"clip_{scene_index}.mp4"
    video_clip.write_videofile(
        str(trimmed_path),
        codec="libx264",
        audio_codec="aac",
        fps=24,
        logger=None,
    )

    # Cleanup
    video_clip.close()
    audio_clip.close()

    return trimmed_path
