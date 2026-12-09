"""Video frame preprocessing and temporal clip sampling utilities."""

from typing import List

import cv2
import numpy as np


def sample_uniform_indices(total_frames: int, num_frames: int) -> List[int]:
    """Uniformly sample `num_frames` indices from `[0, total_frames - 1]`."""
    if total_frames <= 0:
        return []
    if total_frames == 1:
        return [0] * num_frames
    indices = np.linspace(0, total_frames - 1, num=num_frames)
    return [int(round(idx)) for idx in indices]


def split_into_temporal_clips(
    frames: List[np.ndarray],
    frames_per_clip: int = 16,
    max_clips: int = 4,
) -> List[List[np.ndarray]]:
    """Split a frame sequence into temporal clips for sliding/segmented inference.

    For short videos (<= frames_per_clip * 1.5), returns a single uniformly
    sampled clip. For longer videos, partitions the timeline into up to
    `max_clips` segments and uniformly samples `frames_per_clip` from each.
    """
    n = len(frames)
    if n == 0:
        return []

    if n <= int(frames_per_clip * 1.5) or max_clips <= 1:
        indices = sample_uniform_indices(n, frames_per_clip)
        return [[frames[i] for i in indices]]

    num_clips = min(max_clips, max(1, n // frames_per_clip))
    segment_edges = np.linspace(0, n, num=num_clips + 1, dtype=int)
    clips: List[List[np.ndarray]] = []

    for i in range(num_clips):
        start, end = int(segment_edges[i]), int(segment_edges[i + 1])
        segment = frames[start:end] if end > start else frames
        indices = sample_uniform_indices(len(segment), frames_per_clip)
        clips.append([segment[idx] for idx in indices])

    return clips


def resize_and_normalize_frames(
    frames: List[np.ndarray],
    width: int,
    height: int,
    mean: tuple = (0.485, 0.456, 0.406),
    std: tuple = (0.229, 0.224, 0.225),
) -> np.ndarray:
    """Resize RGB frames and apply channel-wise ImageNet normalization.

    Returns:
        Float32 array of shape (T, C, H, W).
    """
    processed = []
    mean_arr = np.array(mean, dtype=np.float32)
    std_arr = np.array(std, dtype=np.float32)

    for frame in frames:
        resized = cv2.resize(frame, (width, height), interpolation=cv2.INTER_LINEAR)
        normalized = (resized.astype(np.float32) / 255.0 - mean_arr) / std_arr
        chw = np.transpose(normalized, (2, 0, 1))
        processed.append(chw)

    return np.stack(processed, axis=0)
