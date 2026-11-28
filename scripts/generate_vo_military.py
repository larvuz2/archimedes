"""Military narrator options (client note on v6.0: "a more military voice! tough!"). Records the three lines of the sample
window in one take per option and splits them on the pauses; scripts/pick_vo_v5.py public/audio/v6/military/<option> keeps the
best take of each line.

The voices are MiniMax designed voices. In the audition (scripts/vo_audition_military.py, scripts/vo_ab_military.py) they were
the only candidates the listening model heard as tougher and more military than the v6.0 read (Clyde); the stock ElevenLabs
voices read as polished announcers. The voice ids are kept in public/audio/v6/military/voice_ids.json, so the same voices can
record the full script.

  python3 scripts/generate_vo_military.py 4 [OPTION ...]
"""
import json, os, pathlib, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_vo_v4 import split_on_pauses

ROOT = pathlib.Path(__file__).resolve().parent.parent
MIL = ROOT / 'public/audio/v6/military'
LINES = [('v06', 'The nearest Marlins vector in.'), ('v07', 'Fifty miles in thirty minutes.'), ('v08', 'They close on the contact.')]
OPTIONS = {  # option -> (designed voice, emotion, speed); speeds fit the three lines between the 01 SPRINT and 02 SHADOW slams
    'voice-1_drill-instructor': ('marine', 'angry', 1.1),
    'voice-2_operator': ('operator', 'neutral', 1.05),
    'voice-3_gunnery-sergeant': ('gunny', 'angry', 1.0),
}


def gen(job):
    opt, n = job
    design, emo, speed = OPTIONS[opt]
    vid = json.load(open(MIL / 'voice_ids.json'))[design]['voice_id']
    takes = MIL / opt / 'takes'
    takes.mkdir(parents=True, exist_ok=True)
    raw = takes / f'S_{n}.mp3'
    body = dict(text=' <#0.6#> '.join(w for _, w in LINES), output_format='url',
                voice_setting=dict(voice_id=vid, speed=speed, vol=1.0, pitch=0, emotion=emo))
    req = urllib.request.Request('https://fal.run/fal-ai/minimax/speech-02-hd', data=json.dumps(body).encode(),
                                 headers={'Authorization': f"Key {os.environ['FAL_KEY']}", 'Content-Type': 'application/json'})
    try:
        res = json.load(urllib.request.urlopen(req, timeout=300))
        raw.write_bytes(urllib.request.urlopen(res['audio']['url'], timeout=300).read())
        segs = split_on_pauses(raw, len(LINES))
    except Exception as e:
        return opt, n, f'ERROR {e}'
    for (lid, _), (a, b) in zip(LINES, segs):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-af',
                        'afade=t=in:d=0.012,areverse,afade=t=in:d=0.04,areverse,apad=pad_dur=0.06', '-ar', '48000', '-ac', '1',
                        str(takes / f'{lid}_{n}.wav')], check=True)
    return opt, n, 'ok'


if __name__ == '__main__':
    n = int(sys.argv[1])
    opts = sys.argv[2:] or list(OPTIONS)
    with ThreadPoolExecutor(6) as ex:
        for opt, i, st in ex.map(gen, [(o, i) for o in opts for i in range(1, n + 1)]):
            print(opt, i, st, flush=True)
