"""Kokoro text-to-speech worker, run with the Python that has kokoro-onnx installed.

    $KOKORO_PY video/tts_kokoro.py jobs.json

jobs.json: {"model_dir": ..., "voice": "af_heart", "speed": 1.0, "lang": "en-us",
            "english_terms": [...], "lines": [{"text": ..., "path": ...}, ...]}
Writes one 16-bit mono WAV (24 kHz) per line. Runs fully offline.

For a non-English voice, "english_terms" (product names such as "IBM Verify")
are phonemized with English rules inside the sentence, so they are spoken in
English instead of being read as French words.
"""

import json
import re
import sys

import soundfile as sf
from kokoro_onnx import Kokoro
from kokoro_onnx.tokenizer import Tokenizer

job = json.load(open(sys.argv[1]))
lang = job.get("lang", "en-us")
terms = sorted(job.get("english_terms", []), key=len, reverse=True)
split = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, terms)) + r")(?![\w-])") if terms else None
tok = Tokenizer()
k = Kokoro(f"{job['model_dir']}/kokoro-v1.0.onnx", f"{job['model_dir']}/voices-v1.0.bin")


def phonemes(text: str) -> str:
    """Native-language phonemes, with each English term phonemized as English."""
    out = []
    for i, part in enumerate(split.split(text)):
        if not part.strip():
            continue
        out.append(tok.phonemize(part, "en-us" if i % 2 else lang).strip())
    return re.sub(r"\((?:en|fr)[^)]*\)", "", " ".join(out))


for ln in job["lines"]:
    if split and not lang.startswith("en"):
        audio, sr = k.create(phonemes(ln["text"]), voice=job["voice"], speed=job.get("speed", 1.0),
                             lang=lang, is_phonemes=True)
    else:
        audio, sr = k.create(ln["text"], voice=job["voice"], speed=job.get("speed", 1.0), lang=lang)
    sf.write(ln["path"], audio, sr, subtype="PCM_16")
