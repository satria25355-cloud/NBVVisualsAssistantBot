import os
from dotenv import load_dotenv
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN", "").strip()
MAX_DOWNLOAD_MB = int(os.getenv("MAX_DOWNLOAD_MB", "45"))
DOWNLOAD_DIR = os.getenv("DOWNLOAD_DIR", "/tmp/nbv_downloads")
AI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
