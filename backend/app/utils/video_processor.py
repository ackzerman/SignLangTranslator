"""OpenCV-based video reading and frame extraction."""

from dataclasses import dataclass
from pathlib import Path
from typing import List

import cv2
import numpy as np


class VideoProcessingError(ValueError):
    """Raised when a video cannot be opened, decoded, or contains no frames."""


@dataclass
class ExtractedVideo:
    """Container for extracted RGB video frames and stream metadata."""

    frames: List[np.ndarray]  # List of RGB uint8 arrays (H, W, 3)
    fps: float
    total_frames: int
    duration_seconds: float


def extract_video_frames(
    video_path: Path, max_raw_frames: int = 480
) -> ExtractedVideo:
    """Read a video file with OpenCV and extract RGB frames.

    Handles variable frame rates by subsampling uniformly if a long video
    exceeds `max_raw_frames`, preserving temporal coverage without exhausting RAM.
    """
    if not video_path.exists():
        raise VideoProcessingError("Video file could not be located for processing.")

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        cap.release()
        raise VideoProcessingError(
            "Unable to open the uploaded video. The file may be corrupted or use an unsupported codec."
        )

    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        if fps <= 0.0 or np.isnan(fps):
            fps = 30.0

        reported_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        step = 1
        if reported_count > max_raw_frames > 0:
            step = max(1, reported_count // max_raw_frames)

        frames: List[np.ndarray] = []
        frame_idx = 0

        while True:
            ret, bgr_frame = cap.read()
            if not ret:
                break
            if frame_idx % step == 0:
                if bgr_frame is not None and bgr_frame.size > 0:
                    rgb_frame = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
                    frames.append(rgb_frame)
                    if len(frames) >= max_raw_frames:
                        break
            frame_idx += 1

        if not frames:
            raise VideoProcessingError(
                "No readable video frames were found in the uploaded file."
            )

        effective_total = reported_count if reported_count > 0 else frame_idx
        duration = effective_total / fps if fps > 0 else 0.0

        return ExtractedVideo(
            frames=frames,
            fps=fps,
            total_frames=effective_total,
            duration_seconds=round(duration, 2),
        )
    finally:
        cap.release()
