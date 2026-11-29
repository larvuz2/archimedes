# Animatic v6.3: photoreal 03 Task (fan and strut)

**Review file:** `review/marlin-animatic-v6.3.mp4`. It is v6.2 plus two photoreal plates in 03 Task (0:14–0:21).
**Side-by-side:** `review/v6.3/03-task_blender-vs-photoreal.mp4`. It includes the rejected try for the lift shot.

| Plate | Cuts in 03 Task | Result |
|---|---|---|
| `shotf1`: the fan comes alive | 0:16–0:17 | **Photoreal** (round 2, seed 3): a wet metal duct and propeller spinning up, with real white water off the stern. |
| `shot07`: the lift onto the foil | 0:18–0:20, three quick cuts | **Still Blender.** Four rounds kept reproducing the previz particle spray (below). |
| `shotk1`: the strut slicing the surface | 0:20–0:21 | **Photoreal** (round 3, seed 5): a riveted, wet hull and a real sheet of white water and mist off the strut. |

`shotk1` also appears in 04 Close and the finale. Those cuts stay Blender until their section is converted. The swap is a one-line change in `PHOTO_V63` (`src/Root.tsx`).

The narration and mix are unchanged from v6.2 (the approved read).

## What it took

All rounds use `scripts/seedance_shots.py`: Seedance 2.5, Blender plate as @Video1, look block, NO MUSIC. Each round's request, prompt and seed is in `public/seedance/<shot>_s<n>.json`.

1. **Round 1** (seeds 1–2): the shot-06 process, with the gray reference sheet as the only image.
   - All three came back nearly identical to the Blender plates, with CG spray and a flat look.
   - A CG reference sheet gives the model no real-world target.
2. **Round 2** (seeds 3–4): a photoreal Marlin frame from the storyboard frames is added as @Image2: `a07` "Lift" for the fan and lift, `a09` "The run" for the strut. The prompt asks the shot to look like that photo, not the previz, and calls the white streaks placeholder particles to be replaced by real water.
   - **The fan:** solved.
   - **The strut:** better.
   - **The lift:** unchanged.
3. **Round 3** (seeds 5–6): a softened (blurred) reference, so it can carry only camera and motion.
   - **The strut:** solved.
   - **The lift:** the model copied the blur. Its second seed was refused by fal's audio moderation.
4. **Round 4** (seeds 7–8): the editing task on the lift.
   - Same previz spray.
   - The outputs came back 4.7 s, not 5.0 s.

## The lift shot: options

`shot07` is a wide shot in which a small vessel is mostly spray, and the plate's bright particles dominate what the model sees.

1. **New camera, photoreal.** Generate the lift from the photoreal "Lift" frame (`a07`) as a start image, with a camera close to the plate's but not identical. This breaks the "exact same camera" rule for this one shot (three 0.6-second cuts, no tracked overlays).
2. **Fix the plate.** Re-render `shot07` in Blender with denser, softer white-water spray, closer to real water, then run it through Seedance again.
3. **Leave it as Blender** until the rest of the film is converted.

## Rebuild

```bash
python3 scripts/seedance_shots.py gen shotf1 shot07 shotk1                 # round 1
python3 scripts/seedance_shots.py gen --seeds 3,4 shotf1 shot07 shotk1     # round 2 (+ photoreal Marlin frame)
python3 scripts/seedance_shots.py gen --seeds 5,6 --soft shot07 shotk1     # round 3 (softened reference)
python3 scripts/seedance_shots.py gen --seeds 7,8 --edit shot07            # round 4 (editing task)
python3 scripts/seedance_shots.py conform shotf1 s3 && python3 scripts/seedance_shots.py conform shotk1 s5
npx remotion render src/index.ts Marlin review/marlin-animatic-v6.3.mp4 --crf=17
```
