# Customer video: API Connect + IBM Verify (2 min 31 s)

`out/apic-verify-demo.mp4` is a 1920×1080, 25 fps video with a female voiceover, an original music bed and
burned-in captions.
`out/captions.srt` holds the same captions as a separate subtitle track, for players and
LinkedIn/YouTube uploads that prefer one.

All numbers on screen come from the simulation in `apic_demo/`, so the video, the interactive page and the
docs always agree. The company, people, keys and amounts are fictional, and amounts are in CAD.

## Storyboard

| Time | Chapter | On screen | Voiceover |
|---|---|---|---|
| 0:00 | Title | "Every API call, tied to a person." API Connect + Verify + Active Directory | Every API call, tied to a person. This is IBM API Connect, integrated with IBM Verify. |
| 0:09 | 1 The problem | Developer → Portal → **API key** → App → Gateway → Backends; the key is copied four times; three facts | Most API programs start with API keys… a key identifies an application, never the person using it. Anyone who copies it gets the same access, and it keeps working after that person leaves. |
| 0:27 | 2 API key only | Ten requests flip to **200**. Counters: **0 of 7** stopped, **19** records, **$35,300 CAD**, **0 of 10** traced | Meet a fictional Canadian insurer… With API keys only, every one of them gets through… |
| 0:56 | 3 Add IBM Verify | Verify and AD light up; the gateway's six checks tick on | Now connect IBM Verify… On every call, the gateway checks the Verify token… |
| 1:20 | 4 The result | Each abuse row turns blue with the control that stopped it. Counters: **7 of 7**, **0**, **$0**, **3 of 3** traced | The leaked key, on its own, is refused. The leaver's session dies… Seven of seven stopped. Zero records. Zero dollars… |
| 1:55 | 5 The value | Six value tiles | A stolen key is no longer enough. Offboarding reaches every API. RBAC and ABAC in one place. Risky sign-ins challenged. AI agents with delegated authority. No change for developers. |
| 2:17 | Close | "The key says which app. Verify says who, and whether they may." Proof-of-value call to action | Start small: a proof of value on your top three APIs, with your own Active Directory… |

The full narration is in `narration.json`. `text` is what the caption shows. `say` is used when the spoken
form differs, for example "$35,300 CAD" is read as "thirty-five thousand, three hundred Canadian dollars".

## Rebuild or change it

The voice is generated locally by [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) (open-weight, Apache 2.0)
with the female voice `af_heart`. No text is sent to an online service. Other natural female voices to try:
`af_bella`, `af_sarah`, `bf_emma` (British). The older Piper engine still works (`PIPER` / `PIPER_MODEL`), but it
sounds more synthetic.

```bash
python3 -m venv /tmp/kokoro && /tmp/kokoro/bin/pip install kokoro-onnx soundfile
```

```bash
curl -L -o /tmp/kokoro/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
```

```bash
curl -L -o /tmp/kokoro/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

```bash
KOKORO_PY=/tmp/kokoro/bin/python KOKORO_DIR=/tmp/kokoro KOKORO_VOICE=af_heart python3 -m video.build_audio
```

```bash
python3 -m video.music
```

```bash
node video/render.js
```

`KOKORO_SPEED` (default `1.0`) makes the narration faster or slower.

**Music.** `video/music.py` synthesises the bed from scratch with numpy, so there are no samples and no licensing
questions. It uses a minor progression while the problem plays and turns major when Verify is connected. It sits
about 20 dB under the voice and ducks further on every spoken line. Change `BASE_DB` / `DUCK_DB` to make it louder
or quieter, or render with `node video/render.js --no-music` for voice only.

`node video/render.js --stills 20,60,100` writes single frames to `out/` for a quick check. It needs
Playwright with Chromium, and ffmpeg.

**To use your own voice**, run `python3 -m video.build_audio` without `KOKORO_PY` or `PIPER`. Lines are then timed at a
natural reading pace and the video renders silent with captions. Record the narration against
`out/captions.srt` and mix it in with your editor.

**For a US audience**, set `CURRENCY = "USD"` in `apic_demo/money.py`, change "Canadian insurer" and
"Canadian dollars" in `narration.json`, and rebuild both steps.

## Second video: the DemoBank use case

`demobank/out/demobank-apic-verify.mp4` (2 min 58 s) follows the DemoBank use case document:

1. The story
2. API Connect with a fragmented third-party identity stack
3. API Connect with IBM Verify as the identity control plane
4. The five scenes side by side: partner onboarding, risky payment, AI agent, identity attack, leaver and audit
5. The value table
6. The positioning line

It uses the same Heart voice and music engine. Amounts are in CAD.

```bash
KOKORO_PY=/tmp/kokoro/bin/python KOKORO_DIR=/tmp/kokoro KOKORO_VOICE=af_heart KOKORO_SPEED=1.1 python3 -m video.build_audio video/demobank
```

```bash
python3 -m video.music video/demobank
```

```bash
node video/render.js video/demobank
```

## French version (Canadian French)

`demobank-fr/out/demobank-apic-verify-fr.mp4` (5 min) is the DemoBank film in Canadian French, extended with two flow walkthroughs: after each architecture diagram, the narration follows every flow step by step (developer onboarding, mobile app call, AI agent, then governance and detection with Verify). Only the boxes and wires of the current step stay lit, a dot travels along each wire, and a label names the step. The steps are defined in `FLOWS` in `film.html`, one per narration line of the `flowa` and `flowb` scenes. Every on-screen label, the captions and the narration are translated. Amounts follow the Quebec convention (`45 000 $ CA`).

The narrator is Kokoro's French female voice `ff_siwis`, because Heart is English only. Product names and usual English terms (IBM Verify, API Connect, DataPower Gateway, Developer Portal, SaaS, passkey…) stay in English on screen and are spoken with English pronunciation: `meta.json` lists them as `english_terms`, and `tts_kokoro.py` phonemizes those words as English inside the French sentence. A few lines also carry a spoken form in `narration.json`, such as "i a" for "IA" and amounts spelled out.

```bash
KOKORO_PY=/tmp/kokoro/bin/python KOKORO_DIR=/tmp/kokoro KOKORO_VOICE=ff_siwis KOKORO_LANG=fr-fr KOKORO_SPEED=1.15 python3 -m video.build_audio video/demobank-fr
```

```bash
python3 -m video.music video/demobank-fr
```

```bash
node video/render.js video/demobank-fr
```
