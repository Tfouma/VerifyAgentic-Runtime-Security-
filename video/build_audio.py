"""Step 1 of the video build: narration audio, timeline and subtitles.

Generates one WAV per narration line with a local text-to-speech engine
(nothing leaves the machine), measures each line, and writes:
  out/narration.wav   the full voiceover with pauses
  out/timeline.json   scene and line start times + the simulation results
  out/captions.srt    subtitles for players that support them

Usage (from the repo root), pick one engine:
  Kokoro (natural voice, default for the published video):
    KOKORO_PY=/venv/bin/python KOKORO_DIR=/models KOKORO_VOICE=af_heart python3 -m video.build_audio
  Piper (lighter, more synthetic):
    PIPER=/path/to/piper PIPER_MODEL=/path/to/voice.onnx python3 -m video.build_audio
With neither set, lines are timed at 2.6 words per second and no audio is made,
so you can record your own voiceover against the captions.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import wave
from pathlib import Path

from apic_demo.money import CURRENCY
from apic_demo.scenario import both

HERE = Path(__file__).resolve().parent
# Optional argument: a story folder with its own narration.json (default: video/).
STORY = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE
OUT = STORY / "out"
META = json.loads((STORY / "meta.json").read_text()) if (STORY / "meta.json").exists() else {}
GAP, SCENE_PAD, LEAD_IN, TAIL = 0.3, 0.9, 0.8, 2.5


def _synthesise(jobs: list[tuple[str, Path]]) -> str:
    """Write every line to its WAV in one go. Returns the engine name."""
    if os.environ.get("KOKORO_PY"):
        spec = OUT / "tts_jobs.json"
        spec.write_text(json.dumps({
            "model_dir": os.environ["KOKORO_DIR"], "voice": os.environ.get("KOKORO_VOICE", "af_heart"),
            "speed": float(os.environ.get("KOKORO_SPEED", "1.0")),
            "lang": os.environ.get("KOKORO_LANG", "en-us"),
            "english_terms": META.get("english_terms", []),
            "lines": [{"text": t, "path": str(p)} for t, p in jobs]}))
        subprocess.run([os.environ["KOKORO_PY"], str(HERE / "tts_kokoro.py"), str(spec)], check=True)
        spec.unlink()
        return "kokoro"
    for text, path in jobs:
        subprocess.run([os.environ["PIPER"], "-m", os.environ["PIPER_MODEL"], "-f", str(path),
                        "--length-scale", "1.02", "--sentence-silence", "0.15"],
                       input=text.encode(), check=True, capture_output=True)
    return "piper"


def _duration(path: Path) -> float:
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


def _srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    scenes = json.loads((STORY / "narration.json").read_text())
    tts = bool(os.environ.get("PIPER") or os.environ.get("KOKORO_PY"))
    wavs = {}
    if tts:
        jobs = [(ln.get("say", ln["text"]), OUT / f"line_{si:02}_{li:02}.wav")
                for si, sc in enumerate(scenes) for li, ln in enumerate(sc["lines"])]
        print("TTS engine:", _synthesise(jobs))
        wavs = {p.name: p for _, p in jobs}
    t, clips, timeline = LEAD_IN, [], []
    for si, sc in enumerate(scenes):
        start, lines = t - (LEAD_IN if si == 0 else SCENE_PAD / 2), []
        for li, ln in enumerate(sc["lines"]):
            say = ln.get("say", ln["text"])
            if tts:
                wav = wavs[f"line_{si:02}_{li:02}.wav"]
                dur = _duration(wav)
                clips.append((t, wav))
            else:
                dur = len(say.split()) / 2.6
            lines.append({"text": ln["text"], "start": round(t, 3), "end": round(t + dur, 3)})
            t += dur + GAP
        t += SCENE_PAD
        timeline.append({"scene": sc["scene"], "start": round(start, 3), "lines": lines})
    total = t + TAIL
    for i, sc in enumerate(timeline):
        sc["end"] = timeline[i + 1]["start"] if i + 1 < len(timeline) else round(total, 3)

    sim = {m: {"steps": [{k: s[k] for k in ("id", "title", "actor", "legit", "status",
                                             "allowed", "rows", "amount", "control")}
                         for s in r["steps"]], "summary": r["summary"]}
           for m, r in both().items()}
    (OUT / "timeline.json").write_text(json.dumps(
        {"duration": round(total, 3), "currency": CURRENCY, "scenes": timeline, "sim": sim}, indent=1))

    cues = [ln for sc in timeline for ln in sc["lines"]]
    (OUT / "captions.srt").write_text("".join(
        f"{i}\n{_srt_time(c['start'])} --> {_srt_time(c['end'])}\n{c['text']}\n\n"
        for i, c in enumerate(cues, 1)))

    if tts:
        with wave.open(str(clips[0][1])) as w:
            RATE = w.getframerate()
        n = int(total * RATE)
        pcm = bytearray(n * 2)
        for start, wav in clips:
            with wave.open(str(wav)) as w:
                assert w.getframerate() == RATE and w.getsampwidth() == 2 and w.getnchannels() == 1
                data = w.readframes(w.getnframes())
            off = int(start * RATE) * 2
            pcm[off:off + len(data)] = data
            wav.unlink()
        with wave.open(str(OUT / "narration.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(bytes(pcm))
    print(f"Timeline: {total:.1f}s, {len(cues)} lines, audio={'yes' if tts else 'no'}")


if __name__ == "__main__":
    main()
