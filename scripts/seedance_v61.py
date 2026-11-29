"""v6.1 photoreal test (client, 29 Nov): replace the Blender previz of shot 01 (the go-fast) with photoreal footage from
Seedance 2.5 (fal: bytedance/seedance-2.5/us/reference-to-video). The Blender plate goes in as @Video1 (camera, motion,
timing), the go-fast image as @Image1 (the boat's look), and the locked look block from docs/look-bible.md keeps the light,
atmosphere and colour the same across future shots. NO MUSIC: the effects the model generates may be used in the mix.

Round 1, two variants of the same prompt:
  edit  task "editing": restyles @Video1 itself (it came back 3.7 s, not the plate's 4.0 s)
  ref   task "reference" with duration 4: a new clip that follows @Video1's camera
Round 2 (ref2a, ref2b): reference mode, a prompt that turns each previz element into its live-action counterpart.

  python3 scripts/seedance_v61.py ref2a ref2b       # round 2 (round 1: edit ref)
Writes public/seedance/shot01_<variant>.mp4 and public/seedance/shot01_<variant>.json (request, prompt, seed).
The model returns H.265 with its own audio; the edit uses an H.264 copy and keeps the audio aside:
  ffmpeg -i public/seedance/shot01_ref2b.mp4 -an -c:v libx264 -crf 14 -pix_fmt yuv420p -r 24 public/seedance/shot01_photoreal.mp4
  ffmpeg -i public/seedance/shot01_ref2b.mp4 -vn -ac 2 -ar 48000 public/seedance/shot01_photoreal.wav
"""
import json, os, pathlib, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'public/seedance'
ENDPOINT = 'bytedance/seedance-2.5/us/reference-to-video'
PLATE = ROOT / 'public/blender/shot01.mp4'      # 1280x720, 24 fps, 96 frames = 4.0 s
BOAT = ROOT / 'public/frames/v2/a01.jpg'
LOOK = re.search(r'<!-- LOOK -->\s*(.+?)\s*<!-- /LOOK -->', (ROOT / 'docs/look-bible.md').read_text(), re.S).group(1)

# Round 1 (variants edit, ref) kept the previz too literally: mannequin crew, streak spray, flat CG hull. Round 2 (ref2*) asks
# for the camera, composition and timing only, and names every previz element and what it becomes in live action.
SHOT_R1 = ("@Video1 is a grey, untextured 3D previz of the opening shot. Turn it into photorealistic live-action footage. Keep everything "
           "else exactly the same, frame for frame: the same camera position, lens, framing, camera movement and timing; the same "
           "duration; the same boat position, scale, heading and speed; the same waves, bow wave, spray and moon reflection. It is one "
           "continuous shot: no cuts, no new camera angles, nothing added or removed. The camera skims just above the water along the "
           "boat's side at its speed, drifting from the bow wave back to the crew.")
BOAT_R1 = ("@Image1 is the boat. Give the boat its real-world look: a matte dark-gunmetal hull with a wet sheen, black tarp-wrapped "
           "cargo bales strapped down in a row along the deck, outboard engines at the stern, and three crew in dark clothing and "
           "beanies crouched low near the stern. Keep the boat's silhouette and proportions from @Video1. It is a smuggling go-fast "
           "running at full speed at night with no lights.")
SHOT = ("Live-action remake of @Video1. @Video1 is a rough grey 3D previz: copy ONLY its camera (position, lens, height just above the "
        "water, path, speed and timing), its composition and the motion of the boat and the sea, frame for frame, as one continuous "
        "4-second shot with no cuts. Everything you see must become real, filmed footage; nothing may keep a CG, previz, plastic or "
        "mannequin look. The camera skims just above the water along the boat's side at its speed, drifting from the bow wave back to "
        "the crew. The moon itself stays out of frame, as in @Video1; only its glittering path on the water is seen.")
