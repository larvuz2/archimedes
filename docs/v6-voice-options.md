# Animatic v6.0: military narrator options

**Client note (28 Nov):** "more military voice! tough!"

**Samples:** `review/voice-options/`. Each clip is the same 10-second window of v6.0 (0:20.6–0:30.6, from the 01 SPRINT slam through the 02 SHADOW slam). The picture, music, effects and mix are unchanged; only the narrator differs.

The lines in the window:
- "The nearest Marlins vector in."
- "Fifty miles in thirty minutes."
- "They close on the contact."

| Clip | Character | How it reads |
|---|---|---|
| `marlin-v6.0_voice-1_drill-instructor.mp4` | Voice 1 · Drill Instructor | The deepest and grittiest of the three, menacing and deliberate. It won both toughness comparisons against the v6.0 narrator. |
| `marlin-v6.0_voice-2_operator.mp4` | Voice 2 · Operator | Low and raspy, calm and cold, clipped: controlled rather than loud. |
| `marlin-v6.0_voice-3_gunnery-sergeant.mp4` | Voice 3 · Gunnery Sergeant | A higher voice, faster and more urgent, like a situation report under pressure. |

## How they were chosen

1. **Audition** (`scripts/vo_audition_military.py`): 11 ElevenLabs voices, each read three ways (commander, drill sergeant, special-forces operator). Four MiniMax voices were designed from character briefs: Marine drill instructor, special-forces team leader, Navy commanding officer and gunnery sergeant.
2. **Comparison** (`scripts/vo_ab_military.py`): each candidate was compared head to head with the v6.0 narrator (Clyde), in both orders, and asked which is "tougher and more military". The shortlist was then compared again with the question reworded.
   - The stock ElevenLabs voices came back as "polished trailer narrator" or "announcer".
   - Only the designed voices matched or beat the current read on toughness.
3. **Recording** (`scripts/generate_vo_military.py`): four takes per option. Each take's lines were checked for words (Whisper) and for glitches and shouting (listening model).
4. **Final clips:** each clip was checked in the mix.
   - Every word is right.
   - There is no shouting, no glitches and no other voices.
   - Tough and military: 8–9 out of 10. Natural: 9–10. Voice sits in the mix: 9.

The designed voices are saved in `public/audio/v6/military/voice_ids.json`, so the chosen voice can record the whole script.

## Rebuild

```bash
python3 scripts/generate_vo_military.py 4
/opt/venv-audio/bin/python scripts/build_voice_samples_v6.py review/voice-options/marlin-v6.0_voice-1_drill-instructor.mp4 public/audio/v6/military/voice-1_drill-instructor "VOICE 1 · DRILL INSTRUCTOR"
```

`build_voice_samples_v6.py` uses the v6.0 soundtrack (music and effects ducked for the new lines) and v6.0's master gain.
