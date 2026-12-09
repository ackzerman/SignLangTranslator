"""Video upload, language listing, and sign language translation endpoints."""

import logging
import time
from typing import List, Optional

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel

from app.config.settings import SUPPORTED_LANGUAGES
from app.ml.inference import LowConfidenceError, run_inference_pipeline
from app.utils.file_validator import (
    FileValidationError,
    cleanup_temp_file,
    save_validated_temp_video,
)
from app.utils.video_processor import VideoProcessingError, extract_video_frames

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Translation"])


class LanguageOption(BaseModel):
    code: str
    name: str
    native_name: str


class LanguagesResponse(BaseModel):
    languages: List[LanguageOption]


class TranslateResponse(BaseModel):
    success: bool
    translation: str
    english_translation: Optional[str] = None
    target_language: str = "en"
    glosses: List[str] = []
    confidence: Optional[float] = None
    processing_time: float
    model: str


@router.get("/languages", response_model=LanguagesResponse)
async def list_supported_languages() -> LanguagesResponse:
    """Return all supported output translation languages."""
    return LanguagesResponse(
        languages=[
            LanguageOption(
                code=code,
                name=meta["name"],
                native_name=meta["native_name"],
            )
            for code, meta in SUPPORTED_LANGUAGES.items()
        ]
    )


@router.post("/translate", response_model=TranslateResponse)
async def translate_video(
    request: Request,
    video: UploadFile = File(..., description="Sign language video file (MP4, MOV, AVI, WebM)"),
    target_language: str = Form("en", description="Target output language code (e.g., en, hi, ta, te)"),
) -> TranslateResponse:
    """Validate an uploaded sign language video, run ML inference, and return translated text."""
    settings = request.app.state.settings
    manager = request.app.state.model_manager
    start_time = time.perf_counter()
    temp_path = None

    lang_code = (target_language or "en").lower().strip()
    if lang_code not in SUPPORTED_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported target language '{target_language}'.",
        )

    try:
        temp_path, _ = await save_validated_temp_video(video, settings)

        if not manager.is_ready or manager.model is None:
            raise HTTPException(
                status_code=503,
                detail=(
                    "The sign language recognition model is not currently loaded. "
                    "Please check server configuration and try again."
                ),
            )

        extracted = await run_in_threadpool(extract_video_frames, temp_path)
        result = await run_in_threadpool(
            run_inference_pipeline,
            manager.model,
            extracted.frames,
            manager.translator,
            lang_code,
            manager.multilingual_translator,
        )

        elapsed = round(time.perf_counter() - start_time, 2)
        return TranslateResponse(
            success=True,
            translation=result.translation,
            english_translation=result.english_translation,
            target_language=result.target_language,
            glosses=result.glosses,
            confidence=result.confidence,
            processing_time=elapsed,
            model=result.model_name,
        )

    except HTTPException:
        raise
    except FileValidationError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    except VideoProcessingError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LowConfidenceError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Unexpected error during video translation: %s", exc)
        raise HTTPException(
            status_code=500,
            detail="An internal error occurred while processing the video. Please try again.",
        ) from exc
    finally:
        if temp_path is not None:
            cleanup_temp_file(temp_path)
