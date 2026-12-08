"""Kokoro text-to-speech worker, run with the Python that has kokoro-onnx installed.

    $KOKORO_PY video/tts_kokoro.py jobs.json

jobs.json: {"model_dir": ..., "voice": "af_heart", "speed": 1.0, "lang": "en-us",
            "lines": [{"text": ..., "path": ...}, ...]}
Writes one 16-bit mono WAV (24 kHz) per line. Runs fully offline.
"""

import json
import sys

import soundfile as sf
from kokoro_onnx import Kokoro

job = json.load(open(sys.argv[1]))
k = Kokoro(f"{job['model_dir']}/kokoro-v1.0.onnx", f"{job['model_dir']}/voices-v1.0.bin")
for ln in job["lines"]:
    audio, sr = k.create(ln["text"], voice=job["voice"], speed=job.get("speed", 1.0), lang=job.get("lang", "en-us"))
    sf.write(ln["path"], audio, sr, subtype="PCM_16")
