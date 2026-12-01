import asyncio, re
from yt_dlp import YoutubeDL

PASSWORD_PATTERNS = [
    re.compile(r"(?i)(?:password|pass|pwd|kata sandi|sandi)\s*[:：=\-]\s*[\"\']?([A-Za-z0-9!@#$%^&*()_+\-={}\[\]:;,.?]{3,64})"),
]
def _scan(url):
    if "youtu" not in url.lower(): return "Kirim tautan YouTube yang valid."
    opts={"skip_download":True,"writesubtitles":True,"writeautomaticsub":True,"subtitleslangs":["id","en"],"quiet":True,"no_warnings":True}
    try:
        with YoutubeDL(opts) as ydl:
            info=ydl.extract_info(url, download=False)
        sources=[]
        desc=info.get("description") or ""
        sources.append(("Deskripsi",desc))
        # yt-dlp metadata exposes subtitle URLs, but downloading them is intentionally not attempted here.
        for label, content in sources:
            for pattern in PASSWORD_PATTERNS:
                m=pattern.search(content)
                if m:
                    return f"✅ Kandidat password yang tertulis eksplisit ditemukan: `{m.group(1)}`\\nSumber: {label}\\nTimestamp: tidak tersedia pada deskripsi. Verifikasi manual sebelum digunakan."
        subs=info.get("subtitles") or {}
        auto=info.get("automatic_captions") or {}
        if subs or auto:
            return "Belum menemukan password eksplisit di deskripsi. Subtitle tersedia, tetapi pemindaian isi subtitle belum didukung dalam build ini. Tidak ada password yang ditebak."
        return "Tidak ditemukan password eksplisit di deskripsi dan tidak ada subtitle publik yang terdeteksi. Bot tidak menebak."
    except Exception as e:
        return "Gagal membaca metadata video: " + str(e)[:220]
async def find_public_password(url):
    return await asyncio.to_thread(_scan,url)
