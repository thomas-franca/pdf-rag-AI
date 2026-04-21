from fastapi import APIRouter

from app.core.config import get_settings
from app.services.ollama import is_ollama_available

router = APIRouter()


@router.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ollama")
def ollama_healthcheck() -> dict[str, object]:
    settings = get_settings()
    return {
        "available": is_ollama_available(),
        "base_url": settings.ollama_base_url,
        "model": settings.ollama_model,
    }
