"""
Dual storage: heritage CassetteTape + modern MemoryCard.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np
from PIL import Image


@dataclass
class CassetteTape:
    """
    Heritage path – low-resolution, PXL-2000 style frames + mono audio.
    Emulates the spirit of recording ~11 minutes onto a compact cassette.
    """

    capacity_frames: int = 15 * 60 * 11  # rough ~11 min at 15 fps
    frames: List[np.ndarray] = field(default_factory=list)
    audio: List[np.ndarray] = field(default_factory=list)
    target_size: Tuple[int, int] = (120, 90)  # original PXL resolution

    def write_frame(self, rgb: np.ndarray, audio_chunk: Optional[np.ndarray] = None) -> None:
        """Downscale + simple PXL-style treatment and store."""
        # Convert to grayscale for heritage path
        if rgb.ndim == 3:
            gray = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])
        else:
            gray = rgb

        # Resize to PXL size
        img = Image.fromarray(np.clip(gray, 0, 255).astype(np.uint8))
        img = img.resize(self.target_size, Image.BILINEAR)
        arr = np.array(img).astype(np.float32)

        # Mild posterization + contrast crush
        arr = np.clip(arr, 20, 230)
        arr = (arr / 255.0 * 90).astype(np.float32) * (255.0 / 90)

        # Soft blur feel (simple box)
        arr = (arr + np.roll(arr, 1, axis=0) + np.roll(arr, -1, axis=0)
               + np.roll(arr, 1, axis=1) + np.roll(arr, -1, axis=1)) / 5.0

        self.frames.append(arr.astype(np.uint8))
        if audio_chunk is not None:
            self.audio.append(audio_chunk)

    def save(self, directory: str | Path) -> None:
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        for i, frame in enumerate(self.frames):
            Image.fromarray(frame).save(directory / f"cassette_frame_{i:04d}.png")
        if self.audio:
            # Concatenate and save as simple float32 raw (or wav if scipy available)
            full = np.concatenate(self.audio)
            np.save(directory / "cassette_audio.npy", full)
        meta = {
            "type": "CassetteTape",
            "frames": len(self.frames),
            "resolution": list(self.target_size),
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        (directory / "cassette_meta.json").write_text(json.dumps(meta, indent=2))


@dataclass
class MemoryCard:
    """Modern full-resolution storage with metadata."""

    frames: List[np.ndarray] = field(default_factory=list)
    audio: List[np.ndarray] = field(default_factory=list)
    metadata: List[dict] = field(default_factory=list)

    def write_frame(self, rgb: np.ndarray, audio_chunk: Optional[np.ndarray] = None,
                    extra_meta: Optional[dict] = None) -> None:
        self.frames.append(rgb.copy())
        if audio_chunk is not None:
            self.audio.append(audio_chunk)
        meta = {
            "index": len(self.frames) - 1,
            "shape": list(rgb.shape),
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        if extra_meta:
            meta.update(extra_meta)
        self.metadata.append(meta)

    def save(self, directory: str | Path) -> None:
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        for i, frame in enumerate(self.frames):
            # Normalize to 8-bit for preview
            if frame.dtype != np.uint8:
                fmin, fmax = frame.min(), frame.max()
                if fmax > fmin:
                    preview = ((frame - fmin) / (fmax - fmin) * 255).astype(np.uint8)
                else:
                    preview = np.zeros_like(frame, dtype=np.uint8)
            else:
                preview = frame
            Image.fromarray(preview).save(directory / f"memory_frame_{i:04d}.png")
        if self.audio:
            full = np.concatenate(self.audio)
            np.save(directory / "memory_audio.npy", full)
        (directory / "memory_meta.json").write_text(json.dumps(self.metadata, indent=2))