BOAT_TXT = ("The boat is the go-fast in @Image1, real and full scale. The flat grey hull becomes a real fiberglass go-fast hull: dark "
            "gunmetal gelcoat, scuffed and wet, glistening in the moonlight, with the bow slamming through the chop. The white boxes "
            "become real cargo: black and dark-olive tarp-wrapped bales lashed down with ropes and cargo straps, soaked and shining. The "
            "grey figures become three real men: weathered smugglers in dark waterproof jackets, hoods and beanies, faces in shadow, "
            "hunched low and bracing against the spray as the boat pounds the waves. The white streaks become real spray: sheets of "
            "white water, foam, mist and droplets thrown off the hull, backlit by the moon. The sea is real, heavy ocean water. The boat "
            "runs at full speed at night with no lights.")
AUDIO = ("AUDIO: NO MUSIC. Only real, diegetic sound effects: the roar of high-revving outboard engines, the hull slamming through "
         "the chop, rushing water, spray and wind. NO MUSIC, no score, no voices, no dialogue, no narration.")
CLEAN = 'No text, no captions, no logos, no watermarks.'
PROMPT = '\n\n'.join([SHOT, BOAT_TXT, LOOK, AUDIO, CLEAN])
PROMPT_R1 = '\n\n'.join([SHOT_R1, BOAT_R1, LOOK, AUDIO, CLEAN])
VARIANTS = {  # variant -> (prompt, task settings)
    'edit': (PROMPT_R1, dict(task='editing')),
    'ref': (PROMPT_R1, dict(task='reference', duration='4', aspect_ratio='16:9')),
    'ref2a': (PROMPT, dict(task='reference', duration='4', aspect_ratio='16:9')),
    'ref2b': (PROMPT, dict(task='reference', duration='4', aspect_ratio='16:9')),
}


def key():
    return {'Authorization': f"Key {os.environ['FAL_KEY']}"}


def upload(path, ctype):
    """fal storage: initiate an upload, PUT the bytes, return the public file URL."""
    req = urllib.request.Request('https://rest.alpha.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3',
                                 data=json.dumps(dict(content_type=ctype, file_name=path.name)).encode(),
                                 headers={**key(), 'Content-Type': 'application/json'})
    init = json.load(urllib.request.urlopen(req, timeout=120))
    put = urllib.request.Request(init['upload_url'], data=path.read_bytes(), method='PUT', headers={'Content-Type': ctype})
    urllib.request.urlopen(put, timeout=300).read()
    return init['file_url']


def run(variant, refs):
    prompt, task = VARIANTS[variant]
    body = dict(prompt=prompt, video_urls=[refs['video']], image_urls=[refs['image']], resolution='1080p', generate_audio=True,
                bitrate_mode='high', **task)
    req = urllib.request.Request(f'https://queue.fal.run/{ENDPOINT}', data=json.dumps(body).encode(), headers={**key(), 'Content-Type': 'application/json'})
    sub = json.load(urllib.request.urlopen(req, timeout=120))
    t0 = time.time()
    while True:
        st = json.load(urllib.request.urlopen(urllib.request.Request(sub['status_url'], headers=key()), timeout=60))
        if st.get('status') == 'COMPLETED':
            break
        if time.time() - t0 > 3600:
            return variant, 'ERROR timed out'
        time.sleep(15)
    try:
        res = json.load(urllib.request.urlopen(urllib.request.Request(sub['response_url'], headers=key()), timeout=120))
    except urllib.error.HTTPError as e:
        return variant, f'ERROR {e.code} {e.read().decode()[:300]}'
    (OUT / f'shot01_{variant}.mp4').write_bytes(urllib.request.urlopen(res['video']['url'], timeout=600).read())
    json.dump(dict(endpoint=ENDPOINT, request={k: v for k, v in body.items()}, seed=res.get('seed'), seconds=round(time.time() - t0)),
              open(OUT / f'shot01_{variant}.json', 'w'), indent=1)
    return variant, f"ok seed {res.get('seed')} in {time.time() - t0:.0f} s"


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    refs = dict(video=upload(PLATE, 'video/mp4'), image=upload(BOAT, 'image/jpeg'))
    print('uploaded references', flush=True)
    with ThreadPoolExecutor(2) as ex:
        for v, st in ex.map(lambda v: run(v, refs), sys.argv[1:] or list(VARIANTS)):
            print(v, st, flush=True)
