# Animatic v6.5: every shot photoreal

**Review file:** `review/marlin-animatic-v6.5.mp4`. No Blender footage is left in the film; every plate is a Seedance 2.5 generation. The narration and mix are the approved read (`public/audio/v61/mix.flac`), unchanged.
**Side-by-side (Blender, clay pass, photoreal) for this round's five shots:** `review/v6.5/blender-clay-photoreal.mp4`

## This round: 05 Shadow, 06 Stop, the finale

Method: the client's clay method (`docs/v64-notes.md`). The untextured clay render gives the camera and motion, and the approved frame (frame 0 of the fal go-fast, `public/seedance/look/approved_shot01_f0.jpg`) gives the look. That frame is also the go-fast's identity, so the boat matches the opening. Where Marlins appear, a photoreal Marlin frame from an approved shot is added as @Image2, for Marlin's design only.

| Plate | Where | Clay pass | Pick | Notes |
|---|---|---|---|---|
| `shoti1`: Marlins take station around the go-fast, from above | 05 Shadow (two cuts), finale SHADOW | 84 frames | seed 27 | Seeds 23–24 failed with a top-down Marlin as @Image2: one cut to another camera, the other turned the go-fast into a Marlin. The retry uses a side-on Marlin and says the large vessel is the go-fast and one high view is held. |
| `shot10`: standoff, the Marlin comes off the foil | 05 Shadow (two cuts), finale | 111 frames (from frame 34) | seed 22 | Seed 21 made the go-fast far too big at the start. |
| `shot10_ir`: Marlin's thermal camera | 05 Shadow (two cuts), the live inset, finale | 144 frames, rendered on the thermal camera (`10:ir`) | seed 23 | Real white-hot thermal footage of the opening's go-fast (T-top, crew, hot outboards). Seed 24 kept Blender's boat. Generated silent: the first two seeds were refused by fal's audio moderation. |
| `shot10h`: line of sight | 05 Shadow, finale | 72 frames (from frame 145) | seed 24 | Seed 23 was refused by audio moderation. |
| `shotz1`: the hero stop shot (V-net, foul, dead in the water) | 06 Stop, finale STOP | 199 frames (9 s for the model) | seed 30 | Seeds 25–26 opened with a close-up of the go-fast animated from @Image1. The rerun opens directly on the clay view and treats the images as stills. Generated silent. |

The finale's SPRINT cuts now play the photoreal 04 Close plates.

## Checks

- **Exact length:** every photoreal plate has its Blender plate's exact frame count, so in-points, punch-ins and tracked graphics line up. Checked on stills:
  - the TOI box and MARLIN labels (Isolate)
  - the thermal tags and the live inset
  - the line of sight
  - LEAD MARLIN, NET AWAY, PROP FOULED and TOI-01 · DIW in the hero shot
- **Hard cuts:** the hero and Isolate picks were scanned frame by frame for hard cuts, and they have none. Seedance's last frame is sometimes a stray (as in the opening clip); the conform drops it, and the edit never reaches the last frames.

## Rebuild

```bash
blender/render_clay.sh 10 10:ir 10h i1 z1
python3 scripts/seedance_shots.py gen --seeds 21,22 --clay shot10 shot10_ir
python3 scripts/seedance_shots.py gen --seeds 23,24 --clay shot10_ir shot10h shoti1
python3 scripts/seedance_shots.py gen --seeds 27,28 --clay shoti1
python3 scripts/seedance_shots.py gen --seeds 29,30 --clay shotz1
for p in "shot10 s22" "shot10_ir s23" "shot10h s24" "shoti1 s27" "shotz1 s30"; do python3 scripts/seedance_shots.py conform $p; done
npx remotion render src/index.ts Marlin review/marlin-animatic-v6.5.mp4 --crf=17
```
