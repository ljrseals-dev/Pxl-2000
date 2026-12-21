"""Isolated historical Pixelvision capture path; independent of modern 3CCD code."""
from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class PixelVisionConfig:
    width: int = 120
    height: int = 90
    fps: float = 15.0
    border: float = 0.14
    target_luma: float = 0.42
    adaptation_seconds: float = 0.4
    exposure_min: float = 0.25
    exposure_max: float = 4.0
    gamma: float = 0.85
    contrast: float = 1.65
    grain: float = 0.018
    jitter: float = 0.45
    scanlines: float = 0.035
    dropouts: float = 0.0005
    seed: int = 2000

    def __post_init__(self):
        if (self.width, self.height) != (120, 90):
            raise ValueError("Historical profile requires 120x90 capture")
        if self.fps <= 0 or not 0 <= self.border < 0.5:
            raise ValueError("Invalid fps or border")
        if self.adaptation_seconds <= 0 or self.exposure_min <= 0:
            raise ValueError("Invalid exposure settings")

PRESETS = {
    "original": PixelVisionConfig(),
    "clean": PixelVisionConfig(grain=.004, jitter=.08, scanlines=.012, dropouts=0),
    "worn_cassette": PixelVisionConfig(grain=.045, jitter=.8, scanlines=.055, dropouts=.002),
    "severe_tracking": PixelVisionConfig(grain=.035, jitter=2.2, scanlines=.07, dropouts=.008),
    "game_horror": PixelVisionConfig(grain=.075, jitter=1.5, scanlines=.11, dropouts=.004, contrast=2.1),
}

class PixelVisionCamera:
    """Game-rate input with cached, deterministic 15 FPS monochrome capture."""
    def __init__(self, config=PRESETS["original"]):
        self.config = config
        self.frame_index = -1
        self.capture_count = 0
        self.exposure = 1.0
        self.last_time = None
        self.frame = None

    @staticmethod
    def nearest(image, width, height):
        h, w = image.shape[:2]
        yi = np.minimum(((np.arange(height)+.5)*h/height).astype(int), h-1)
        xi = np.minimum(((np.arange(width)+.5)*w/width).astype(int), w-1)
        return image[yi[:, None], xi[None, :]]

    def update(self, rgb, elapsed):
        if elapsed < 0:
            raise ValueError("elapsed time must be non-negative")
        tick = int(np.floor(elapsed*self.config.fps + 1e-9))
        if self.frame is not None and tick <= self.frame_index:
            return self.frame
        a = np.asarray(rgb)
        if a.ndim != 3 or a.shape[-1] < 3:
            raise ValueError("Expected RGB scene array")
        a = a.astype(np.float32)
        if np.issubdtype(np.asarray(rgb).dtype, np.integer):
            a /= 255.0
        y = np.clip(.299*a[..., 0] + .587*a[..., 1] + .114*a[..., 2], 0, 1)
        y = self.nearest(y, 120, 90)
        dt = 1/self.config.fps if self.last_time is None else max(1/self.config.fps, elapsed-self.last_time)
        desired = np.clip(self.config.target_luma/max(float(y.mean()), 1e-4),
                          self.config.exposure_min, self.config.exposure_max)
        alpha = 1-np.exp(-dt/self.config.adaptation_seconds)
        self.exposure = float(np.clip(self.exposure+(desired-self.exposure)*alpha,
                                      self.config.exposure_min, self.config.exposure_max))
        y = np.clip(y*self.exposure, 0, 1)
        y = np.clip((y-.5)*self.config.contrast+.5, 0, 1)
        y = np.power(y, self.config.gamma)
        rng = np.random.default_rng(self.config.seed+tick)
        if self.config.jitter:
            phase = np.sin(tick*.17)
            y = np.stack([np.roll(row, int(np.rint(rng.normal(0, self.config.jitter)
                                                  + phase*self.config.jitter*.25))) for row in y])
        if self.config.grain:
            y += rng.normal(0, self.config.grain, y.shape)
        if self.config.scanlines:
            y *= (1-self.config.scanlines*(np.arange(90)%2))[:, None]
        if self.config.dropouts:
            y[rng.random(y.shape) < self.config.dropouts] = 0
        self.frame = np.clip(y*255, 0, 255).astype(np.uint8)
        self.frame_index, self.last_time = tick, elapsed
        self.capture_count += 1
        return self.frame

    def compose(self, width, height):
        if self.frame is None:
            raise RuntimeError("No captured frame")
        out = np.zeros((height, width), dtype=np.uint8)
        inner_w, inner_h = int(width*(1-2*self.config.border)), int(height*(1-2*self.config.border))
        scale = min(inner_w/4, inner_h/3)
        w, h = max(1, int(4*scale)), max(1, int(3*scale))
        x, y = (width-w)//2, (height-h)//2
        out[y:y+h, x:x+w] = self.nearest(self.frame, w, h)
        return out
