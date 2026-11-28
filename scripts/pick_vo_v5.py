"""Pick the best take of every v5 narration line.

  1. words: Whisper must hear the line (numbers normalised);
  2. issues: the listening model checks each take for glitches, robotic artefacts, shouting or garbled words;
  3. intensity: among the takes left, keep the one with the most vocal energy for this voice (vocal effort, pitch lift and
     movement, loudness contrast), compared within the same line so the voice itself does not skew it.
Writes public/audio/v5/vo/<line>.wav and public/audio/v5/vo/picks.json.

  /opt/venv-audio/bin/python scripts/pick_vo_v5.py
  /opt/venv-audio/bin/python scripts/pick_vo_v5.py --deep public/audio/v5/vo_deep/Brian     # option B: deep register
With --deep, a raised, strained pitch counts against a take instead of for it: urgency has to come from vocal effort and
loudness contrast, and the voice has to stay low.
"""
import json, os, re, shutil, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_describe import describe
from vo_rate_v5 import acoustics, transcribe

ROOT = pathlib.Path(__file__).resolve().parent.parent
VO = ROOT / 'public/audio/v5/vo'
LINES = {'l1a': 'tasked', 'l1b': 'the nearest two close', 'l1ab': 'tasked the nearest two close', 'l1c': 'fifty miles in thirty minutes',
         'l2': 'put eyes on', 'l3': 'and stop it dead in the water', 'l4': 'until partners arrive', 'l5a': 'intercept', 'l5b': 'surveil',
         'l5c': 'stop', 'l6': 'marlin',
         # v6: the v4.0 script with the client's changes (23 Nov)
         'v01': 'a boat is running dark for the coast', 'v02': 'marlin is already out there', 'v03': 'waiting', 'v04': 'always ready',
         'v05': 'it receives the mission', 'v06': 'the nearest marlins vector in', 'v07': 'fifty miles in thirty minutes',
         'v08': 'they close on the contact', 'v09': 'and they stay on it', 'v10': 'until authorization arrives',
         'v11': 'sprint', 'v12': 'shadow', 'v13': 'stop', 'v14': 'marlin'}
FITS = {'l1ab': 3.35, 'l5a': 1.22, 'l5b': 1.22, 'l5c': 1.3,  # seconds available on the beat grid (one word every two beats)
        'v01': 4.1, 'v02': 2.75, 'v03': 1.7, 'v05': 4.0, 'v06': 2.65, 'v07': 2.9, 'v08': 2.2, 'v09': 2.7, 'v10': 2.7,
        'v11': 2.0, 'v12': 2.0, 'v13': 2.0}  # v6 (v4.0 timeline)
NUM = {'50': 'fifty', '30': 'thirty', '2': 'two', 'too': 'two', 'to': 'two'}
ISSUES = ("This is one line of a voice-over for a product film. Listen for problems only. Answer on separate lines: WORDS: exactly what is said / "
          "GLITCH: yes/no (clicks, warble, robotic or synthetic artefacts, cut-off syllables) / SHOUTING: yes/no (yelling or screaming, not just "
          "intense) / CLEAR: 1-10 (how clearly every word is articulated)")


def norm(s):
    w = re.sub(r"[^a-z0-9 ]", ' ', s.lower().replace("'", '')).split()  # Marlin's = Marlins
    return ' '.join(NUM.get(x, x) for x in w)


def check(p):
    try:
        txt = describe(str(p), ISSUES)
    except Exception as e:
        txt = f'ERROR {e}'
    g = re.search(r'GLITCH\W+(yes|no)', txt, re.I)
    sh = re.search(r'SHOUTING\W+(yes|no)', txt, re.I)
    c = re.search(r'CLEAR\W+(\d+)', txt)
    return dict(glitch=(g.group(1).lower() == 'yes') if g else None, shouting=(sh.group(1).lower() == 'yes') if sh else None,
                clear=int(c.group(1)) if c else None)


if __name__ == '__main__':
    DEEP = '--deep' in sys.argv
    args = [a for a in sys.argv[1:] if a != '--deep']
    if args:
        VO = pathlib.Path(args[0]).resolve()
    takes = sorted(p for p in (VO / 'takes').glob('*_*.wav') if p.stem.rsplit('_', 1)[0] in LINES)
    words = transcribe([str(p) for p in takes])
    with ThreadPoolExecutor(6) as ex:
        issues = dict(zip(takes, ex.map(check, takes)))
    rows = []
    for p in takes:
        line = p.stem.rsplit('_', 1)[0]
        heard = norm(words[str(p)])
        ok_words = heard.replace('two', '').split() == norm(LINES[line]).replace('two', '').split() or heard == norm(LINES[line])
        rows.append(dict(take=p.name, line=line, heard=words[str(p)], ok_words=ok_words, **issues[p], **acoustics(str(p))))
    picks = {}
    for line in sorted({r['line'] for r in rows}):
        rs = [r for r in rows if r['line'] == line]
        z = lambda k: (np.array([r[k] for r in rs]) - np.mean([r[k] for r in rs])) / (np.std([r[k] for r in rs]) + 1e-9)
        energy = (z('effort_hz') + 0.6 * z('pitch_spread_st') + 0.8 * z('loud_dyn_db') - 1.2 * z('f0_med')) if DEEP else \
            (z('effort_hz') + 0.6 * z('pitch_spread_st') + 0.6 * z('loud_dyn_db') + 0.8 * z('f0_med'))
        for r, e in zip(rs, energy):
            r['energy'] = round(float(e), 2)
            r['eligible'] = (r['ok_words'] and r['glitch'] is not True and r['shouting'] is not True and (r['clear'] or 10) >= 7
                             and r['dur'] <= FITS.get(line, 99.0))
        good = [r for r in rs if r['eligible']] or [r for r in rs if r['ok_words']] or rs
        best = max(good, key=lambda r: r['energy'])
        picks[line] = best['take']
        for r in sorted(rs, key=lambda r: -r['energy']):
            mark = '*' if r is best else ' '
            print(f"{mark} {r['take']:12s} energy {r['energy']:+5.2f} words {'ok ' if r['ok_words'] else 'BAD'} glitch {r['glitch']} shout {r['shouting']} "
                  f"clear {r['clear']} f0 {r['f0_med']} pitch {r['pitch_spread_st']} effort {r['effort_hz']} {r['dur']}s | {r['heard']}")
    for line, take in picks.items():
        shutil.copy(VO / 'takes' / take, VO / f'{line}.wav')
    json.dump(dict(picks=picks, rows=rows), open(VO / 'picks.json', 'w'), indent=1)
    print(picks)
