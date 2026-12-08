"""Step 1b of the video build: an original background music bed, ducked under the voice.

Synthesised from scratch with numpy (no samples, no licensed music), so it is safe
to publish. It follows the story: a darker minor progression while the problem
and the API-key-only run play, then a brighter major progression from the moment
Verify is connected. Music drops by about 10 dB whenever the narrator speaks.

Run after build_audio:  python3 -m video.music   -> out/music.wav (44.1 kHz stereo)
"""

from __future__ import annotations

import json
import sys
import wave
from pathlib import Path

import numpy as np

OUT = (Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent) / "out"
SR = 44_100
BPM = 96
BEAT = 60 / BPM
BAR = 4 * BEAT

# MIDI notes, one chord per bar.
DARK = [(57, 60, 64), (53, 57, 60), (50, 53, 57), (52, 56, 59)]    # Am  F  Dm  E
BRIGHT = [(48, 55, 64), (55, 59, 62), (57, 60, 64), (53, 57, 60)]  # C   G  Am  F
BRIGHT_SCENES = {"arch", "verify", "values", "close", "withverify"}

BASE_DB, DUCK_DB = -17.0, -27.0


def hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):  # small enough to run in a second or two
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def pad_chord(notes, n: int, rng) -> np.ndarray:
    t = np.arange(n) / SR
    out = np.zeros(n)
    for m in notes:
        for det in (-0.08, 0.0, 0.08):          # three slightly detuned voices
            f = hz(m + det)
            ph = rng.uniform(0, 2 * np.pi)
            out += np.sin(2 * np.pi * f * t + ph) + 0.35 * np.sin(4 * np.pi * f * t + ph) \
                + 0.12 * np.sin(6 * np.pi * f * t + ph)
    env = np.minimum(1, t / 0.9) * np.minimum(1, (t[-1] - t + 1e-3) / 0.6)
    return out * env / (len(notes) * 3)


def pluck(m: int, n: int) -> np.ndarray:
    t = np.arange(n) / SR
    f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 7)


def main() -> None:
    tl = json.loads((OUT / "timeline.json").read_text())
    total = tl["duration"]
    n = int(total * SR)
    rng = np.random.default_rng(7)
    pad, bass, arp = np.zeros(n), np.zeros(n), np.zeros(n)
    bright_from = min(s["start"] for s in tl["scenes"] if s["scene"] in BRIGHT_SCENES)

    bars = int(np.ceil(total / BAR))
    for b in range(bars):
        t0 = b * BAR
        bright = t0 >= bright_from - BAR / 2
        prog = BRIGHT if bright else DARK
        chord = prog[b % 4]
        i0 = int(t0 * SR)
        seg = min(int((BAR + 0.6) * SR), n - i0)
        if seg <= 0:
            break
        pad[i0:i0 + seg] += pad_chord(chord, seg, rng)
        # sub bass on the root, two notes a bar
        for k in range(2):
            j = int((t0 + k * 2 * BEAT) * SR)
            m = min(int(2 * BEAT * SR), n - j)
            if m > 0:
                tt = np.arange(m) / SR
                bass[j:j + m] += np.sin(2 * np.pi * hz(chord[0] - 12) * tt) * np.minimum(1, tt / 0.02) * np.exp(-tt * 1.2)
        # soft eighth-note arpeggio, only once the story turns positive
        if bright:
            pattern = [chord[0] + 12, chord[1] + 12, chord[2] + 12, chord[1] + 12] * 2
            for k, m_note in enumerate(pattern):
                j = int((t0 + k * BEAT / 2) * SR)
                m = min(int(0.6 * SR), n - j)
                if m > 0:
                    arp[j:j + m] += pluck(m_note, m) * (0.9 if k % 2 == 0 else 0.6)

    pad = lowpass(pad, 1800)
    left = 0.55 * pad + 0.45 * bass + 0.22 * np.roll(arp, int(0.012 * SR))
    right = 0.55 * np.roll(pad, int(0.008 * SR)) + 0.45 * bass + 0.22 * arp

    # level, ducking under every narration line, fades
    gain_db = np.full(n, BASE_DB)
    t = np.arange(n) / SR
    for sc in tl["scenes"]:
        for ln in sc["lines"]:
            a, b = ln["start"] - 0.25, ln["end"] + 0.35
            ramp_in = np.clip((t - a) / 0.25, 0, 1)
            ramp_out = np.clip((b - t) / 0.4, 0, 1)
            depth = np.minimum(ramp_in, ramp_out)
            gain_db = np.minimum(gain_db, BASE_DB + (DUCK_DB - BASE_DB) * depth)
    fade = np.minimum(1, t / 2.0) * np.minimum(1, (total - t) / 3.0)
    peak = max(np.abs(left).max(), np.abs(right).max(), 1e-9)
    g = 10 ** (gain_db / 20) * fade / peak
    stereo = np.stack([left * g, right * g], axis=1)

    pcm = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    with wave.open(str(OUT / "music.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print(f"music.wav: {total:.1f}s, dark until {bright_from:.1f}s, then bright")


if __name__ == "__main__":
    main()
