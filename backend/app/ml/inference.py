"""Inference orchestration connecting preprocessing, model prediction, decoding, and translation."""

from typing import List, Optional

import numpy as np

from app.ml.base import SignLanguageModel, TranslationOutput
from app.ml.translator import GlossToEnglishTranslator, MultilingualTranslator


class InferenceError(RuntimeError):
    """Raised when model inference fails or yields no recognizable signs."""


class LowConfidenceError(InferenceError):
    """Raised when the model cannot recognize any sign with sufficient confidence."""


def run_inference_pipeline(
    model: SignLanguageModel,
    frames: List[np.ndarray],
    translator: GlossToEnglishTranslator,
    target_language: str = "en",
    multilingual_translator: Optional[MultilingualTranslator] = None,
) -> TranslationOutput:
    """Execute the full ML pipeline on extracted video frames."""
    if not model.is_loaded:
        raise RuntimeError("Sign language model is not loaded.")

    model_inputs = model.preprocess(frames)
    raw_predictions = model.predict(model_inputs)
    decoded = model.decode(raw_predictions)

    if decoded.raw_text and decoded.raw_text.strip():
        english_text = decoded.raw_text.strip()
        source_lang = "eng_Latn"
    elif decoded.glosses:
        is_phoenix = model.architecture_name.startswith("phoenix_clip_lab")
        if is_phoenix and multilingual_translator is not None:
            raw_german = translator.translate(decoded.glosses)
            english_text = multilingual_translator.translate_from_english(
                raw_german, "en", source_lang="deu_Latn"
            )
            source_lang = "eng_Latn"
        else:
            english_text = translator.translate(decoded.glosses)
            source_lang = "eng_Latn"
    else:
        raise LowConfidenceError(
            "No recognizable sign language gestures were detected with sufficient confidence. "
            "Please upload a clearer video with visible signing."
        )

    lang_code = (target_language or "en").lower().strip()
    if lang_code != "en":
        if multilingual_translator is None:
            raise RuntimeError("Multilingual translator is not configured.")
        final_text = multilingual_translator.translate_from_english(
            english_text, lang_code, source_lang=source_lang
        )
    else:
        final_text = english_text

    return TranslationOutput(
        translation=final_text,
        english_translation=english_text,
        target_language=lang_code,
        glosses=decoded.glosses,
        confidence=decoded.confidence,
        model_name=model.architecture_name,
    )
