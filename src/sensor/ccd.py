"""
CCD sensor models evolved from the PXL-2000 frame-transfer CCD (120×90 @ 15 fps).
"""

from __future__ import annotations

import numpy as np
from dataclasses import dataclass, field
from typing import Optional, Tuple


@dataclass
class CCDChannel:
    """Single modern CCD channel with realistic noise and response."""

    name: str  # "R", "G", or "B"
    width: int = 1920
    height: int = 1080
    quantum_efficiency: float = 0.55
    full_well: float = 20_000.0  # electrons
    read_noise: float = 3.5      # electrons rms
    dark_current: float = 0.5    # e-/pixel/s
    prnu: float = 0.015          # relative std
    gain: float = 1.0            # digital gain
    bit_depth: int = 12
    exposure_s: float = 1.0 / 30.0

    # Internal PRNU map (fixed pattern)
    _prnu_map: np.ndarray = field(init=False, repr=False)

    def __post_init__(self):
        rng = np.random.default_rng(hash(self.name) % (2**32))
        self._prnu_map = 1.0 + self.prnu * rng.standard_normal((self.height, self.width))

    def capture(self, photons: np.ndarray) -> np.ndarray:
        """
        Convert incident photons → digital numbers.

        Parameters
        ----------
        photons : (H, W) array of mean photons per pixel

        Returns
        -------
        dn : (H, W) float32 array in [0, 2**bit_depth - 1]
        """
        assert photons.shape == (self.height, self.width)

        # Photo-electrons
        electrons = photons * self.quantum_efficiency * self._prnu_map

        # Shot noise
        electrons = np.random.poisson(np.clip(electrons, 0, None)).astype(np.float64)

        # Dark current
        dark = self.dark_current * self.exposure_s
        electrons += np.random.poisson(dark, size=electrons.shape)

        # Read noise
        electrons += np.random.normal(0.0, self.read_noise, size=electrons.shape)

        # Clip to full well
        electrons = np.clip(electrons, 0.0, self.full_well)

        # Convert to DN
        max_dn = (1 << self.bit_depth) - 1
        dn = (electrons / self.full_well) * max_dn * self.gain
        dn = np.clip(dn, 0.0, max_dn).astype(np.float32)
        return dn


@dataclass
class ThreeCCD:
    """True 3CCD system – independent R, G, B sensors."""

    width: int = 1920
    height: int = 1080
    exposure_s: float = 1.0 / 30.0

    r: CCDChannel = field(init=False)
    g: CCDChannel = field(init=False)
    b: CCDChannel = field(init=False)

    def __post_init__(self):
        # Slightly different QE curves for realism
        self.r = CCDChannel("R", self.width, self.height,
                            quantum_efficiency=0.48, exposure_s=self.exposure_s)
        self.g = CCDChannel("G", self.width, self.height,
                            quantum_efficiency=0.62, exposure_s=self.exposure_s)
        self.b = CCDChannel("B", self.width, self.height,
                            quantum_efficiency=0.45, exposure_s=self.exposure_s)

    def capture(self, photons_r: np.ndarray, photons_g: np.ndarray, photons_b: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Capture independent R, G, B frames."""
        return (
            self.r.capture(photons_r),
            self.g.capture(photons_g),
            self.b.capture(photons_b),
        )

    def capture_rgb(self, photons_rgb: np.ndarray) -> np.ndarray:
        """
        Convenience: input is (H, W, 3) photon image.
        Returns (H, W, 3) DN image.
        """
        r, g, b = self.capture(photons_rgb[..., 0], photons_rgb[..., 1], photons_rgb[..., 2])
        return np.stack([r, g, b], axis=-1)
