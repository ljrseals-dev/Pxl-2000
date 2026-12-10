# PXL-2000 → Full Broadcast System

**One tree. Clear corridor. The depth appears because the foreground knows how to leave.**

A modern professional 3CCD broadcast camera model evolved from the 1987 Fisher-Price PXL-2000 (Pixelvision / KiddieCorder).

## Concept

Starts from the historical PXL-2000:
- Single mono frame-transfer CCD (120×90 @ ~15 fps)
- Custom Sanyo LA7306M ASIC
- Simple aspheric lens + IR/blue filter
- Cassette tape recording (FM video + audio)
- Built-in microphone

Scales it into a contemporary major-network style system:
- **True 3CCD** (independent R, G, B sensors) → 4:4:4 sampling
- Professional aspheric broadcast zoom lens model
- Dichroic prism optical block
- Full microphone + broadcast audio path
- Dual storage: **CassetteTape** (heritage low-res path) + **MemoryCard** (modern full-res)
- Default 1920×1080 per channel (easily scalable)

## Quick Start

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python examples/full_broadcast_demo.py
```

This captures a frame through the full pipeline, records audio, writes to both cassette and memory-card paths, and saves preview images.

## Project Layout

```
pxl2000_full_broadcast_system/
├── README.md
├── requirements.txt
├── docs/TECHNICAL.md
├── examples/
│   └── full_broadcast_demo.py
└── src/
    ├── sensor/ccd.py          # CCDChannel + ThreeCCD
    ├── optics/lens_prism.py   # BroadcastLens + DichroicPrism
    ├── audio/microphone.py    # Microphone + level processing
    ├── storage/media.py       # CassetteTape + MemoryCard
    └── pipeline/camera.py     # FullBroadcastCamera
```

## Key Classes

| Class              | Role |
|--------------------|------|
| `CCDChannel`       | Single modern CCD with shot/read/dark/PRNU noise, QE, full-well |
| `ThreeCCD`         | Independent R/G/B channels + capture |
| `BroadcastLens`    | Aspheric/professional broadcast lens (transmission, vignetting, aperture) |
| `DichroicPrism`    | Optical color separation |
| `Microphone`       | Mic model + level processing |
| `CassetteTape`     | Heritage low-res path (PXL-2000 DNA) |
| `MemoryCard`       | Modern full-resolution storage |
| `FullBroadcastCamera` | Complete shoot() pipeline |

## Heritage Notes

- Original sensor: 120 × 90 @ 15 fps (US Patent 4,875,107)
- Custom processor: Sanyo LA7306M
- Community resources: r/Pixelvision, sevkeifert/pxl-2000-decoder, mwturvey/pxl2000_Magic

## License

MIT – free to use, modify, and build upon.
