"""
Microphone model + simple broadcast audio processing.
Heritage of the built-in mic on the original PXL-2000.
"""

from __future__ import annotations

import numpy as np
from dataclasses import dataclass
from typing import Optional


@dataclass
class Microphone:
    """Simple omnidirectional microphone model with level processing."""

    sensitivity: float = 1.0          # relative gain
    noise_floor: float = 0.002        # relative
    sample_rate: int = 48_000
    channels: int = 1                 # mono by default (PXL heritage)

    def capture(self, duration_s: float, signal: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Capture audio for `duration_s` seconds.

        If `signal` is provided it is treated as the desired clean source
        (already at sample_rate). Otherwise a quiet room tone is generated.
        """
        n = int(duration_s * self.sample_rate)
        if signal is None:
            # Quiet room tone + a little hiss
            audio = np.random.normal(0.0, self.noise_floor, size=n)
        else:
            # Resample / pad / trim to match
            if len(signal) < n:
                pad = np.zeros(n - len(signal))
                signal = np.concatenate([signal, pad])
            else:
                signal = signal[:n]
            audio = signal * self.sensitivity
            audio += np.random.normal(0.0, self.noise_floor, size=n)

        # Soft clip / broadcast-style limiting
        audio = np.tanh(audio * 1.2) * 0.95
        return audio.astype(np.float32)

    def process_for_broadcast(self, audio: np.ndarray) -> np.ndarray:
        """Light high-pass + gentle compression feel."""
        # Very simple 1-pole high-pass to remove DC / rumble
        alpha = 0.995
        y = np.zeros_like(audio)
        prev_x = 0.0
        prev_y = 0.0
        for i, x in enumerate(audio):
            y[i] = alpha * (prev_y + x - prev_x)
            prev_x = x
            prev_y = y[i]
        # Mild make-up gain
        peak = np.max(np.abs(y)) + 1e-8
        y = y * min(0.9 / peak, 3.0)
        return y.astype(np.float32)
