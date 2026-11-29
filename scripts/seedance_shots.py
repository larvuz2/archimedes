"""Photoreal replacements for the Blender plates, shot by shot, with the process approved on shot 01 (scripts/seedance_v61.py,
round 2): Seedance 2.5 reference-to-video, the Blender plate as @Video1 (camera, composition, motion, timing), a design
reference as @Image1, a prompt that names every previz element and its live-action counterpart, the locked look block from
docs/look-bible.md word for word, NO MUSIC, no text.

Seedance makes 4 to 30 s. A plate shorter than 4 s is slowed to exactly 4.0 s for the model (motion-interpolated), and the
result is sped back to the plate's exact length and frame count (scripts/seedance_shots.py --conform), so the edit's
in-points, punch-ins and tracked overlays still line up.

  python3 scripts/seedance_shots.py gen shot06 shot06b shotc1        # 2 seeds each -> public/seedance/<shot>_s<n>.mp4/.json
  python3 scripts/seedance_shots.py conform shot06 s1                 # -> public/seedance/<shot>_photoreal.mp4 (+ .wav)
"""
import json, os, pathlib, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seedance_v61 import ENDPOINT, LOOK, CLEAN, upload, key

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'public/seedance'
MARLIN = ROOT / 'public/assets/models/marlin-reference-sheet-gray.jpg'
SEEDS = 2

COMMON = ("Live-action remake of @Video1. @Video1 is a rough grey 3D previz: copy ONLY its camera (position, lens, height, path, "
          "speed and timing), its composition and the motion of the vessel and the sea, frame for frame, as one continuous "
          "4-second shot with no cuts. Everything you see must become real, filmed footage; nothing may keep a CG, previz, plastic "
          "or toy look.")
MARLIN_TXT = ("The vessel is Marlin, the uncrewed surface vessel in @Image1. @Image1 is a product reference sheet: match its design, "
              "proportions and parts exactly (the long, low, rounded hull; the large ring-shaped duct at the stern with a "
              "three-bladed propeller inside; the short mast with a crossbar and a thin antenna on top of the duct; the swept tail "
              "fin), and do not show the sheet itself, its labels or its grey background. Make it a real, full-size vessel: a matte "
              "dark-grey composite hull with a wet sheen, fine panel lines and salt spray marks, a satin-grey duct and propeller, "
              "no markings and no lights. There is no one on board.")
AUDIO = ("AUDIO: NO MUSIC. Only real, diegetic sound: water lapping against the hull, the slow slosh of the swell, light wind over "
         "the open sea. NO MUSIC, no score, no voices, no dialogue, no narration.")
SHOTS = {  # shot -> (plate frames used by the edit, shot description)
    'shot06': ('Marlin on station, wide', "Wide shot. Marlin floats low and still on the open ocean at night, hull-borne, on "
               "station and waiting: no wake, the propeller idle. The camera slowly closes in exactly as in @Video1. The moon is in "
               "the sky as in @Video1, laying its glittering path across the water beside the vessel."),
    'shot06b': ('Marlin close-up, the predator', "Low close shot near the waterline. Marlin floats still, waiting, the propeller "
                "idle; the camera slowly arcs around it exactly as in @Video1, the duct, mast and tail fin dark against the night "
                "sky, the moon in the sky as in @Video1 and its reflection on the water."),
    'shotc1': ('C2 mission incoming: the satcom panel', "High three-quarter view looking down at Marlin's forward deck from off "
               "its bow, the camera drifting slowly exactly as in @Video1. On the forward deck, exactly where it is in @Video1, "
               "sits a flat, square, light-grey satellite communications panel (a Starlink-style flat antenna) mounted flush on "
               "the deck. The duct and propeller rise behind it. Marlin floats still, waiting."),
}


def prompt(shot):
    return '\n\n'.join([COMMON, MARLIN_TXT, SHOTS[shot][1], LOOK, AUDIO, CLEAN])


def plate_info(shot):
    p = ROOT / f'public/blender/{shot}.mp4'
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', str(p)],
                           capture_output=True, text=True, check=True).stdout.strip())
    return p, n


