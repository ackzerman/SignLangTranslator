"""Health check endpoint for SignBridge."""

from fastapi import APIRouter, Request
from pydantic import BaseModel

router = APIRouter(prefix="/api", tags=["Health"])


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    architecture: str
    device: str


@router.get("/health", response_model=HealthResponse)
async def health_check(request: Request) -> HealthResponse:
    """Return backend health and actual model initialization status."""
    manager = request.app.state.model_manager
    return HealthResponse(
        status="healthy",
        model_loaded=manager.is_ready,
        architecture=(
            manager.model.architecture_name
            if manager.model is not None
            else manager.settings.MODEL_ARCHITECTURE
        ),
        device=str(manager.device),
    )
