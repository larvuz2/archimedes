"""v6.1 narrator: the client chose Voice 1, the Drill Instructor (MiniMax designed voice 'marine', emotion angry; see
docs/v6-voice-options.md). The 14 v6 lines, recorded in the same groups as v6 so each group reads as one breath, split on the
pauses; scripts/pick_vo_v5.py public/audio/v61/vo keeps the best take of each line.

  python3 scripts/generate_vo_v61.py 4 [GROUP ...]
  python3 scripts/generate_vo_v61.py 8 --from 5 A B C F G H     # more takes, at the approved sample's settings

Round 1 (takes 1-4) used speeds 1.0-1.1 and was picked for energy; several picks came out higher and pushier than the
approved sample (the client heard a different character). Takes 5-12 use the sample's exact settings (angry, speed 1.1)
for every group, and scripts/pick_vo_v61.py keeps the takes that sound most like the approved sample.
"""
import json, os, pathlib, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_vo_v4 import split_on_pauses

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'public/audio/v61/vo'
VOICE = json.load(open(ROOT / 'public/audio/v6/military/voice_ids.json'))['marine']['voice_id']
EMOTION, SPEED = 'angry', 1.1  # as in the approved sample
GROUPS = {  # group -> (speed, [(id, words), ...])
    'A': (SPEED, [('v01', 'A boat is running dark for the coast.')]),
    'B': (SPEED, [('v02', 'Marlin is already out there.'), ('v03', 'Waiting.'), ('v04', 'Always ready.')]),
    'C': (SPEED, [('v05', 'It receives the mission.')]),
    'D': (SPEED, [('v06', 'The nearest Marlins vector in.'), ('v07', 'Fifty miles in thirty minutes.'), ('v08', 'They close on the contact.')]),
    'F': (SPEED, [('v09', 'And they stay on it.'), ('v10', 'Until authorization arrives.')]),
    'G': (SPEED, [('v11', 'Sprint.'), ('v12', 'Shadow.'), ('v13', 'Stop.')]),
    'H': (SPEED, [('v14', 'Marlin.')]),
}


def gen(job):
    g, n = job
    speed, lines = GROUPS[g]
    takes = OUT / 'takes'
    takes.mkdir(parents=True, exist_ok=True)
    raw = takes / f'{g}_{n}.mp3'
    body = dict(text=' <#0.7#> '.join(w for _, w in lines), output_format='url',
                voice_setting=dict(voice_id=VOICE, speed=speed, vol=1.0, pitch=0, emotion=EMOTION))
    req = urllib.request.Request('https://fal.run/fal-ai/minimax/speech-02-hd', data=json.dumps(body).encode(),
                                 headers={'Authorization': f"Key {os.environ['FAL_KEY']}", 'Content-Type': 'application/json'})
    try:
        res = json.load(urllib.request.urlopen(req, timeout=300))
        raw.write_bytes(urllib.request.urlopen(res['audio']['url'], timeout=300).read())
        segs = split_on_pauses(raw, len(lines))
    except Exception as e:
        return g, n, f'ERROR {e}'
    for (lid, _), (a, b) in zip(lines, segs):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-af',
                        'afade=t=in:d=0.012,areverse,afade=t=in:d=0.04,areverse,apad=pad_dur=0.06', '-ar', '48000', '-ac', '1',
                        str(takes / f'{lid}_{n}.wav')], check=True)
    return g, n, 'ok'


if __name__ == '__main__':
    # python3 scripts/generate_vo_v61.py N [--from K] [GROUP ...]   (takes K .. K+N-1)
    args = sys.argv[1:]
    n = int(args.pop(0)) if args else 4
    k0 = int(args[args.index('--from') + 1]) if '--from' in args else 1
    groups = [a for i, a in enumerate(args) if a != '--from' and (i == 0 or args[i - 1] != '--from')] or list(GROUPS)
    with ThreadPoolExecutor(6) as ex:
        for g, i, st in ex.map(gen, [(g, i) for g in groups for i in range(k0, k0 + n)]):
            print(g, i, st, flush=True)
