# Customer video: API Connect + IBM Verify (2 min 32 s)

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
| 0:28 | 2 API key only | Ten requests flip to **200**. Counters: **0 of 7** stopped, **19** records, **$35,300 CAD**, **0 of 10** traced | Meet a fictional Canadian insurer… With API keys only, every one of them gets through… |
| 0:57 | 3 Add IBM Verify | Verify and AD light up; the gateway's six checks tick on | Now connect IBM Verify… On every call, the gateway checks the Verify token… |
| 1:21 | 4 The result | Each abuse row turns blue with the control that stopped it. Counters: **7 of 7**, **0**, **$0**, **3 of 3** traced | The leaked key, on its own, is refused. The leaver's session dies… Seven of seven stopped. Zero records. Zero dollars… |
| 1:55 | 5 The value | Six value tiles | A stolen key is no longer enough. Offboarding reaches every API. RBAC and ABAC in one place. Risky sign-ins challenged. AI agents with delegated authority. No change for developers. |
| 2:18 | Close | "The key says which app. Verify says who, and whether they may." Proof-of-value call to action | Start small: a proof of value on your top three APIs, with your own Active Directory… |

The full narration is in `narration.json`. `text` is what the caption shows. `say` is used when the spoken
form differs, for example "$35,300 CAD" is read as "thirty-five thousand, three hundred Canadian dollars".

## Rebuild or change it

The voice is generated locally by [Piper](https://github.com/rhasspy/piper) (en_US "lessac", a female voice, high quality).
For a male voice, download `en_US-ryan-high` the same way.
No text is sent to an online service.

```bash
python3 -m venv /tmp/piper && /tmp/piper/bin/pip install piper-tts
```

```bash
curl -L -o /tmp/piper/voice.onnx https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/high/en_US-lessac-high.onnx
```

```bash
curl -L -o /tmp/piper/voice.onnx.json https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/high/en_US-lessac-high.onnx.json
```

```bash
PIPER=/tmp/piper/bin/piper PIPER_MODEL=/tmp/piper/voice.onnx python3 -m video.build_audio
```

```bash
python3 -m video.music
```

```bash
node video/render.js
```

**Music.** `video/music.py` synthesises the bed from scratch with numpy, so there are no samples and no licensing
questions. It uses a minor progression while the problem plays and turns major when Verify is connected. It sits
about 20 dB under the voice and ducks further on every spoken line. Change `BASE_DB` / `DUCK_DB` to make it louder
or quieter, or render with `node video/render.js --no-music` for voice only.

`node video/render.js --stills 20,60,100` writes single frames to `out/` for a quick check. It needs
Playwright with Chromium, and ffmpeg.

**To use your own voice**, run `python3 -m video.build_audio` without `PIPER`. Lines are then timed at a
natural reading pace and the video renders silent with captions. Record the narration against
`out/captions.srt` and mix it in with your editor.

**For a US audience**, set `CURRENCY = "USD"` in `apic_demo/money.py`, change "Canadian insurer" and
"Canadian dollars" in `narration.json`, and rebuild both steps.
