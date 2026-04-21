import logging

import requests

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def _ollama_url(path: str) -> str:
    settings = get_settings()
    return f"{settings.ollama_base_url.rstrip('/')}{path}"


def is_ollama_available() -> bool:
    settings = get_settings()
    try:
        response = requests.get(_ollama_url("/api/tags"), timeout=3)
        response.raise_for_status()
    except requests.RequestException:
        return False

    models = response.json().get("models", [])
    if not models:
        return True

    names = {model.get("name", "").split(":")[0] for model in models}
    configured_name = settings.ollama_model.split(":")[0]
    return configured_name in names


def generate_with_ollama(prompt: str, system: str | None = None) -> str | None:
    settings = get_settings()
    payload: dict[str, object] = {
        "model": settings.ollama_model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_ctx": 8192,
        },
    }
    if system:
        payload["system"] = system

    try:
        response = requests.post(
            _ollama_url("/api/generate"),
            json=payload,
            timeout=settings.ollama_timeout_seconds,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        logger.info("Ollama generation unavailable: %s", exc)
        return None

    output = response.json().get("response", "")
    if not isinstance(output, str) or not output.strip():
        return None
    return output.strip()


def trim_context(text: str) -> str:
    max_chars = get_settings().ollama_max_context_chars
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0]
