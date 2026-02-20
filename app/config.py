"""Load configuration from environment."""
import os
from pathlib import Path

# Load .env from project root if present
_env_path = Path(__file__).resolve().parent.parent / ".env"
if _env_path.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(_env_path)
    except ImportError:
        pass

DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///safety.db")
USE_STUB_DETECTOR: bool = os.getenv("USE_STUB_DETECTOR", "false").lower() in ("true", "1", "yes")
MODEL_VERSION: str = os.getenv("MODEL_VERSION", "0.1.0")

# Optional: future API keys for external LLM/moderation
# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
