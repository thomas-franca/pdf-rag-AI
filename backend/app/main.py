from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.base import Base
from app.db.session import engine
from app.models import chunk, document, question_log  # noqa: F401


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.app_env)

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Ask questions about PDF documents using retrieval-augmented generation.",
    )

    Base.metadata.create_all(bind=engine)
    app.include_router(api_router)
    return app


app = create_app()
