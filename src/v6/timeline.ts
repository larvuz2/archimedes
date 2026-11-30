// Animatic v6.0 — the v4.0 film with the client's updates of 23 Nov (docs/v6-client-updates.md), cut to the v4.0 score.
// Everything lands on beats of the music: t(k) = T0 + k * 60/BPM. scripts/build_audio_v6.py uses the same numbers.
export const VERSION = 'ANIMATIC v6.0';
export const V4 = {width: 1920, height: 1080, fps: 24};
export const BPM = 104;
export const BEAT = 60 / BPM;
export const T0 = 0.345; // first beat of the score
export const tk = (k: number) => T0 + k * BEAT; // beat -> seconds
export const fk = (k: number) => Math.round(tk(k) * V4.fps); // beat -> frame

// Section anchors (beats)
export const K = {hook: 0, waits: 8, hit2: 12, pre: 20, detect: 24, isolate: 36, breakdown: 56, surveil: 60, finale: 80, w1: 84, w2: 88, w3: 92, end: 96,
  task: 24, close: 36, shadow: 50, stop: 66, converge: 80};
// 06 Stop: the hero plate (z1) starts 2 frames in; its events in film seconds
export const HERO = {from: 2, fire: tk(66) + 2.3 - 2 / 24, foul: tk(66) + 4.671 - 2 / 24};

export type Section = {n: string; name: string; k0: number; k1: number};
export const SECTIONS: Section[] = [
  {n: '01', name: 'The boat', k0: -1, k1: K.waits},
  {n: '02-1', name: 'Marlin waits', k0: K.waits, k1: K.pre},
  {n: '02-2', name: 'Marlin waits · mission incoming', k0: K.pre, k1: K.task},
  {n: '03', name: 'Task', k0: K.task, k1: K.close},
  {n: '04', name: 'Close', k0: K.close, k1: K.shadow},
  {n: '05', name: 'Shadow', k0: K.shadow, k1: K.stop},
  {n: '06', name: 'Stop', k0: K.stop, k1: K.converge},
  {n: '06', name: 'Converge · three words', k0: K.converge, k1: K.end},
  {n: '07', name: 'End card', k0: K.end, k1: 200},
];

// Hits in the sound design that the picture answers with a flash and a shake: [beat, strength 0..1]
export const HITS: [number, number][] = [
  [K.hook, 0.5], [K.hit2, 0.35], [K.task, 0.7], [K.close, 1], [K.shadow, 1], [K.surveil, 0.6], [K.stop, 1], [70.4, 0.6], [74.4, 1], [K.converge, 0.7],
  [K.w1, 1], [K.w2, 1], [K.w3, 1], [K.end, 1],
];

// Narration (seconds), mirrors scripts/build_audio_v4.py
export const VO = {
  v01: 1.0, // A boat is running dark for the coast.
  v02: 5.25, // Marlin is already out there.
  v03: 8.1, // Waiting.
  v04: 9.9, // Always ready.
  v05: 14.75, // It receives the mission.  (was: It detects the contact.)
  v06: 21.75, // The nearest Marlins vector in.
  v07: 24.45, // Fifty miles in thirty minutes.
  v08: 27.0, // They close on the contact.  (was: They isolate the contact.)  moved into 04 Close
  v09: 35.7, // And they stay on it.
  v10: 38.3, // Until authorization arrives.  (was: Until partners arrive.)
  v14: tk(K.end) + 0.62, // Marlin.
};

export const DISCLAIMER_V4 =
  '[PERFORMANCE DISCLAIMER: Archimedes to supply] Concept visualization. 50 nm in 30 min, shadowing and the stop shown are design targets, not demonstrated performance. Stop profile is notional and operator-selected.';
export const CONTACT_V4 = '[DEMO REQUEST · CONTACT]';
// Final delivery (client, 30 Nov): no review markings, no internal placeholders on the end card
export const DISCLAIMER_FINAL =
  '50 nm in 30 min, shadowing and the stop shown are design targets, not demonstrated performance. Stop profile is notional and operator-selected.';
export const CONTACT_FINAL = 'DEMO REQUEST · CONTACT';
