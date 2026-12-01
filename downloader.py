import os, tempfile, asyncio
from yt_dlp import YoutubeDL
from config import DOWNLOAD_DIR

ALLOWED = ("youtube.com", "youtu.be", "instagram.com", "tiktok.com")
def _download(url):
    if not url.startswith(("https://", "http://")) or not any(d in url.lower() for d in ALLOWED):
        return None, "Tautan tidak dikenali atau domain tidak didukung."
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    opts = {
        "outtmpl": os.path.join(DOWNLOAD_DIR, "%(id)s.%(ext)s"),
        "format": "best[filesize<45M]/best",
        "noplaylist": True, "quiet": True, "no_warnings": True,
        "restrictfilenames": True, "max_filesize": 45 * 1024 * 1024,
    }
    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            path = ydl.prepare_filename(info)
            if not os.path.exists(path):
                base, _ = os.path.splitext(path)
                candidates = [os.path.join(DOWNLOAD_DIR, f) for f in os.listdir(DOWNLOAD_DIR) if f.startswith(os.path.basename(base))]
                path = candidates[0] if candidates else path
            if os.path.exists(path): return path, "OK"
            return None, "Media tidak tersedia atau format tidak dapat diunduh."
    except Exception as e:
        return None, f"Unduhan gagal: {str(e)[:250]}"
async def download_media(url):
    return await asyncio.to_thread(_download, url)
