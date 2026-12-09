"""FastAPI application entrypoint for SignBridge."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import get_settings
from app.ml.model_loader import ModelManager
from app.routes.health import router as health_router
from app.routes.translate import router as translate_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the ML model once on startup and release resources on shutdown."""
    settings = get_settings()
    manager = ModelManager(settings)
    manager.initialize()

    app.state.settings = settings
    app.state.model_manager = manager
    yield


def create_app() -> FastAPI:
    """Create and configure the SignBridge FastAPI application."""
    settings = get_settings()
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="SignBridge — AI-Powered Sign Language to English Translation API",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    app.include_router(health_router)
    app.include_router(translate_router)

    return app


app = create_app()
