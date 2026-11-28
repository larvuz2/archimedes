"""Military narrator audition: each candidate against the v6.0 read (Clyde) on the same lines, both orders (the listening model
favours the second clip), plus Whisper words, pitch and length.

  /opt/venv-audio/bin/python scripts/vo_ab_military.py OUT.json REFERENCE TAKE [TAKE ...]
"""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_describe import describe
from vo_ab_v5 import pair
from vo_rate_v5 import acoustics, transcribe

Q = ("Two voice-over takes of the same lines play one after the other, separated by a short beep. Judge only the voices. Answer exactly "
     "on separate lines: MORE_MILITARY_AND_TOUGH: first or second / MILITARY_MARGIN: 1-10 / SECOND: five words describing the second "
     "voice / SECOND_SOUNDS_LIKE: one of soldier, drill sergeant, commander, special forces operator, trailer narrator, announcer, "
     "other / SECOND_NATURAL: 1-10 / SECOND_ISSUES: none, or problems (glitches, robotic, mispronounced or missing words, distortion)")
WORDS = 'the nearest marlins vector in fifty miles in thirty minutes they close on the contact'.split()


def judge(ref, take):
    score, notes = 0.0, {}
    for order in ('take_second', 'take_first'):
        p = pair(ref, take) if order == 'take_second' else pair(take, ref)
        try:
            txt = describe(p, Q)
        except Exception as e:
            txt = f'ERROR {e}'
        os.remove(p)
        mine = 'second' if order == 'take_second' else 'first'
        w = re.search(r'MORE_MILITARY_AND_TOUGH\W+(first|second)', txt, re.I)
        m = re.search(r'MILITARY_MARGIN\W+(\d+)', txt)
        score += (int(m.group(1)) if m else 0) * (1 if w and w.group(1).lower() == mine else -1) / 2
        if order == 'take_second':
            for k in ('SECOND', 'SECOND_SOUNDS_LIKE', 'SECOND_NATURAL', 'SECOND_ISSUES'):
                g = re.search(k + r'\W+(.+)', txt)
                notes[k] = g.group(1).strip()[:70] if g else ''
    return take, score, notes


if __name__ == '__main__':
    out, ref, takes = sys.argv[1], sys.argv[2], sys.argv[3:]
    with ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(lambda t: judge(ref, t), takes))
    words = transcribe(takes)
    res = []
    for take, score, notes in rows:
        heard = re.sub(r'[^a-z ]', ' ', words[take].lower().replace('50', 'fifty').replace('30', 'thirty')).split()
        ok = heard == WORDS or heard == [w.replace('marlins', 'marlin') for w in WORDS]
        res.append(dict(take=os.path.basename(take), military=score, words_ok=ok, heard=words[take], **acoustics(take), **notes))
    res.sort(key=lambda r: -r['military'])
    json.dump(res, open(out, 'w'), indent=1)
    for r in res:
        print(f"{r['take']:24s} mil {r['military']:+5.1f} {'ok ' if r['words_ok'] else 'BAD'} {r['dur']:5.2f}s f0 {r['f0_med']:5.1f} "
              f"| {r['SECOND_SOUNDS_LIKE'][:22]:22s} nat {r['SECOND_NATURAL'][:3]:3s} | {r['SECOND'][:44]} | {r['SECOND_ISSUES'][:40]}")
