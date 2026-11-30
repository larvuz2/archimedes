# v6.4: the clay method (lift + 04 Close). Status: ready, blocked on fal credit

## The method (client, 30 Nov)

1. **Clay pass.** The Blender shot is re-rendered with every material and texture removed: one matte grey for the vessels, a darker matte grey for the sea, a flat grey sky, no stars or moon disc, no spray or foam, and no motion blur. The camera, the vessel's motion and the frame count are identical to the plate.
   - Command: `blender/render_clay.sh 07 09 r2 t1`, which runs `blender/previz.py --clay`.
   - Output: `public/blender/clay/`.
   - Blender's Workbench (clay) engine needs a GPU, so the pass uses Cycles with the materials overridden: about 2 s per frame at 1280×720.
2. **Look.** The images are frames of photoreal shots the client already approved (`public/seedance/look/`), for lighting, colour, atmosphere, sea and materials. Each shot gets the two closest in angle:

| Shot | Approved frames |
|---|---|
| `shot07` (the lift) | shot06 frame 40 (wide, on station) + shotk1 frame 30 (strut and white water) |
| `shot09` (the run) | shot06 frame 40 + shotk1 frame 30 |
| `shotr2` (head-on) | shot06b frame 40 (close, moon in frame) + shotk1 frame 30 |
| `shott1` (top-down) | shotc1 frame 30 (looking down on the deck) + shotk1 frame 30 |

3. **Prompt.** `scripts/seedance_shots.py`, `prompt_clay`. It asks for:
   - **From the clay video:** exactly its camera movement, framing and the vessel's motion, frame for frame, and nothing else.
   - **From the approved frames:** their lighting, colour, atmosphere, sea and materials.
   - **Also:** where the white water and wake go, since the clay pass has none.
   - The locked look block, word for word.
   - NO MUSIC.

   Lengths are handled as before: the plates are slowed to whole seconds for the model, and the result is sped back to the exact frame count.

**Preview of the inputs:** `review/v6.4/clay-method_preview.mp4`. For each shot it shows the Blender plate, the clay pass and the two approved frames.

## Status

- The clay passes (120, 144, 42 and 55 frames) and the approved frames are done.
- The edit is wired: the 04 Close cuts use `Plate`, and its strut and go-fast cuts already play the photoreal plates.
- **Blocked:**
  - **fal:** refuses every request with "User is locked. Reason: Exhausted balance. Top up your balance at fal.ai/dashboard/billing".
  - **Higgsfield:** has Seedance 2.5 too, but one 5-second 1080p generation costs 80 credits and the balance is 17.

## When fal is topped up

```bash
python3 scripts/seedance_shots.py gen --seeds 11,12 --clay shot07 shot09 shotr2 shott1   # 8 generations, about 5 min
python3 scripts/seedance_shots.py conform shot07 s11    # etc., for the picked seed of each shot
# src/Root.tsx: PHOTO_V64 = {...PHOTO_V63, ...PHOTO_V64_PENDING}
npx remotion render src/index.ts Marlin review/marlin-animatic-v6.4.mp4 --crf=17
```
