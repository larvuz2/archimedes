# Animatic v6.4: the clay method (the lift + 04 Close)

## The method (client, 30 Nov)

1. **Clay pass.** The Blender shot is re-rendered with every material and texture removed: one matte grey for the vessels, a darker matte grey for the sea, a flat grey sky, no stars or moon disc, no spray or foam, and no motion blur. The camera, the vessel's motion and the frame count are identical to the plate.
   - Command: `blender/render_clay.sh 07 09 r2 t1`, which runs `blender/previz.py --clay`.
   - Output: `public/blender/clay/`.
   - Blender's Workbench (clay) engine needs a GPU, so the pass uses Cycles with the materials overridden: about 2 s per frame at 1280×720.
2. **Look.** One approved frame, the client's pick: frame 0 of the fal go-fast output from the first sequence (`public/seedance/look/approved_shot01_f0.jpg`). It sets the lighting, colour, atmosphere, sky and sea for every shot. The prompt says to take only the look from it, not the boat.
   - The top-down shot (`shott1`) also gets a photoreal Marlin frame from above (`shotc1` frame 30) as @Image2, for the vessel's design only. With the go-fast frame alone, the model turned the Marlin into the go-fast, crew and cargo included.
3. **Prompt.** `scripts/seedance_shots.py`, `prompt_clay`. It asks for:
   - **From the clay video:** exactly its camera movement, framing and the vessel's motion, frame for frame, and nothing else.
   - **From the approved frames:** their lighting, colour, atmosphere, sea and materials.
   - **Also:** where the white water and wake go, since the clay pass has none.
   - The locked look block, word for word.
   - NO MUSIC.

   Lengths are handled as before: the plates are slowed to whole seconds for the model, and the result is sped back to the exact frame count.

**Preview of the inputs:** `review/v6.4/clay-method_preview.mp4`. For each shot it shows the Blender plate, the clay pass and the two approved frames.

## Result

**Review file:** `review/marlin-animatic-v6.4.mp4`. Photoreal from 0:00 to 0:29 (01–04).
**Side-by-side (Blender, clay pass, photoreal):** `review/v6.4/blender-clay-photoreal.mp4`

| Shot | Pick | Notes |
|---|---|---|
| `shot07`, the lift (03 Task) | seed 12 | Solved, after four failed rounds with the textured plate: real misty white water as Marlin lifts onto the foil, on the exact clay camera. Seed 11 was refused by fal's audio moderation. |
| `shot09`, the run (04 Close) | seed 12 | Both seeds good. Seed 12 has more detail in the wet hull and the spray off the strut. |
| `shotr2`, head-on (04 Close) | seed 12 | Both follow the approach exactly. Seed 12 has less moon glow. |
| `shott1`, top-down (04 Close) | seed 14 | The rerun with the Marlin identity frame. Seed 13 copied that frame's angle instead of the clay camera. |

04 Close's strut cuts (`shotk1`) and its "boat, unaware" cut (`shot01`) use the existing photoreal plates. The narration and mix are unchanged (the approved read).

**Still Blender:** 05 Shadow onward, and the finale's SPRINT cuts, which reuse the 04 Close shots.

## Rebuild

```bash
blender/render_clay.sh 07 09 r2 t1
python3 scripts/seedance_shots.py gen --seeds 11,12 --clay shot07 shot09 shotr2 shott1
python3 scripts/seedance_shots.py gen --seeds 13,14 --clay shott1      # with the Marlin identity frame
python3 scripts/seedance_shots.py conform shot07 s12 && python3 scripts/seedance_shots.py conform shot09 s12
python3 scripts/seedance_shots.py conform shotr2 s12 && python3 scripts/seedance_shots.py conform shott1 s14
npx remotion render src/index.ts Marlin review/marlin-animatic-v6.4.mp4 --crf=17
```
