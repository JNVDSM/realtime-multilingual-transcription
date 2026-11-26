"""Application settings, read from environment variables (or a .env file)."""
import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

# Serverless hosts (Vercel) have a read-only filesystem except /tmp, no long-lived
# process and a small memory budget, so local files and self-hosted models are off.
SERVERLESS = bool(os.environ.get("VERCEL"))
_WRITABLE = "/tmp" if SERVERLESS else "."


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # PostgreSQL in production, e.g. postgresql+psycopg://user:pass@host:5432/db.
    # Falls back to a local SQLite file so the app runs with zero setup.
    database_url: str = f"sqlite:///{_WRITABLE}/transcriptions.db"

    # Gemini Live (cloud). If empty, users can paste their own key in the UI.
    gemini_api_key: str = ""
    gemini_live_model: str = "gemini-3.5-transcribe-live"

    # Self-hosted open-source engine (faster-whisper, runs on this server's CPU).
    whisper_enabled: bool = not SERVERLESS
    whisper_model: str = "small"  # tiny | base | small | medium | large-v3 (small+ for Hindi)
    whisper_preload: bool = not SERVERLESS
    whisper_compute_type: str = "int8"

    default_engine: str = "gemini"

    # Text-to-speech. Piper is the default: unlimited and ~instant. Gemini's free
    # tier allows only 10 voice requests per day per model.
    default_tts_engine: str = "piper"
    # Falls back to the other Gemini TTS model automatically if this one hangs.
    gemini_tts_model: str = "gemini-3.8-flash-lite-tts"  # or gemini-3.8-flash-tts
    piper_enabled: bool = True  # self-hosted open-source voices (Piper)
    piper_voices_dir: str = f"{_WRITABLE}/.cache/piper"
    piper_preload: bool = not SERVERLESS
    piper_max_loaded: int = 3  # voices kept in memory at once (1 on 512 MB servers)


@lru_cache
def get_settings() -> Settings:
    return Settings()
