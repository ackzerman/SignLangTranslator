"""Exact integration adapter for akshatd120/phoenix-gloss-clip-lab."""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import cv2
import numpy as np
import torch
from torch.nn import functional as F

from app.config.settings import Settings
from app.ml.base import DecodedPrediction, SignLanguageModel


class PhoenixGlossLabModel(SignLanguageModel):
    """Adapter for the team's PHOENIX Gloss Clip Lab pipeline.

    Matches `akshatd120/phoenix-gloss-clip-lab`:
    - 25 FPS resampling, scale shortest side to 256, 224x224 center crop,
      normalized to [-1, 1] (`frame / 127.5 - 1`).
    - Overlapping 96-frame windows (+32 context) encoded by `S3Dsup(3, 400, 4, 2).base`
      from `trunk.pt`, spatially pooled and linearly upsampled by 2x.
    - Sequence recognition via `Transformer`, `Hyena`, `BiLSTM`, or `Mamba`
      checkpoints from `PHOENIX_LOCAL_ASSETS`.
    - Greedy, Beam, Gloss-only reranker, or Visual verifier decoding.
    """

    def __init__(self, settings: Settings, device: torch.device) -> None:
        self._settings = settings
        self._device = device
        self._assets_dir: Path = settings.resolved_phoenix_assets_dir
        self._trunk: Any = None
        self._recognizer: Any = None
        self._verifier: Any = None
        self._vocab: List[str] = []
        self._collapse_fn: Any = None
        self._candidates_fn: Any = None
        self._alignment_fn: Any = None
        self._loaded = False

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    @property
    def architecture_name(self) -> str:
        return (
            f"phoenix_clip_lab "
            f"({self._settings.PHOENIX_MODEL_FAMILY}:{self._settings.PHOENIX_CHECKPOINT_NAME})"
        )

    def _read_weights(self, name: str) -> Dict[str, Any]:
        ckpt = self._assets_dir / f"{name}.pt"
        if not ckpt.exists():
            raise FileNotFoundError(
                f"Missing PHOENIX checkpoint '{ckpt}'. "
                "Download phoenix-gloss-inference-assets into backend/models/phoenix_assets/."
            )
        return torch.load(ckpt, map_location="cpu", weights_only=True)

    def load(self) -> None:
        if not self._assets_dir.exists():
            raise FileNotFoundError(
                f"PHOENIX assets directory not found at '{self._assets_dir}'. "
                "Extract the Kaggle dataset (phoenix-gloss-inference-assets) into backend/models/phoenix_assets/."
            )

        vocab_path = self._assets_dir / "vocab.json"
        if not vocab_path.exists():
            raise FileNotFoundError(
                f"Missing '{vocab_path}'. Ensure all files from phoenix-gloss-inference-assets are extracted."
            )

        assets_str = str(self._assets_dir)
        if assets_str not in sys.path:
            sys.path.insert(0, assets_str)

        from gloss_beam import candidates
        from gloss_verification import Verifier, alignment
        from hyena_comparison import (
            BidirectionalHyena,
            BidirectionalMamba,
            Recognizer as BiLSTM,
        )
        from s3d_backbone import S3Dsup
        from train import collapse
        from visual_recognizer import Recognizer as Transformer

        torch.backends.mha.set_fastpath_enabled(False)
        self._vocab = json.loads(vocab_path.read_text(encoding="utf-8"))
        self._collapse_fn = collapse
        self._candidates_fn = candidates
        self._alignment_fn = alignment

        trunk_net = S3Dsup(3, 400, 4, 2).base
        trunk_net.load_state_dict(self._read_weights("trunk"))
        self._trunk = trunk_net.to(self._device).eval()

        family = self._settings.PHOENIX_MODEL_FAMILY
        ckpt_name = self._settings.PHOENIX_CHECKPOINT_NAME
        factory = {
            "Transformer": lambda: Transformer(len(self._vocab)),
            "BiLSTM": lambda: BiLSTM(len(self._vocab)),
            "Mamba": lambda: BidirectionalMamba(len(self._vocab)),
            "Hyena": lambda: BidirectionalHyena(len(self._vocab), 102),
        }
        if family not in factory:
            raise ValueError(f"Unsupported PHOENIX_MODEL_FAMILY: '{family}'")

        net = factory[family]()
        net.load_state_dict(self._read_weights(ckpt_name))
        self._recognizer = net.to(self._device).eval()

        decoder_mode = self._settings.PHOENIX_DECODER
        if family == "Transformer" and decoder_mode in (
            "Visual verifier",
            "Gloss-only reranker",
        ):
            use_visual = decoder_mode == "Visual verifier"
            critic_net = Verifier(len(self._vocab), use_visual)
            critic_net.load_state_dict(
                self._read_weights("visual_critic" if use_visual else "gloss_critic")
            )
            self._verifier = critic_net.to(self._device).eval()

        self._loaded = True

    def preprocess(self, frames: List[np.ndarray]) -> torch.Tensor:
        """Apply exact 256-short-side resize, 224x224 center crop, and S3D trunk encoding.

        Note: `frames` from `extract_video_frames` are RGB; `phoenix-gloss-clip-lab`
        reads BGR frames directly from `cv2.VideoCapture` without `cvtColor`, so we
        convert RGB -> BGR here to match the training/eval trunk input exactly.
        """
        if not self._loaded or self._trunk is None:
            raise RuntimeError("PHOENIX trunk is not loaded.")

        cropped_frames: List[np.ndarray] = []
        for rgb_frame in frames:
            bgr_frame = cv2.cvtColor(rgb_frame, cv2.COLOR_RGB2BGR)
            h, w = bgr_frame.shape[:2]
            scale = 256.0 / min(h, w)
            im = cv2.resize(bgr_frame, (round(w * scale), round(h * scale)))
            top = (im.shape[0] - 224) // 2
            left = (im.shape[1] - 224) // 2
            cropped_frames.append(im[top : top + 224, left : left + 224].copy())

        if not cropped_frames:
            raise ValueError("No decodable frames for PHOENIX S3D trunk.")

        parts: List[torch.Tensor] = []
        with torch.inference_mode():
            for pos in range(0, len(cropped_frames), 96):
                lo = max(0, pos - 32)
                hi = min(len(cropped_frames), pos + 96 + 32)
                x = (
                    torch.from_numpy(np.stack(cropped_frames[lo:hi]))
                    .to(self._device)
                    .permute(3, 0, 1, 2)[None]
                    .float()
                    / 127.5
                    - 1.0
                )
                feat = self._trunk(x).mean((-2, -1)).transpose(1, 2)
                a = (pos - lo) // 4
                b = a + (min(96, len(cropped_frames) - pos) + 3) // 4
                parts.append(feat[:, a:b].cpu())

            feat = torch.cat(parts, 1)
            feat = F.interpolate(
                feat.transpose(1, 2),
                scale_factor=2,
                mode="linear",
                align_corners=False,
            ).transpose(1, 2)[0]

        return feat

    def predict(self, model_inputs: torch.Tensor) -> Dict[str, Any]:
        if not self._loaded or self._recognizer is None:
            raise RuntimeError("PHOENIX recognizer is not loaded.")

        with torch.inference_mode():
            lp = self._recognizer(
                model_inputs[None].to(self._device),
                torch.tensor([len(model_inputs)]),
            )[0].log_softmax(-1)
        return {"features": model_inputs, "log_probs": lp}

    def decode(self, predictions: Dict[str, Any]) -> DecodedPrediction:
        lp: torch.Tensor = predictions["log_probs"]
        features: torch.Tensor = predictions["features"]
        family = self._settings.PHOENIX_MODEL_FAMILY
        method = self._settings.PHOENIX_DECODER if family == "Transformer" else "Greedy"

        if method == "Greedy":
            ids = self._collapse_fn(lp.argmax(-1).cpu().tolist())
        else:
            lp_cpu = lp.cpu()
            opts = self._candidates_fn(lp_cpu)
            j = 0
            if self._verifier is not None:
                aligned = [
                    (s, p, self._alignment_fn(lp_cpu.numpy(), s)) for s, p in opts
                ]
                scores = self._verifier(features, aligned)[2]
                j = int((scores + scores.new_tensor([p for _, p in opts])).argmax())
            ids = opts[j][0]

        glosses = [self._vocab[i] for i in ids if 0 <= i < len(self._vocab)]
        mean_conf = float(lp.exp().max(dim=-1).values.mean().item()) if len(lp) else None

        return DecodedPrediction(
            glosses=glosses,
            raw_text=None,
            confidence=round(mean_conf, 4) if mean_conf is not None else None,
        )
