"""Integration adapter for the Kaggle How2Sign ASL checkpoint (best_how2sign_continuous_model.pt)."""

from typing import Any, List

import numpy as np
import torch

from app.config.settings import Settings
from app.ml.base import DecodedPrediction, SignLanguageModel
from app.ml.preprocessing import resize_and_normalize_frames, sample_uniform_indices


class How2SignModel(SignLanguageModel):
    """Adapter for the custom How2Sign continuous ASL model from Kaggle.

    To activate this adapter:
    1. Place `best_how2sign_continuous_model.pt` in `backend/models/`.
    2. Import and instantiate your exact `nn.Module` class from
       `asl-modular-2026-slr-cslr-slt` inside `load()`.
    3. Set `MODEL_ARCHITECTURE=how2sign_continuous` in `backend/.env`.
    """

    def __init__(self, settings: Settings, device: torch.device) -> None:
        self._settings = settings
        self._device = device
        self._checkpoint: Any = None
        self._model: Any = None
        self._loaded = False

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    @property
    def architecture_name(self) -> str:
        return "how2sign_continuous"

    def load(self) -> None:
        ckpt_path = self._settings.resolved_checkpoint_path
        if not ckpt_path.exists():
            raise FileNotFoundError(
                f"How2Sign checkpoint not found at '{ckpt_path}'. "
                "Place best_how2sign_continuous_model.pt in backend/models/."
            )

        # Load checkpoint safely; actual nn.Module instantiation requires the
        # architecture definition from the asl-modular-2026-slr-cslr-slt notebook.
        self._checkpoint = torch.load(
            ckpt_path, map_location=self._device, weights_only=False
        )
        raise NotImplementedError(
            "Checkpoint file was found, but the How2Sign nn.Module class definition "
            "from the Kaggle notebook (asl-modular-2026-slr-cslr-slt) must be "
            "wired into How2SignModel.load()."
        )

    def preprocess(self, frames: List[np.ndarray]) -> torch.Tensor:
        indices = sample_uniform_indices(len(frames), self._settings.NUM_FRAMES)
        sampled = [frames[i] for i in indices]
        tensor_np = resize_and_normalize_frames(
            sampled,
            width=self._settings.INPUT_WIDTH,
            height=self._settings.INPUT_HEIGHT,
        )
        return torch.from_numpy(tensor_np).unsqueeze(0).to(self._device)

    def predict(self, model_inputs: torch.Tensor) -> Any:
        if not self._loaded or self._model is None:
            raise RuntimeError("How2Sign model is not loaded.")
        with torch.no_grad():
            return self._model(model_inputs)

    def decode(self, predictions: Any) -> DecodedPrediction:
        raise NotImplementedError("Wire How2Sign decoding logic from the Kaggle notebook.")
