"""Client note on v6.0: "a more military voice! tough!". Auditions the 0:21-0:31 lines (the sample window) across ElevenLabs v3
voices under three military directions, plus two MiniMax designed voices. Then scripts/vo_ab_military.py compares each
candidate with the v6.0 read (Clyde).

  python3 scripts/vo_audition_military.py OUTDIR
  python3 scripts/vo_audition_military.py OUTDIR --designs captain gunny     # designed voices only
"""
import json, os, pathlib, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

TEXT = 'The nearest Marlins vector in. ... Fifty miles in thirty minutes. ... They close on the contact.'
DIRS = {
    'cmd': '[military commander, deep gruff voice, tough, clipped and authoritative]',
    'sgt': '[tough drill sergeant, hard and barking, aggressive, no-nonsense]',
    'ops': '[special forces operator, low gravelly voice, cold and controlled, clipped military cadence]',
}
NAMES = {'2EiwWnXFnvU5JabPnv8n': 'Clyde', 'ODq5zmih8GrVes37Dizd': 'Patrick', 'VR6AewLTigWG4xSOukaG': 'Arnold',
         'pNInz6obpgDQGcFmaJgB': 'Adam', 'yoZ06aMxZJJ28mfd3POQ': 'Sam', 'SOYHLrjzK2X1ezoPC6cr': 'Harry',
         'TxGEqnHWrfWFTfGW9XjX': 'Josh', '29vD33N1CtxCmqQRPOHJ': 'Drew', 'Bill': 'Bill', 'Brian': 'Brian', 'Callum': 'Callum'}
EL = [(v, d) for v in NAMES for d in DIRS]
DESIGNS = {
    'marine': 'A battle-hardened US Marine drill instructor in his fifties. Deep, gravelly, rough voice; hard, barked, clipped '
              'commands; tough, aggressive and completely in control. American accent.',
    'operator': 'A special forces team leader in his forties on a mission. Low, raspy, gritty voice; calm, cold and lethal; '
                'short clipped military radio cadence. American accent.',
    'captain': 'A grizzled US Navy commanding officer in his sixties. Very deep, rough, gravelly, weathered voice; slow and heavy '
               'with absolute authority; every word sounds like an order. American accent.',
    'gunny': 'A tough Marine gunnery sergeant in his forties. Hard, gritty, punchy voice with a low growl; fast, clipped delivery; '
             'intense and controlled, never shouting. American accent.',
}


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={'Authorization': f"Key {os.environ['FAL_KEY']}", 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=600))


def el(job):
    voice, d = job
    res = post('https://fal.run/fal-ai/elevenlabs/tts/eleven-v3', dict(text=f'{DIRS[d]} {TEXT}', voice=voice, stability=0.0))
    return [(f'el_{NAMES[voice]}_{d}', res['audio']['url'])]


def mm(name):
    res = post('https://fal.run/fal-ai/minimax/voice-design', dict(prompt=DESIGNS[name], preview_text=TEXT.replace(' ...', '')))
    vid = res['custom_voice_id']
    out = [(f'mm_{name}_preview', res['audio']['url'])]
    for emo in ('angry', 'neutral'):
        r = post('https://fal.run/fal-ai/minimax/speech-02-hd', dict(text=TEXT.replace(' ...', ' <#0.5#>'), output_format='url',
                 voice_setting=dict(voice_id=vid, speed=0.95, vol=1.0, pitch=0, emotion=emo)))
        out.append((f'mm_{name}_{emo}', r['audio']['url']))
    return out, vid


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    ids = {}

    def run(fj):
        f, j = fj
        try:
            res = f(j)
            if f is mm:
                res, ids[j] = res
            for name, url in res:
                (out / f'{name}.mp3').write_bytes(urllib.request.urlopen(url, timeout=300).read())
            return str(j), 'ok'
        except urllib.error.HTTPError as e:
            return str(j), f'ERROR {e.code} {e.read().decode()[:160]}'
        except Exception as e:
            return str(j), f'ERROR {e}'
    only = sys.argv[3:] if len(sys.argv) > 2 and sys.argv[2] == '--designs' else None  # e.g. --designs captain gunny
    jobs = [(mm, d) for d in (only or DESIGNS)] + ([] if only else [(el, j) for j in EL])
    if only and (out / 'minimax_voice_ids.json').exists():
        ids.update(json.load(open(out / 'minimax_voice_ids.json')))
    with ThreadPoolExecutor(8) as ex:
        for name, st in ex.map(run, jobs):
            print(name, st, flush=True)
    json.dump(ids, open(out / 'minimax_voice_ids.json', 'w'), indent=1)
