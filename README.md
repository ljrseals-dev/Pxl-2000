# PXL-2000 / Pixelvision Emulation

An isolated, historically inspired emulation of the 1987 Fisher-Price PXL-2000 visual and cassette-audio character.

The historical profile is the primary camera path: monochrome 120 x 90 capture at approximately 15 FPS, frame-cached independently of the game render rate, nearest-neighbor scaling, exposure adaptation, and configurable tape-style degradation. The modern three-CCD broadcast experiment remains separate under `src/sensor`, `src/optics`, and `src/pipeline`; it is not part of the Pixelvision profile.

## Pixelvision subsystem

- `src/pixelvision/core.py`: fixed 120 x 90 capture, 15 FPS clock, luminance conversion, exposure adaptation, deterministic grain/jitter/dropouts/scanlines, black-border composition.
- `src/pixelvision/audio.py`: continuous mono audio filtering, anti-aliased resampling, quantization, hiss, and wow/flutter approximation (SciPy required).
- `src/pixelvision/timeline.py`: timestamped independent video frames and audio chunks.
- `shaders/pixelvision.frag`: GLSL 330 reference shader. Capture cadence is controlled by the CPU subsystem, not shader time.
- `tests/test_pixelvision.py`: basic capture clock, geometry, deterministic output, and timeline tests.

## Quick use

```python
import numpy as np
from src.pixelvision import PixelVisionCamera, PRESETS

camera = PixelVisionCamera(PRESETS["original"])
scene_rgb = np.zeros((720, 1280, 3), dtype=np.uint8)
frame_120x90 = camera.update(scene_rgb, elapsed_seconds=0.0)
display = camera.compose(1280, 720)
```

Call `update(scene_rgb, elapsed_seconds)` every game frame. The camera returns its cached frame until the next 1/15-second capture boundary. The scene must be RGB. The returned sensor frame is monochrome 120 x 90; `compose` produces a black-framed, nearest-neighbor display image.

## Presets

| Preset | Intent |
|---|---|
| `original` | Historically inspired default; not a claim of exact hardware calibration |
| `clean` | Reduced artifacts |
| `worn_cassette` | Stronger grain and instability |
| `severe_tracking` | Exaggerated horizontal instability |
| `game_horror` | Artistic treatment, not historical |

Use `CassetteAudioProcessor` for continuous audio chunks at its configured input rate. Its default effective rate is 10 kHz. SciPy is required because the audio path deliberately refuses to perform unsafe, unfiltered downsampling.

## Existing modern camera experiment

The original three-CCD/lens/prism implementation is retained as a separate experimental model. It must not be used as evidence of historical PXL-2000 hardware behavior or mixed into the Pixelvision default.

## Verification

Run:

```bash
python -m unittest discover -s tests -v
```

A test is only considered passed when this command has actually been run in the target environment. Renderer-specific Godot, Unity URP, and WebGL shader ports, game-engine integration, hardware-accurate tape encoding, and measured historical border calibration are not yet claimed as implemented.

## License

MIT. Preserve the repository LICENSE and applicable file-level notices.
