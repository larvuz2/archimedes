# Animatic v6.0: client updates of 23 Nov

**Source:** `archimedesVideo_Updates.docx`, "Updates to Marlin Demo relative to Animatic v4.0". Saved as `docs/reference/archimedesVideo_Updates.docx`.

**Review file:** `review/marlin-animatic-v6.0.mp4` (60 s, 1080p, 24 fps).

v6.0 is the v4.0 film (its structure, beat grid and score) with every change in the document applied:
- the option B narrator (Clyde, deep), chosen in v5.1
- v5.1's larger on-screen text
- v5.2's rule that the audio never goes blank

## Voiceover edits

| VO (animatic v4.0) | VO Updated | v6.0 |
|---|---|---|
| A boat is running dark for the coast | Same | ✅ "A boat is running dark for the coast." (0:01) |
| Marlin is already out there | Same | ✅ "Marlin is already out there." (0:05) |
| Waiting | Same | ✅ "Waiting." (0:08) |
| Always ready | Same | ✅ "Always ready." (0:10) |
| It detects the contact | It receives the mission | ✅ "It receives the mission." (0:15) |
| The nearest Marlins vector in | Same | ✅ "The nearest Marlins vector in." (0:22) |
| 50 miles in 30 minutes | Same | ✅ "Fifty miles in thirty minutes." (0:24), with "50 NM · 30 MIN*" and "*Design target" on screen |
| They isolate the contact | They close on the contact | ✅ "They close on the contact." (0:27, inside 04 Close) |
| And they stay on it | And they stay on it | ✅ "And they stay on it." (0:36) |
| Until partners arrive | Until authorization arrives | ✅ "Until authorization arrives." (0:38). "C2 · STOP AUTHORIZED" appears as the line ends. |
| Detect | Sprint | ✅ "Sprint." (0:49) |
| Isolate | Shadow | ✅ "Shadow." (0:51) |
| Surveil | Stop | ✅ "Stop." (0:53) |
| Marlin | Marlin | ✅ "Marlin." (0:56) |

**How the lines were checked:**
- Each line was recorded in four takes in the option B voice. The take kept is the one with the most vocal energy in a low register whose words Whisper heard exactly and that the listening check found free of glitches and shouting (`scripts/generate_vo_v6.py`, `scripts/pick_vo_v5.py --deep`).
- In the final film, the listening model transcribes all 14 lines in order.

## Scene edits

