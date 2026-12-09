"""Unit and API tests for the SignBridge backend."""

import io
from pathlib import Path
from typing import Any, List

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from app.config.settings import Settings
from app.main import create_app
from app.ml.base import DecodedPrediction, SignLanguageModel
from app.ml.decoder import collapse_clip_predictions, ctc_greedy_decode
from app.ml.inference import LowConfidenceError, run_inference_pipeline
from app.ml.preprocessing import sample_uniform_indices, split_into_temporal_clips
from app.ml.translator import GlossToEnglishTranslator
from app.utils.video_processor import VideoProcessingError, extract_video_frames


class DummySignModel(SignLanguageModel):
    """Lightweight test double implementing SignLanguageModel."""

    def __init__(self, glosses: List[str], confidence: float = 0.85) -> None:
        self._glosses = glosses
        self._confidence = confidence
        self._loaded = True

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    @property
    def architecture_name(self) -> str:
        return "dummy_test_model"

    def load(self) -> None:
        self._loaded = True

    def preprocess(self, frames: List[np.ndarray]) -> Any:
        return frames

    def predict(self, model_inputs: Any) -> Any:
        return self._glosses

    def decode(self, predictions: Any) -> DecodedPrediction:
        return DecodedPrediction(
            glosses=predictions,
            raw_text=None,
            confidence=self._confidence if predictions else None,
        )


def _create_temp_mp4(path: Path, num_frames: int = 20) -> Path:
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(path), fourcc, 10.0, (64, 64))
    for i in range(num_frames):
        frame = np.full((64, 64, 3), fill_value=(i * 10) % 255, dtype=np.uint8)
        writer.write(frame)
    writer.release()
    return path


def test_sample_uniform_indices():
    assert sample_uniform_indices(0, 16) == []
    assert sample_uniform_indices(1, 4) == [0, 0, 0, 0]
    indices = sample_uniform_indices(32, 16)
    assert len(indices) == 16
    assert indices[0] == 0
    assert indices[-1] == 31


def test_split_into_temporal_clips():
    frames = [np.zeros((32, 32, 3), dtype=np.uint8) for _ in range(48)]
    clips = split_into_temporal_clips(frames, frames_per_clip=16, max_clips=3)
    assert len(clips) == 3
    assert all(len(c) == 16 for c in clips)


def test_ctc_and_clip_decoding():
    vocab = {0: "<blank>", 1: "HELLO", 2: "WORLD"}
    assert ctc_greedy_decode([0, 1, 1, 0, 2, 2, 0], vocab) == ["HELLO", "WORLD"]

    glosses, mean_conf = collapse_clip_predictions(
        [("hello", 0.8), ("hello", 0.9), ("noise", 0.05), ("world", 0.7)],
        min_confidence=0.15,
    )
    assert glosses == ["HELLO", "WORLD"]
    assert mean_conf == 0.8


def test_gloss_translator():
    translator = GlossToEnglishTranslator()
    assert translator.translate(["HELLO"]) == "Hello."
    assert translator.translate(["I", "GO", "HOME"]) == "I go home."
    assert translator.translate([]) == ""


def test_video_processor_valid_and_invalid(tmp_path: Path):
    mp4_path = _create_temp_mp4(tmp_path / "sample.mp4", num_frames=18)
    extracted = extract_video_frames(mp4_path)
    assert len(extracted.frames) == 18
    assert extracted.frames[0].shape == (64, 64, 3)

    bad_path = tmp_path / "corrupt.mp4"
    bad_path.write_bytes(b"not a valid video")
    with pytest.raises(VideoProcessingError):
        extract_video_frames(bad_path)


def test_inference_pipeline_low_confidence():
    model = DummySignModel(glosses=[])
    translator = GlossToEnglishTranslator()
    frames = [np.zeros((32, 32, 3), dtype=np.uint8) for _ in range(8)]
    with pytest.raises(LowConfidenceError):
        run_inference_pipeline(model, frames, translator)


def test_api_health_and_validation(tmp_path: Path, monkeypatch):
    from app.ml.model_loader import ModelManager

    monkeypatch.setattr(ModelManager, "initialize", lambda self: None)
    app = create_app()
    with TestClient(app) as client:
        # Inject dummy model so API tests do not require downloading HF weights
        app.state.model_manager.model = DummySignModel(["HELLO"])
        app.state.model_manager.load_error = None

        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["model_loaded"] is True

        # Reject invalid extension
        bad_ext = client.post(
            "/api/translate",
            files={"video": ("notes.txt", b"hello", "text/plain")},
        )
        assert bad_ext.status_code == 415

        # Reject empty file
        empty_vid = client.post(
            "/api/translate",
            files={"video": ("empty.mp4", b"", "video/mp4")},
        )
        assert empty_vid.status_code == 400

        # Valid synthetic mp4 (default English)
        mp4_path = _create_temp_mp4(tmp_path / "hello.mp4", num_frames=16)
        with open(mp4_path, "rb") as f:
            resp = client.post(
                "/api/translate",
                files={"video": ("hello.mp4", f, "video/mp4")},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert data["translation"] == "Hello."
        assert data["target_language"] == "en"
        assert data["glosses"] == ["HELLO"]
        assert data["confidence"] == 0.85

        # Languages endpoint includes Indian languages
        langs = client.get("/api/languages")
        assert langs.status_code == 200
        codes = {item["code"] for item in langs.json()["languages"]}
        assert {"en", "hi", "ta", "te", "kn", "ml", "bn", "mr", "gu", "pa", "ur"}.issubset(codes)

        # Unsupported target language rejected
        with open(mp4_path, "rb") as f:
            bad_lang = client.post(
                "/api/translate",
                files={"video": ("hello.mp4", f, "video/mp4")},
                data={"target_language": "xx"},
            )
        assert bad_lang.status_code == 400

        # Valid Indian target language (Hindi) using mocked multilingual translator
        monkeypatch.setattr(
            app.state.model_manager.multilingual_translator,
            "translate_from_english",
            lambda text, code, **kwargs: "नमस्ते।" if code == "hi" else text,
        )
        with open(mp4_path, "rb") as f:
            hi_resp = client.post(
                "/api/translate",
                files={"video": ("hello.mp4", f, "video/mp4")},
                data={"target_language": "hi"},
            )
        assert hi_resp.status_code == 200
        hi_data = hi_resp.json()
        assert hi_data["translation"] == "नमस्ते।"
        assert hi_data["english_translation"] == "Hello."
        assert hi_data["target_language"] == "hi"
