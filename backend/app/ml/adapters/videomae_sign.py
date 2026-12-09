"""Public Hugging Face VideoMAE adapter for sign language video classification."""

from typing import Any, List, Tuple

import numpy as np
import torch

from app.config.settings import Settings
from app.ml.base import DecodedPrediction, SignLanguageModel
from app.ml.decoder import collapse_clip_predictions
from app.ml.preprocessing import split_into_temporal_clips


class VideoMAESignModel(SignLanguageModel):
    """Adapter for Hugging Face VideoMAEForVideoClassification sign models.

    Default model: `ihsanahakiim/videomae-base-finetuned-signlanguage`.
    Splits longer videos into temporal clips of `NUM_FRAMES` (16), runs
    PyTorch inference on each clip, and collapses consecutive duplicate signs
    using real softmax confidence scores.
    """

    def __init__(self, settings: Settings, device: torch.device) -> None:
        self._settings = settings
        self._device = device
        self._processor: Any = None
        self._model: Any = None
        self._loaded = False

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    @property
    def architecture_name(self) -> str:
        return f"videomae_sign ({self._settings.HF_MODEL_ID})"

    def load(self) -> None:
        from transformers import AutoImageProcessor, VideoMAEForVideoClassification

        model_id = self._settings.HF_MODEL_ID
        self._processor = AutoImageProcessor.from_pretrained(model_id)
        self._model = VideoMAEForVideoClassification.from_pretrained(model_id)
        self._model.to(self._device)
        self._model.eval()
        self._loaded = True

    def preprocess(self, frames: List[np.ndarray]) -> List[dict]:
        """Partition frames into 16-frame clips and prepare VideoMAE inputs."""
        if not self._loaded or self._processor is None:
            raise RuntimeError("VideoMAE processor is not loaded.")

        num_frames = getattr(self._model.config, "num_frames", self._settings.NUM_FRAMES)
        clips = split_into_temporal_clips(
            frames,
            frames_per_clip=num_frames,
            max_clips=self._settings.MAX_CLIPS,
        )
        if not clips:
            raise ValueError("No frames available for preprocessing.")

        encoded_clips: List[dict] = []
        for clip in clips:
            inputs = self._processor(clip, return_tensors="pt")
            encoded_clips.append(
                {k: v.to(self._device) for k, v in inputs.items()}
            )
        return encoded_clips

    def predict(self, model_inputs: List[dict]) -> List[Tuple[str, float]]:
        """Run forward pass on each temporal clip and extract top-1 label + prob."""
        if not self._loaded or self._model is None:
            raise RuntimeError("VideoMAE model is not loaded.")

        id2label = self._model.config.id2label
        clip_results: List[Tuple[str, float]] = []

        with torch.no_grad():
            for inputs in model_inputs:
                outputs = self._model(**inputs)
                probs = torch.softmax(outputs.logits, dim=-1)
                top_prob, top_idx = torch.max(probs, dim=-1)
                label_idx = int(top_idx.item())
                confidence = float(top_prob.item())
                label = id2label.get(label_idx, str(label_idx))
                clip_results.append((label, confidence))

        return clip_results

    def decode(self, predictions: List[Tuple[str, float]]) -> DecodedPrediction:
        """Collapse clip predictions into an ordered gloss sequence and mean confidence."""
        glosses, mean_conf = collapse_clip_predictions(
            predictions,
            min_confidence=self._settings.MIN_CONFIDENCE_THRESHOLD,
        )
        return DecodedPrediction(
            glosses=glosses,
            raw_text=None,  # Handled by GlossToEnglishTranslator
            confidence=mean_conf if glosses else None,
        )