def reference(shot):
    """The plate at exactly 4.0 s (96 frames at 24 fps): slowed with motion interpolation when it is shorter."""
    p, n = plate_info(shot)
    out = OUT / 'refs' / f'{shot}_4s.mp4'
    out.parent.mkdir(parents=True, exist_ok=True)
    f = 95 / (n - 1)  # first and last plate frames land on output frames 0 and 95
    vf = (f'setpts={f:.6f}*PTS,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1,tpad=stop_mode=clone:stop=2,trim=end_frame=96,setpts=N/24/TB'
          if n < 96 else 'trim=end_frame=96,setpts=N/24/TB')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(p), '-vf', vf, '-frames:v', '96', '-fps_mode', 'passthrough', '-an', '-c:v', 'libx264', '-crf', '14',
                    '-pix_fmt', 'yuv420p', str(out)], check=True)
    return out


def run(job):
    shot, s, refs = job
    body = dict(prompt=prompt(shot), video_urls=[refs[shot]], image_urls=[refs['marlin']], resolution='1080p', generate_audio=True,
                bitrate_mode='high', task='reference', duration='4', aspect_ratio='16:9')
    req = urllib.request.Request(f'https://queue.fal.run/{ENDPOINT}', data=json.dumps(body).encode(), headers={**key(), 'Content-Type': 'application/json'})
    sub = json.load(urllib.request.urlopen(req, timeout=120))
    t0 = time.time()
    while json.load(urllib.request.urlopen(urllib.request.Request(sub['status_url'], headers=key()), timeout=60)).get('status') != 'COMPLETED':
        if time.time() - t0 > 3600:
            return shot, s, 'ERROR timed out'
        time.sleep(15)
    try:
        res = json.load(urllib.request.urlopen(urllib.request.Request(sub['response_url'], headers=key()), timeout=120))
    except urllib.error.HTTPError as e:
        return shot, s, f'ERROR {e.code} {e.read().decode()[:240]}'
    (OUT / f'{shot}_s{s}.mp4').write_bytes(urllib.request.urlopen(res['video']['url'], timeout=600).read())
    json.dump(dict(endpoint=ENDPOINT, request=body, seed=res.get('seed'), seconds=round(time.time() - t0)), open(OUT / f'{shot}_s{s}.json', 'w'), indent=1)
    return shot, s, f"ok seed {res.get('seed')} in {time.time() - t0:.0f} s"


def conform(shot, take):
    """Back to the plate's exact length and frame count; H.264 for the edit; the model's audio kept aside."""
    src = OUT / f'{shot}_{take}.mp4'
    _, n = plate_info(shot)
    k = (n - 1) / 95  # the inverse of reference(): output frame 95 -> plate frame n-1
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-an', '-vf',
                    f'trim=end_frame=96,setpts={k:.6f}*PTS,fps=24:round=near,tpad=stop_mode=clone:stop=2,trim=end_frame={n},setpts=N/24/TB',
                    '-frames:v', str(n), '-fps_mode', 'passthrough', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(OUT / f'{shot}_photoreal.mp4')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-vn', '-ac', '2', '-ar', '48000', str(OUT / f'{shot}_photoreal.wav')], check=True)
    m = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0',
                        str(OUT / f'{shot}_photoreal.mp4')], capture_output=True, text=True).stdout.strip()
    print(f'{shot}: {take} -> {shot}_photoreal.mp4, {m} frames (plate {n})')


if __name__ == '__main__':
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == 'conform':
        conform(args[0], args[1])
        sys.exit()
    refs = {'marlin': upload(MARLIN, 'image/jpeg')}
    for shot in args:
        refs[shot] = upload(reference(shot), 'video/mp4')
    print('uploaded references', flush=True)
    with ThreadPoolExecutor(6) as ex:
        for shot, s, st in ex.map(run, [(shot, s, refs) for shot in args for s in range(1, SEEDS + 1)]):
            print(shot, s, st, flush=True)
