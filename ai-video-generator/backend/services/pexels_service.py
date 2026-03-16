"""
pexels_service.py – Advanced stock video search with query variations and selection scoring.
"""

import logging
import requests
from backend.config import PEXELS_API_KEY, PEXELS_SEARCH_URL

logger = logging.getLogger(__name__)

# Fallback categories for when specific queries fail
GENERIC_FALLBACKS = [
    "working on computer",
    "modern workspace",
    "technology setup",
    "using laptop",
    "nature landscape",
    "abstract technology"
]

def search_video(visual_query: str, scene_index: int = 0) -> str | None:
    """
    Orchestrates the search for a scene clip.
    Tries the visual_query, its variations, and finally fallbacks.
    """
    # 1. Generate variations specifically for tutorials
    queries = [
        visual_query,
        f"{visual_query} screen",
        f"computer {visual_query}",
        f"software {visual_query}",
        visual_query.split(' ')[-1] + " interface" # Try the last word + interface
    ]
    
    # 2. Try variations
    for q in queries:
        logger.info(f"Scene {scene_index}: Searching Pexels for query: '{q}'")
        video_url = _fetch_and_score_video(q)
        if video_url:
            return video_url

    # 3. Try fallbacks if still nothing
    logger.warning(f"Scene {scene_index}: No results for primary queries. Trying fallbacks...")
    for f in GENERIC_FALLBACKS:
        logger.info(f"Scene {scene_index}: Searching fallback: '{f}'")
        video_url = _fetch_and_score_video(f)
        if video_url:
            return video_url

    return None

def _fetch_and_score_video(query: str) -> str | None:
    """
    Calls Pexels API, loops through multiple results, scores them,
    and returns the best HD file link.
    """
    if not PEXELS_API_KEY:
        raise RuntimeError("PEXELS_API_KEY is not set in .env")

    headers = {"Authorization": PEXELS_API_KEY}
    params = {
        "query": query,
        "per_page": 5,
        "orientation": "portrait"
    }

    try:
        resp = requests.get(PEXELS_SEARCH_URL, headers=headers, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        logger.error(f"Pexels API request failed for '{query}': {e}")
        return None

    videos = data.get("videos", [])
    if not videos:
        return None

    for video in videos:
        # Check scoring conditions
        duration = video.get("duration", 0)
        
        # Rule: Prefer duration between 5 and 15 seconds
        if not (5 <= duration <= 25): # Relaxed upper bound slightly for more variety
            continue

        # Extract the HD video file
        video_files = video.get("video_files", [])
        best_link = None
        
        for vf in video_files:
            # Check for HD quality
            if vf.get("quality") == "hd":
                # Check resolution (min 720p)
                width = vf.get("width", 0)
                height = vf.get("height", 0)
                if width >= 1280 or height >= 720:
                    best_link = vf.get("link")
                    break

        if best_link:
            logger.info(f"  → Selected video duration: {duration}s | Resolution: {width}x{height}")
            return best_link

    return None
