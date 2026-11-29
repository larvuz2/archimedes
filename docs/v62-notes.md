# Animatic v6.2: photoreal 0:00–0:14 and the approved narration

**Review file:** `review/marlin-animatic-v6.2.mp4`
**Side-by-side, Blender vs photoreal, all four shots:** `review/v6.2/shots_blender-vs-photoreal.mp4`

## What changed from v6.1

- **Narration.** The whole film uses the read the client approved in the voice check of 29 Nov (`review/v6.1/voice-check/`): Voice 1, the Drill Instructor, every line matched to the approved sample (`scripts/pick_vo_v61.py`). The mix is unchanged otherwise: `public/audio/v61/mix.flac`.
- **Photoreal plates for 0:05–0:14.** These replace the Blender plates with the process approved on shot 01 (`docs/v61-notes.md`).

| Plate | Cuts | Pick |
|---|---|---|
| `shot06`: Marlin on station, wide | 02-1, 0:05–0:07 | seed 2: foam where the swell meets the hull |
| `shot06b`: Marlin close-up ("the predator") | 02-1, 0:07–0:12 (two cuts) | seed 1 |
| `shotc1`: C2 · MISSION INCOMING, the satcom panel | 02-2, 0:12–0:14 (two cuts) | seed 2: seed 1 had a blooming moon, which the look bible rules out |

## Process

`scripts/seedance_shots.py` runs Seedance 2.5 in reference-to-video mode at 1080p.

**References**
- **@Video1:** the Blender plate. It gives the camera, composition, motion and timing.
- **@Image1:** the gray Marlin reference sheet (`public/assets/models/marlin-reference-sheet-gray.jpg`), the design the Blender model follows.

**Prompt**
- The shot-01 structure: copy only the camera and motion, and turn every previz element into the real thing.
- A Marlin description taken from the sheet: no markings, no lights, no one on board.
- A short description of the shot.
- The locked look block from `docs/look-bible.md`, word for word.
- NO MUSIC, and no text.

**The client's Starlink-panel image** (from the 23 Nov document) was not used as a reference. Its red "Starlink Panel" label and arrow could have been painted into the shot. The panel is modelled in the plate and described in the prompt.

**Exact length.** Seedance's shortest output is 4 s, and these plates are 3.0, 3.5 and 2.5 s. So:
1. Each plate is slowed to exactly 4.0 s (96 frames, motion-interpolated) for the model.
2. The model's result is sped back to the plate's exact length and frame count (72, 84 and 60 frames).

The edit's in-points, punch-ins and the satcom overlay therefore still line up.

**Overlay.** On the photoreal satcom plate the panel sits about 70 px right of the Blender track. The downlink graphic is nudged for that plate only, in `Satcom` in `src/v6/MarlinV6.tsx`.

**Audio from the model**, kept aside and not mixed:
- `shot06` and `shotc1`: clean water sounds.
- `shot06b`: a synth drone.

The files are `public/seedance/<shot>_photoreal.wav`.

**Runs:** six generations, two seeds per shot, all accepted by moderation. Each request, prompt and seed is saved in `public/seedance/<shot>_s<n>.json`.

## Edit

The v6 composition takes a `photo` map (Blender plate → photoreal plate). `Plate` plays the photoreal file wherever a cut's plate has one, with an optional reframe for that plate only.

| Composition | Cut |
|---|---|
| `Marlin` | v6.2 |
| `MarlinV61` | v6.1: shot 01 only |
| `MarlinV60` | v6.0 |

## Rebuild

```bash
python3 scripts/seedance_shots.py gen shot06 shot06b shotc1
python3 scripts/seedance_shots.py conform shot06 s2 && python3 scripts/seedance_shots.py conform shot06b s1 && python3 scripts/seedance_shots.py conform shotc1 s2
npx remotion render src/index.ts Marlin review/marlin-animatic-v6.2.mp4 --crf=17
```
