"""Decoding utilities for CTC sequences and clip-level sign predictions."""

from typing import Dict, List, Sequence, Tuple


def ctc_greedy_decode(
    token_ids: Sequence[int],
    id_to_label: Dict[int, str],
    blank_id: int = 0,
) -> List[str]:
    """Collapse consecutive duplicates and strip blank tokens from CTC output."""
    glosses: List[str] = []
    prev_id = None

    for token_id in token_ids:
        if token_id != blank_id and token_id != prev_id:
            label = id_to_label.get(token_id)
            if label:
                glosses.append(label)
        prev_id = token_id

    return glosses


def collapse_clip_predictions(
    clip_predictions: List[Tuple[str, float]],
    min_confidence: float = 0.15,
) -> Tuple[List[str], float]:
    """Filter low-confidence clip predictions and collapse consecutive duplicates.

    Returns:
        Tuple of (ordered_gloss_sequence, mean_confidence).
    """
    valid = [(label, conf) for label, conf in clip_predictions if conf >= min_confidence]
    if not valid:
        return [], 0.0

    collapsed: List[str] = []
    confidences: List[float] = []

    for label, conf in valid:
        clean_label = label.strip().upper()
        if not clean_label:
            continue
        if not collapsed or collapsed[-1] != clean_label:
            collapsed.append(clean_label)
        confidences.append(conf)

    mean_conf = sum(confidences) / len(confidences) if confidences else 0.0
    return collapsed, round(mean_conf, 4)
