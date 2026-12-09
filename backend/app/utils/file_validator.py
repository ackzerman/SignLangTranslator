"""Safe file validation and temporary storage utilities for uploaded videos."""

import os
import tempfile
import uuid
from pathlib import Path
from typing import Tuple

from fastapi import UploadFile

from app.config.settings import Settings


class FileValidationError(ValueError):
    """Raised when an uploaded file fails format, size, or emptiness checks."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


def validate_upload_metadata(file: UploadFile, settings: Settings) -> str:
    """Validate filename, extension, and MIME type; return normalized extension."""
    if not file or not file.filename:
        raise FileValidationError("No video file was provided.", status_code=400)

    ext = Path(file.filename).suffix.lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        allowed = ", ".join(settings.ALLOWED_EXTENSIONS)
        raise FileValidationError(
            f"Unsupported video format '{ext or 'unknown'}'. Allowed formats: {allowed}.",
            status_code=415,
        )

    content_type = (file.content_type or "").lower()
    if content_type and content_type not in settings.ALLOWED_MIME_TYPES:
        raise FileValidationError(
            f"Unsupported media type '{content_type}'. Please upload a valid video file.",
            status_code=415,
        )

    return ext


async def save_validated_temp_video(
    file: UploadFile, settings: Settings
) -> Tuple[Path, int]:
    """Stream an UploadFile to a unique temporary file while enforcing size limits.

    Returns:
        Tuple of (temporary_file_path, total_bytes_written).
    """
    ext = validate_upload_metadata(file, settings)
    temp_dir = Path(tempfile.gettempdir()) / "signbridge_uploads"
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_path = temp_dir / f"{uuid.uuid4().hex}{ext}"

    total_bytes = 0
    chunk_size = 1024 * 1024  # 1 MB chunks
    max_bytes = settings.max_upload_size_bytes

    try:
        with open(temp_path, "wb") as out_file:
            while True:
                chunk = await file.read(chunk_size)
                if not chunk:
                    break
                total_bytes += len(chunk)
                if total_bytes > max_bytes:
                    raise FileValidationError(
                        f"Video exceeds the maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
                        status_code=413,
                    )
                out_file.write(chunk)

        if total_bytes == 0:
            raise FileValidationError("Uploaded video file is empty.", status_code=400)

        return temp_path, total_bytes
    except Exception:
        cleanup_temp_file(temp_path)
        raise


def cleanup_temp_file(path: Path) -> None:
    """Safely delete a temporary file if it exists."""
    try:
        if path and path.exists():
            os.remove(path)
    except OSError:
        # Best-effort cleanup; do not mask primary errors
        pass