| Scene (animatic v4.0) | Scene Updated | v6.0 |
|---|---|---|
| 01: The Boat (0:01 – 0:04) | Same | ✅ Same shots and sound as v4.0 (0:00–0:05) |
| 02-1: Marlin Waits (0:04 – 0:11) | Same | ✅ Same shots as v4.0, with "MARLIN ON STATION" (0:05–0:12) |
| 02-2: Marlin Waits (0:11 – 0:14) | Replace: "Sensor ∙ Searching" with "C2 ∙ Mission Incoming" | ✅ "C2 · MISSION INCOMING" (0:12–0:14). The sensor sweep, "SENSOR · SEARCHING / CONTACT" and the thermal glimpses are gone. |
| | Comms going to a flat starlink panel on the hull | ✅ The flat satcom (Starlink-style) panel is on the Marlin's forward deck, as in the reference image. A new 3D shot (c1) shows the link coming down from the sky to the panel, with pulses and receive rings. The sound is a downlink sweep, data bursts and an incoming tone. |
| 03 Detect (0:14 – 0:21) | 03 Task (0:14 – 0:21): Remove 01 DETECT label (no label) | ✅ 03 Task (0:14–0:21) carries no label: no "01 DETECT" slam and no tag. Marlin's "detect" ping is removed; a C2 tone marks the tasking. |
| 04-1 Isolate (0:21 – 0:30) | 04 Close (0:21 – 0:30): Shorten slightly | ✅ 04 Close is 0:21.1–0:29.2, two beats (1.2 s) shorter than v4.0. |
| | Remove scenes with 3 Marlins traveling together (although it looks cool, it's not accurate as they'd be coming from different directions) | ✅ Every shot of three Marlins running together is removed (both cuts of shot v1, here and in the three-word finale). Single-Marlin shots replace them: the run, head-on, the strut, top-down. The only remaining shot with three Marlins shows them arriving from different directions to take station around the boat. |
| | Replace: "02 ISOLATE" with "01 SPRINT" | ✅ "01 SPRINT" slam and tag (0:21) |
| 04-2 Isolate (0:30 – 0:34) and 05-1 Surveil (0:34 – 0:38) | 05 Shadow (0:30 – 0:38): Replace 02 Isolate and 03 Surveil with 02 Shadow | ✅ 05 Shadow (0:29.2–0:38.4) with one "02 SHADOW" slam and tag. "02 ISOLATE" and "03 SURVEIL" are gone; the display reads "SHADOWING", then "EYES ON · LIVE". |
| 05-2 Surveil (0:38 – 0:46) | 06 Stop (0:38 – 0:46): Replace scene with version of Shots 9-11 from Animatic v5.2 turned into a single frame from shot 11's perspective view; this should be the hero shot and climax of the video | ✅ 06 Stop (0:38.4–0:46.5) is one continuous 8-second hero shot (z1) from shot 11's high side view, with no cut: the net launch, the swerve, the foul and dead in the water. Callouts: "03 STOP", "NOTIONAL STOP PROFILE", "NET AWAY", "PROP FOULED", "TOI-01 · DIW". It is the climax of the sound: the biggest hit lands on the foul, the score ducks under the dying outboards, then opens into the finale. |
| | Since one of the Marlin's is already in front, it the V net could be deployed from the leading Marlin after authorization is received | ✅ The lead Marlin is already ahead on the boat's line, so there is no pass. "C2 · STOP AUTHORIZED · PROFILE: V-NET" appears as the narrator says "until authorization arrives". Then the lead Marlin fires the V-net from its stern and peels off. |
| 06 Converge * Three Words (0:46 – 0:60) | Replace "DETECT. ISOLATE. SURVEIL" with "SPRINT. SHADOW. STOP" | ✅ "SPRINT." "SHADOW." "STOP." land on the three hits (0:48, 0:51, 0:53). The end-card tagline is "Sprint. Shadow. Stop." |
| | Replace scene footage to align SPRINT with 04 Close images, SHADOW with 05 Shadow images, and STOP with 06 stop images | ✅ SPRINT. plays over 04 Close shots (the run, head-on, top-down, the strut). SHADOW. plays over 05 Shadow shots (taking station, the thermal view, the live feed, the line of sight). STOP. plays over the 06 Stop hero shot (net away, then fouled). |

## Also carried over (not in the document)

- **Supers.** "01 SPRINT · 02 SHADOW · 03 STOP" follow the new triad; "03 STOP" is added on 06 Stop.
- **The partner.** It is no longer shown or captioned, since the line is now "until authorization arrives". The "FLEET RE-SPACES · COVERAGE HOLDS" caption stays dropped, as asked in the V7 review.
- **Text and sound.** On-screen text is about twice v4.0's size (v5.1 request). The audio never goes blank (v5.2 request): an F drone in the score's key and a heartbeat run under the quieter moments, and the end card rings out to the last frame.
- **Disclaimer.** It now names shadowing and the stop as design targets and calls the stop profile notional.

## Checks

- **Loudness:** -13.9 LUFS integrated, true peak -1.6 dBFS. The short-term level never drops below -17 LUFS, and after "Marlin." it holds at about -22 to -25 LUFS until the final fade.
- **Voice-artifact classifier:** the final film is clean, worst reading 0.01. On its own, the effects stem has one borderline reading (0.16 "speech" at 0:57, the end-card bass ring). The listening model hears it as a deep horn-like tone and water, with no voice, and reads the full mix there as not empty.
- **Listening model, full film:**
  - It hears all 14 lines in order.
  - Nothing goes blank or switches off.
  - No human voice other than the narrator, and no glitches.
  - Ratings: tension 9, momentum 8, power 9, narrator depth 10, urgency 7.

## Rebuild

```bash
blender/render_v6.sh                                      # c1 (satcom panel), z1 (hero stop shot)
python3 scripts/generate_vo_v6.py 4                       # narration takes (Clyde)
/opt/venv-audio/bin/python scripts/pick_vo_v5.py --deep public/audio/v6/vo
/opt/venv-audio/bin/python scripts/build_audio_v6.py      # mix + master
npx remotion render src/index.ts Marlin review/marlin-animatic-v6.0.mp4 --crf=17
```
