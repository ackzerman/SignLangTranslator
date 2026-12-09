"""Singleton model lifecycle manager for the SignBridge backend."""

import logging
from typing import Optional

import torch

from app.config.settings import Settings
from app.ml.adapters.how2sign import How2SignModel
from app.ml.adapters.phoenix_clip_lab import PhoenixGlossLabModel
from app.ml.adapters.videomae_sign import VideoMAESignModel
from app.ml.base import SignLanguageModel
from app.ml.translator import GlossToEnglishTranslator, MultilingualTranslator

logger = logging.getLogger(__name__)


def resolve_device(device_pref: str) -> torch.device:
    """Select CUDA if requested/available, otherwise fall back to CPU."""
    pref = (device_pref or "auto").lower().strip()
    if pref == "cuda" and torch.cuda.is_available():
        return torch.device("cuda")
    if pref == "auto" and torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


class ModelManager:
    """Holds the loaded SignLanguageModel and translation stages."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.device = resolve_device(settings.DEVICE)
        self.model: Optional[SignLanguageModel] = None
        self.translator = GlossToEnglishTranslator()
        self.multilingual_translator = MultilingualTranslator(
            model_id=settings.MULTILINGUAL_TRANSLATOR_MODEL,
            device=self.device,
        )
        self.load_error: Optional[str] = None

    @property
    def is_ready(self) -> bool:
        return self.model is not None and self.model.is_loaded

    def initialize(self) -> None:
        """Instantiate and load the configured model once at startup."""
        arch = self.settings.MODEL_ARCHITECTURE.lower().strip()
        logger.info("Initializing SignBridge ML model '%s' on %s", arch, self.device)

        try:
            if arch == "videomae_sign":
                adapter: SignLanguageModel = VideoMAESignModel(self.settings, self.device)
            elif arch == "phoenix_clip_lab":
                adapter = PhoenixGlossLabModel(self.settings, self.device)
            elif arch == "how2sign_continuous":
                adapter = How2SignModel(self.settings, self.device)
            else:
                raise ValueError(f"Unsupported MODEL_ARCHITECTURE: '{arch}'")

            adapter.load()
            self.model = adapter
            self.load_error = None
            logger.info("Model '%s' loaded successfully.", adapter.architecture_name)
        except Exception as exc:
            self.model = None
            self.load_error = str(exc)
            logger.warning("Model initialization did not complete: %s", exc)
