import os
import re
import shutil
import logging
from datetime import datetime
from typing import Optional, Dict, Any

logger = logging.getLogger("yt_manager")

MODULES_DIR = os.path.dirname(os.path.abspath(__file__))
BOT_ROOT = os.path.abspath(os.path.join(MODULES_DIR, ".."))
COOKIE_FILE_NAME = "youtube_cookies.txt"
ALT_COOKIE_FILE_NAME = "cookies.txt"

COOKIE_PATH = os.path.join(BOT_ROOT, COOKIE_FILE_NAME)
ALT_COOKIE_PATH = os.path.join(BOT_ROOT, ALT_COOKIE_FILE_NAME)

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/128.0.0.0 Safari/537.36"
)


def get_cookies_path() -> Optional[str]:
    """Returns the absolute path to cookies.txt if it exists and is not empty."""
    for p in [COOKIE_PATH, ALT_COOKIE_PATH]:
        if os.path.isfile(p) and os.path.getsize(p) > 20:
            return os.path.abspath(p)
    return None


def has_cookies() -> bool:
    """Returns True if a valid YouTube cookies file is installed."""
    return get_cookies_path() is not None


def get_cookies_status() -> Dict[str, Any]:
    """Returns metadata about the active cookies file."""
    path = get_cookies_path()
    if not path:
        return {"exists": False, "size": 0, "path": "", "updated_at": "", "lines": 0}

    size = os.path.getsize(path)
    mtime = datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d %H:%M:%S")
    lines = 0
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            lines = sum(1 for line in f if line.strip() and not line.startswith("#"))
    except Exception:
        pass

    return {
        "exists": True,
        "size": size,
        "path": path,
        "updated_at": mtime,
        "lines": lines
    }


def save_cookies_text(content: str) -> bool:
    """Saves raw Netscape cookie content to youtube_cookies.txt and cookies.txt."""
    content = content.strip()
    if not content:
        return False
    try:
        with open(COOKIE_PATH, "w", encoding="utf-8") as f:
            f.write(content + "\n")
        with open(ALT_COOKIE_PATH, "w", encoding="utf-8") as f:
            f.write(content + "\n")
        logger.info(f"✓ YouTube cookies saved to {COOKIE_PATH} ({len(content)} chars)")
        return True
    except Exception as e:
        logger.error(f"Failed to write cookies file: {e}")
        return False


def save_cookies_from_file(source_file: str) -> bool:
    """Copies uploaded cookies file to youtube_cookies.txt and cookies.txt."""
    if not os.path.isfile(source_file):
        return False
    try:
        shutil.copyfile(source_file, COOKIE_PATH)
        shutil.copyfile(source_file, ALT_COOKIE_PATH)
        logger.info(f"✓ Copied cookies file from {source_file} to {COOKIE_PATH}")
        return True
    except Exception as e:
        logger.error(f"Failed to copy cookies file: {e}")
        return False


def delete_cookies() -> bool:
    """Deletes existing cookies files."""
    deleted = False
    for p in [COOKIE_PATH, ALT_COOKIE_PATH]:
        if os.path.isfile(p):
            try:
                os.remove(p)
                deleted = True
            except Exception:
                pass
    return deleted


def is_youtube_url(url: str) -> bool:
    """Checks whether the given URL is a YouTube link."""
    if not url:
        return False
    u = url.lower().strip()
    return any(k in u for k in [
        "youtube.com",
        "youtu.be",
        "youtube-nocookie.com",
        "music.youtube.com"
    ])


def build_yt_dlp_flags(url: str) -> str:
    """
    Returns extra yt-dlp arguments specifically optimized for YouTube:
    - --cookies if available
    - optimized android/web player clients to bypass bot blocks
    - custom user agent
    """
    flags = []
    
    # 1. Attach cookies if present
    c_path = get_cookies_path()
    if c_path:
        flags.append(f'--cookies "{c_path}"')

    # 2. Add YouTube specific extractor args and user agent
    if is_youtube_url(url):
        flags.append(f'--user-agent "{DEFAULT_USER_AGENT}"')
        flags.append('--extractor-args "youtube:player_client=android,web"')
        flags.append('--no-check-certificates')
        flags.append('--geo-bypass')

    return " " + " ".join(flags) if flags else ""


def build_yt_format_string(quality: str) -> str:
    """Constructs robust yt-dlp format string for YouTube videos."""
    q = (quality or "").strip().lower()
    if q in ("best", "un", "1080", "1080p"):
        return "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best"
    elif q in ("720", "720p"):
        return "bestvideo[height<=720]+bestaudio/best[height<=720]/best"
    elif q in ("480", "480p"):
        return "bestvideo[height<=480]+bestaudio/best[height<=480]/best"
    elif q in ("360", "360p"):
        return "bestvideo[height<=360]+bestaudio/best[height<=360]/best"
    elif q in ("240", "240p"):
        return "bestvideo[height<=240]+bestaudio/best[height<=240]/best"
    elif q.isdigit():
        return f"bestvideo[height<={q}]+bestaudio/best[height<={q}]/best"
    return "bestvideo+bestaudio/best"
