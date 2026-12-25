from os import environ
from pathlib import Path
from dotenv import load_dotenv
import streamlit as st

PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / ".env")


def _get_secrets():
    """Return st.secrets when available, otherwise an empty dict."""
    try:
        return st.secrets
    except Exception:
        return {}


def get_secret(key: str) -> str:
    """Fetch a top-level secret from st.secrets, falling back to environment variables."""
    secrets = _get_secrets()
    if key in secrets:
        return secrets[key]
    return environ[key]


def get_role_config(role: str) -> dict:
    """Resolve api_key, base_url, and model for a role ('REPR', 'EMBED', or 'SUMM').

    Uses Streamlit TOML provider pointers when configured:
        REPR_PROVIDER = "groq"
        REPR_MODEL = "qwen/qwen3.8-27b"

        [groq]
        api_key = "..."
        base_url = "https://api.groq.com/openai/v1"

    Falls back to flat environment variables (e.g. REPR_API_KEY, REPR_BASE_URL,
    REPR_MODEL) when no provider pointer is set.
    """
    role = role.upper()
    secrets = _get_secrets()

    provider_key = f"{role}_PROVIDER"
    model_key = f"{role}_MODEL"

    provider_name = secrets.get(provider_key) or environ.get(provider_key)
    if provider_name:
        provider = secrets[provider_name]
        return {
            "api_key": provider["api_key"],
            "base_url": provider["base_url"],
            "model": secrets.get(model_key) or environ.get(model_key) or provider.get("model"),
        }

    return {
        "api_key": get_secret(f"{role}_API_KEY"),
        "base_url": get_secret(f"{role}_BASE_URL"),
        "model": get_secret(model_key),
    }
