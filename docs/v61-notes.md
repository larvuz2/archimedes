# Animatic v6.1: Drill Instructor narrator and photoreal opening (test)

**Review file:** `review/marlin-animatic-v6.1.mp4`. It is v6.0 with two changes, both asked for on 29 Nov.

## 1. Narrator: Voice 1, the Drill Instructor

The client chose Voice 1 from the three military options (`docs/v6-voice-options.md`). All 14 lines were recorded again in that voice, which is the MiniMax voice designed as "marine" with emotion "angry". The id is in `public/audio/v6/military/voice_ids.json`.

**Takes**
- Four takes per group, in the same groups as v6.0: `scripts/generate_vo_v61.py`.
- Each take was checked for words (Whisper) and for glitches and shouting (listening model): `scripts/pick_vo_v5.py public/audio/v61/vo`.
- "The nearest Marlins vector in / Fifty miles in thirty minutes / They close on the contact" are the exact takes from the approved sample.
- Where two clean takes were close, the lower, deeper one was kept, to match that sample (lines 1 and 5). Line 2 had only one clean take.

**Mix**
- The v6.0 soundtrack and the v6.0 cue points: `scripts/build_audio_v61.py`.
- No line had to move, and none runs into a slam or the net launch.
- −13.8 LUFS, true peak −1.9 dBFS.

**Listening review, full mix**
- All 14 lines are heard in order, in the same voice throughout.
- No line is shouted or out of character.
- No glitches, no other voices, and the audio never goes blank.
- Tough and military: 9/10. The narrator sits in the mix: 8/10.

## 2. Photoreal opening: 01 The Boat (0:00–0:05)

This is a test of replacing the Blender previz with photoreal footage. Only the opening go-fast shot is replaced; every other shot is still Blender.

- **Model:** Seedance 2.5 on fal (`bytedance/seedance-2.5/us/reference-to-video`), 1080p.
- **References:**
  - **@Video1:** the Blender plate of shot 01 (`public/blender/shot01.mp4`: 4.0 s, 96 frames), for camera, composition and timing.
  - **@Image1:** the go-fast image (`public/frames/v2/a01.jpg`), for the boat.
- **Prompt:** `scripts/seedance_v61.py`. It asks for:
  - the exact camera move, framing, timing and 4-second duration of the plate
  - every previz element turned into its real counterpart
  - the locked look block from `docs/look-bible.md`, word for word
  - "NO MUSIC", with only diegetic effects
  - no text
- **Edit:** the result replaces the plate in the edit's three opening cuts, with the same in-points and punch-ins.
  - Cut 2 is reframed slightly (`photo` in `src/v6/MarlinV6.tsx`) because the photoreal boat sits a little higher in frame.
  - The overlays are unchanged.

**Runs**

| Run | Mode | Result |
|---|---|---|
| Round 1, `edit` | editing | Follows the plate, but keeps the previz look: mannequin crew, streak spray. Came back 3.7 s, not 4.0 s. |
| Round 1, `ref` | reference, 4 s | Same camera and 4.04 s, but still mannequins and CG surfaces. |
| Round 2, `ref2a` | reference, 4 s | Refused by fal's moderation on the generated audio ("sensitive content"). |
| **Round 2, `ref2b`** | **reference, 4 s** | **Used.** Real go-fast as in the boat image, tarp-wrapped bales, real crew, real water and spray. Same camera path (bow wave, then back to the crew, moon path behind them). 4.04 s, 97 frames at 24 fps. |

The round-2 prompt names each previz element and what it becomes: the hull, the boxes as bales, the figures as men, the streaks as spray. That is what moved the result from restyled CG to live action. The look block stays the same for all future shots.

**Audio:** despite "NO MUSIC" and the engine and spray instructions, Seedance returned stylized trailer booms; the listening model flags them as music. They are not used in the mix: the opening keeps v6.0's designed outboard sound. The audio is saved as `public/seedance/shot01_photoreal.wav`.

**Files**
- `public/seedance/shot01_photoreal.mp4`: the H.264 plate used in the edit.
- `public/seedance/shot01_ref2b.mp4`: Seedance's original file, with its audio.
- `public/seedance/*.json`: the request, prompt and seed of every run.
- `review/v6.1/shot01_blender-vs-photoreal.mp4`: side-by-side comparison.

## Rebuild

```bash
python3 scripts/generate_vo_v61.py 4 && /opt/venv-audio/bin/python scripts/pick_vo_v5.py public/audio/v61/vo
/opt/venv-audio/bin/python scripts/build_audio_v61.py
python3 scripts/seedance_v61.py ref2b
npx remotion render src/index.ts Marlin review/marlin-animatic-v6.1.mp4 --crf=17
```

`npx remotion render src/index.ts MarlinV60 …` still renders v6.0.

The selected takes are listed in `public/audio/v61/vo/picks.json`. The Seedance step needs the H.264 conversion described in the script's header.
