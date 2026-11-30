"""All settings live here."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

KNOWLEDGE_FILE = ROOT / "data" / "knowledge.txt"
WEB_DIR = ROOT / "web"

CHAT_MODEL = "gemini-3.5-flash-lite"
EMBEDDING_MODEL = "gemini-embedding-2"
COLLECTION_NAME = "cookie_may"

CACHE_TTL = 300  # seconds
SESSION_TTL = 1800
REPORT_TTL = 86400
MAX_HISTORY = 6

REQUIRED_ENV = ("GEMINI_API_KEY", "DATABASE_URL", "REDIS_URL", "WEBHOOK_SECRET")


def env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is missing in the .env file")
    return value
