# Pixelvision Technical Notes

## Historical profile boundary

The primary profile models the recognizable constraints of the Fisher-Price PXL-2000: monochrome imagery, nominal 120 x 90 capture, and approximately 15 frames per second. These values are treated as the target emulation envelope. Other details that require primary-source calibration are exposed as tunable artistic parameters rather than asserted as exact factory specifications.

The original project README described a modern three-CCD broadcast camera. That experiment remains separate and optional; it is not a faithful representation of the PXL-2000.

## Capture and display clocks

The PixelVisionCamera accepts a game-rendered RGB scene and an elapsed recording timestamp. It samples luminance and updates its 120 x 90 cached frame only when a 15 Hz capture boundary is crossed. Calls between capture boundaries return the same frame object. If game updates skip multiple capture boundaries, the latest scene is captured once; the system does not fabricate missing historical frames.

The image uses nearest-neighbor sampling. The display composition adds a configurable black inset (default 14% per side) and preserves 4:3 geometry. This is a starting calibration value, not a measured specification for every original display or recording.

## Image response

RGB input is converted using Rec. 709-style luma coefficients requested for this emulation: 0.299 R + 0.587 G + 0.114 B. Exposure adaptation targets average sensor luminance with a nominal 0.4 second response. Grain, scanline modulation, per-row horizontal displacement, and dropouts are deterministic for a given seed and capture index.

The terms “scanline” and “tape artifact” describe separate visual controls. Scanline modulation is a display/stylistic treatment; jitter and dropouts are tape/signal-inspired degradation. These controls are approximations, not a circuit-level reconstruction.

## Audio path

Audio has an independent sample clock and is never reduced to 15 samples per second. The optional SciPy-backed path applies a 300-3500 Hz band-pass, anti-aliased polyphase resampling (10 kHz default), quantization, hiss, and continuous-time wow/flutter modulation. This is a creative approximation. It does not claim to reproduce the original machine's exact FM encoding, cassette transport, or microphone response.

## Shader

`shaders/pixelvision.frag` is a GLSL 330 reference for border composition, explicit texel-center nearest sampling, exposure, contrast, noise, scanline modulation, and optional tint. It is not a portable shader for Godot, Unity URP, and WebGL without environment-specific adaptation and validation.

## Verification status

The unit tests cover basic geometry, capture caching/rate, deterministic image output, and timeline behavior. Audio filter response, resampling quality, bit-depth behavior, wow/flutter spectral behavior, end-to-end recording/playback, and engine-specific shader compilation still require dedicated tests. Do not report these as verified until run.
