# Laynorth social agent (cloud build)
`python -m socialagent reel reels/<spec>.json` renders a 1080x1920 reel (free: Pillow + ffmpeg + Kokoro voice).
`python -m socialagent check <video>` checks platform specs and loudness. `python -m socialagent caption "<text>" --tags "#a #b"` lints a caption.
Setup: `python3 -m venv .venv --system-site-packages && .venv/bin/pip install kokoro-onnx soundfile`, then download kokoro-v1.0.onnx and voices-v1.0.bin
from github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0) into models/. Tests: `python -m unittest tests.test_safety -v`.
