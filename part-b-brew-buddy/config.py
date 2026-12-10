"""Configuration loader for Brew Buddy.

Loads API credentials and model settings from environment variables (.env).
Never hardcode API keys in source files.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
KB_DIR = PROJECT_ROOT / "kb"
EVAL_DIR = PROJECT_ROOT / "eval"
RESULTS_DIR = PROJECT_ROOT / "results"

# Load variables from project-root .env if present
load_dotenv(PROJECT_ROOT / ".env")


def get_llm_config() -> tuple[str, str]:
    """Return (api_key, model_name) from environment variables.

    Raises:
        ValueError: If LLM_API_KEY or LLM_MODEL is missing or left as placeholder.
    """
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "").strip()

    if not api_key or api_key == "your_api_key_here":
        raise ValueError(
            "LLM_API_KEY is not set. Copy .env.example to .env and set a valid API key."
        )
    if not model or model == "your_model_name_here":
        raise ValueError(
            "LLM_MODEL is not set. Set LLM_MODEL in .env (e.g., gemini-2.5-flash)."
        )

    return api_key, model
