"""
downloader.py – Downloads a file from a URL to a local path.
"""

import requests
from pathlib import Path


def download_file(url: str, dest: Path) -> Path:
    """Stream-download *url* to *dest* and return the path."""
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
    return dest
