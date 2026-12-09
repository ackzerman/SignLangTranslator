"""Common abstract interface for sign language recognition models."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, List, Optional

import numpy as np


@dataclass
class DecodedPrediction:
    """Structured output produced by a model's decode() step."""

    glosses: List[str] = field(default_factory=list)
    raw_text: Optional[str] = None
    confidence: Optional[float] = None


@dataclass
class TranslationOutput:
    """Final ML pipeline result returned to the API layer."""

    translation: str
    english_translation: Optional[str] = None
    target_language: str = "en"
    glosses: List[str] = field(default_factory=list)
    confidence: Optional[float] = None
    model_name: str = ""


class SignLanguageModel(ABC):
    """Common interface allowing interchangeable sign language model backends."""

    @property
    @abstractmethod
    def is_loaded(self) -> bool:
        """Return True if the model weights and processor are ready for inference."""

    @property
    @abstractmethod
    def architecture_name(self) -> str:
        """Human-readable identifier for the active model architecture."""

    @abstractmethod
    def load(self) -> None:
        """Load weights/checkpoints onto the target device and set eval mode."""

    @abstractmethod
    def preprocess(self, frames: List[np.ndarray]) -> Any:
        """Transform extracted RGB frames into model-ready tensors."""

    @abstractmethod
    def predict(self, model_inputs: Any) -> Any:
        """Run forward-pass inference without gradient tracking."""

    @abstractmethod
    def decode(self, predictions: Any) -> DecodedPrediction:
        """Decode raw model outputs into glosses and/or text and confidence."""
