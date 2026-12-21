"""Timestamped recording timeline with independent video and audio clocks."""
from dataclasses import dataclass, field
import numpy as np

@dataclass
class RecordingTimeline:
    audio_rate: int = 48000
    video_fps: float = 15.0
    frames: list = field(default_factory=list)
    audio_chunks: list = field(default_factory=list)
    recording: bool = False
    start_time: float | None = None
    stop_time: float | None = None
    _video_time: float = -1.0
    _audio_end: float = -1.0

    def start(self, timestamp):
        if self.recording: raise RuntimeError("Already recording")
        self.frames.clear(); self.audio_chunks.clear()
        self.start_time=float(timestamp); self.stop_time=None
        self._video_time=-1; self._audio_end=-1; self.recording=True

    def add_frame(self, timestamp, pixels):
        if not self.recording: raise RuntimeError("Not recording")
        t=float(timestamp)
        if t <= self._video_time: raise ValueError("Video timestamps must increase")
        if t < self.start_time: raise ValueError("Frame precedes start")
        self.frames.append((t, np.asarray(pixels).copy())); self._video_time=t

    def add_audio(self, timestamp, samples):
        if not self.recording: raise RuntimeError("Not recording")
        t=float(timestamp); a=np.asarray(samples, dtype=np.float32).reshape(-1).copy()
        if t < self._audio_end-1e-9: raise ValueError("Audio chunks overlap")
        if t < self.start_time: raise ValueError("Audio precedes start")
        self.audio_chunks.append((t,a)); self._audio_end=t+a.size/self.audio_rate

    def stop(self, timestamp):
        if not self.recording or timestamp < self.start_time: raise RuntimeError("Invalid stop")
        self.stop_time=float(timestamp); self.recording=False

    def audio_duration(self):
        return sum(a.size/self.audio_rate for _,a in self.audio_chunks)
