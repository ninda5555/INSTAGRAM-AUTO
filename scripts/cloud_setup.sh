#!/usr/bin/env bash
# Rebuilds the free reel-making tools in a fresh cloud container (idempotent).
set -e
cd "$(dirname "$0")/.."
[ -d .venv ] || python3 -m venv .venv --system-site-packages
.venv/bin/python -c "import kokoro_onnx, soundfile" 2>/dev/null || .venv/bin/pip install -q kokoro-onnx soundfile
mkdir -p models output data
B=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s models/kokoro-v1.0.onnx ] || curl -sL -o models/kokoro-v1.0.onnx $B/kokoro-v1.0.onnx
[ -s models/voices-v1.0.bin ] || curl -sL -o models/voices-v1.0.bin $B/voices-v1.0.bin
.venv/bin/python -m unittest tests.test_safety tests.test_reels 2>&1 | tail -3
