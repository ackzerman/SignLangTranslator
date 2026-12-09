"""Environment-driven configuration for the SignBridge backend."""

from functools import lru_cache
from pathlib import Path
from typing import Dict, List

from pydantic_settings import BaseSettings, SettingsConfigDict


SUPPORTED_LANGUAGES: Dict[str, Dict[str, str]] = {
    "en": {"name": "English", "native_name": "English", "nllb_code": "eng_Latn"},
    "hi": {"name": "Hindi", "native_name": "हिन्दी", "nllb_code": "hin_Deva"},
    "ta": {"name": "Tamil", "native_name": "தமிழ்", "nllb_code": "tam_Taml"},
    "te": {"name": "Telugu", "native_name": "తెలుగు", "nllb_code": "tel_Telu"},
    "kn": {"name": "Kannada", "native_name": "ಕನ್ನಡ", "nllb_code": "kan_Knda"},
    "ml": {"name": "Malayalam", "native_name": "മലയാളം", "nllb_code": "mal_Mlym"},
    "bn": {"name": "Bengali", "native_name": "বাংলা", "nllb_code": "ben_Beng"},
    "mr": {"name": "Marathi", "native_name": "मराठी", "nllb_code": "mar_Deva"},
    "gu": {"name": "Gujarati", "native_name": "ગુજરાતી", "nllb_code": "guj_Gujr"},
    "pa": {"name": "Punjabi", "native_name": "ਪੰਜਾਬੀ", "nllb_code": "pan_Guru"},
    "ur": {"name": "Urdu", "native_name": "اردو", "nllb_code": "urd_Arab"},
}


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    APP_NAME: str = "SignBridge API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Model selection & paths
    MODEL_ARCHITECTURE: str = "videomae_sign"
    HF_MODEL_ID: str = "Shawon16/VideoMAE_base_wlasl100_upto_avg"
    MULTILINGUAL_TRANSLATOR_MODEL: str = "facebook/nllb-200-distilled-600M"
    CHECKPOINT_PATH: str = "models/best_how2sign_continuous_model.pt"
    PHOENIX_LOCAL_ASSETS: str = "models/phoenix_assets"
    PHOENIX_MODEL_FAMILY: str = "Transformer"
    PHOENIX_CHECKPOINT_NAME: str = "transformer"
    PHOENIX_DECODER: str = "Gloss-only reranker"
    DEVICE: str = "auto"

    # Preprocessing & temporal sampling
    INPUT_WIDTH: int = 224
    INPUT_HEIGHT: int = 224
    NUM_FRAMES: int = 16
    MAX_CLIPS: int = 4
    MIN_CONFIDENCE_THRESHOLD: float = 0.005

    # Upload validation & CORS
    MAX_UPLOAD_SIZE_MB: int = 100
    ALLOWED_EXTENSIONS: List[str] = [".mp4", ".mov", ".avi", ".webm"]
    ALLOWED_MIME_TYPES: List[str] = [
        "video/mp4",
        "video/quicktime",
        "video/x-msvideo",
        "video/avi",
        "video/webm",
        "application/octet-stream",  # fallback when browser omits video MIME
    ]
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def max_upload_size_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    @property
    def resolved_checkpoint_path(self) -> Path:
        path = Path(self.CHECKPOINT_PATH)
        if not path.is_absolute():
            backend_root = Path(__file__).resolve().parents[2]
            path = backend_root / path
        return path

    @property
    def resolved_phoenix_assets_dir(self) -> Path:
        path = Path(self.PHOENIX_LOCAL_ASSETS)
        if not path.is_absolute():
            backend_root = Path(__file__).resolve().parents[2]
            path = backend_root / path
        return path


@lru_cache()
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
