"""Stateful cassette audio processing; requires SciPy for anti-aliased resampling."""
from dataclasses import dataclass
from math import gcd
import numpy as np

@dataclass(frozen=True)
class CassetteAudioConfig:
    input_rate: int = 48000
    effective_rate: int = 10000
    low_hz: float = 300.0
    high_hz: float = 3500.0
    bit_depth: int = 8
    hiss: float = .002
    wow: float = .0015
    flutter: float = .00035
    seed: int = 2000

    def __post_init__(self):
        if self.input_rate <= 0 or not 0 < self.effective_rate <= self.input_rate:
            raise ValueError("Invalid sample rates")
        if not 0 < self.low_hz < self.high_hz < self.effective_rate/2:
            raise ValueError("Band-pass must be below effective Nyquist")
        if not 2 <= self.bit_depth <= 24:
            raise ValueError("bit depth must be 2..24")

class CassetteAudioProcessor:
    def __init__(self, config=CassetteAudioConfig()):
        self.config, self.cursor = config, 0
        self.rng = np.random.default_rng(config.seed)
        self.zi = None

    def process(self, samples, recording=True):
        x = np.asarray(samples, dtype=np.float32).reshape(-1)
        if not recording or x.size == 0:
            self.cursor += x.size
            return np.zeros(0, np.float32)
        try:
            from scipy.signal import butter, sosfilt, sosfilt_zi, resample_poly
        except ImportError as exc:
            raise RuntimeError("SciPy is required for anti-aliased cassette resampling") from exc
        c = self.config
        sos = butter(3, [c.low_hz, c.high_hz], btype="bandpass", fs=c.input_rate, output="sos")
        if self.zi is None:
            self.zi = sosfilt_zi(sos)*float(x[0])
        filtered, self.zi = sosfilt(sos, x, zi=self.zi)
        d = gcd(c.input_rate, c.effective_rate)
        y = resample_poly(filtered, c.effective_rate//d, c.input_rate//d).astype(np.float32)
        n = y.size
        t = (self.cursor/c.input_rate) + np.arange(n)/c.effective_rate
        rate = 1 + c.wow*np.sin(2*np.pi*.45*t) + c.flutter*np.sin(2*np.pi*6.2*t)
        pos = np.maximum(0, np.minimum(np.arange(n)*rate, n-1))
        lo = np.floor(pos).astype(int); hi = np.minimum(lo+1, n-1); frac = pos-lo
        y = y[lo]*(1-frac)+y[hi]*frac
        y += self.rng.normal(0, c.hiss, n)
        levels = (1 << c.bit_depth)-1
        y = np.round(np.clip(y, -1, 1)*(levels/2))/(levels/2)
        self.cursor += x.size
        return np.clip(y, -1, 1).astype(np.float32)
