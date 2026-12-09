"""Modular gloss-to-English and English-to-Indian-language translation stages."""

import threading
from typing import Any, List

import torch

from app.config.settings import SUPPORTED_LANGUAGES


class GlossToEnglishTranslator:
    """Converts ordered sign gloss sequences into readable English sentences.

    This stage is kept separate from sign recognition so a dedicated neural
    Sign Language Translation (SLT) model (e.g., mBART/T5 fine-tuned on
    How2Sign or PHOENIX) can be plugged in without modifying recognition code.
    """

    def __init__(self) -> None:
        self._single_sign_templates = {
            "HELLO": "Hello.",
            "HI": "Hi there.",
            "THANK YOU": "Thank you.",
            "THANKS": "Thank you.",
            "PLEASE": "Please.",
            "SORRY": "I am sorry.",
            "YES": "Yes.",
            "NO": "No.",
            "HELP": "I need help.",
            "GOODBYE": "Goodbye.",
            "BYE": "Goodbye.",
            "GOOD": "That is good.",
            "BAD": "That is bad.",
            "MORNING": "Good morning.",
            "NIGHT": "Good night.",
            "WATER": "I would like some water.",
            "FOOD": "I would like some food.",
            "HOME": "I am going home.",
            "WORK": "I am going to work.",
        }

    def translate(self, glosses: List[str]) -> str:
        """Translate a recognized gloss sequence into a natural English sentence."""
        if not glosses:
            return ""

        normalized = [g.replace("_", " ").strip().upper() for g in glosses if g.strip()]
        if not normalized:
            return ""

        if len(normalized) == 1:
            single = normalized[0]
            if single in self._single_sign_templates:
                return self._single_sign_templates[single]
            return f"{single.capitalize()}."

        words = [g.lower() for g in normalized]
        sentence = " ".join(words)
        sentence = sentence[0].upper() + sentence[1:]
        if not sentence.endswith((".", "!", "?")):
            sentence += "."
        return sentence


class MultilingualTranslator:
    """Local PyTorch NLLB-200 translator for English -> Indian languages."""

    def __init__(self, model_id: str, device: torch.device) -> None:
        self._model_id = model_id
        self._device = device
        self._lock = threading.Lock()
        self._tokenizer: Any = None
        self._model: Any = None

    def _ensure_loaded(self) -> None:
        if self._model is not None and self._tokenizer is not None:
            return
        with self._lock:
            if self._model is not None and self._tokenizer is not None:
                return
            from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

            self._tokenizer = AutoTokenizer.from_pretrained(
                self._model_id, src_lang="eng_Latn"
            )
            self._model = AutoModelForSeq2SeqLM.from_pretrained(self._model_id)
            self._model.to(self._device)
            self._model.eval()

    def translate_from_english(
        self, text: str, target_lang_code: str, source_lang: str = "eng_Latn"
    ) -> str:
        """Translate text from `source_lang` (default English) into the target language."""
        code = (target_lang_code or "en").lower().strip()
        if code == "en" and source_lang == "eng_Latn":
            return text

        lang_meta = SUPPORTED_LANGUAGES.get(code)
        if not lang_meta:
            raise ValueError(f"Unsupported target language: '{target_lang_code}'")

        self._ensure_loaded()
        nllb_code = lang_meta["nllb_code"]
        forced_bos_id = self._tokenizer.convert_tokens_to_ids(nllb_code)

        self._tokenizer.src_lang = source_lang
        inputs = self._tokenizer(text, return_tensors="pt").to(self._device)
        with torch.no_grad():
            generated = self._model.generate(
                **inputs,
                forced_bos_token_id=forced_bos_id,
                max_new_tokens=128,
            )

        return self._tokenizer.batch_decode(generated, skip_special_tokens=True)[0].strip()
