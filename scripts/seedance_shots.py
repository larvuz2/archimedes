"""Photoreal replacements for the Blender plates, shot by shot, with the process approved on shot 01 (scripts/seedance_v61.py,
round 2): Seedance 2.5 reference-to-video, the Blender plate as @Video1 (camera, composition, motion, timing), a design
reference as @Image1, a prompt that names every previz element and its live-action counterpart, the locked look block from
docs/look-bible.md word for word, NO MUSIC, no text.

Seedance makes 4 to 30 s, in whole seconds. A plate shorter than that is slowed to the model's length (4.0 s, or the next whole
second; motion-interpolated), and the result is sped back to the plate's exact length and frame count (scripts/seedance_shots.py --conform), so the edit's
in-points, punch-ins and tracked overlays still line up.

  python3 scripts/seedance_shots.py gen shot06 shot06b shotc1        # 2 seeds each -> public/seedance/<shot>_s<n>.mp4/.json
  python3 scripts/seedance_shots.py gen --seeds 3,4 shotf1 shot07 shotk1   # a second round, kept beside the first
  python3 scripts/seedance_shots.py gen --seeds 5,6 --soft shot07 shotk1   # round 3: softened references
  python3 scripts/seedance_shots.py gen --seeds 7 --edit shot07           # round 4: the editing task
  python3 scripts/seedance_shots.py gen --seeds 11,12 --clay shot07 shot09 shotr2 shott1   # v6.4: clay render + approved frames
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
          "{secs}-second shot with no cuts. Everything you see must become real, filmed footage; nothing may keep a CG, previz, "
          "plastic or toy look.")
MARLIN_TXT = ("The vessel is Marlin, the uncrewed surface vessel in @Image1. @Image1 is a product reference sheet: match its design, "
              "proportions and parts exactly (the long, low, rounded hull; the large ring-shaped duct at the stern with a "
              "three-bladed propeller inside; the short mast with a crossbar and a thin antenna on top of the duct; the swept tail "
              "fin), and do not show the sheet itself, its labels or its grey background. Make it a real, full-size vessel: a matte "
              "dark-grey composite hull with a wet sheen, fine panel lines and salt spray marks, a satin-grey duct and propeller, "
              "no markings and no lights. There is no one on board.")
AUDIO = ("AUDIO: NO MUSIC. Only real, diegetic sound: water lapping against the hull, the slow slosh of the swell, light wind over "
         "the open sea. NO MUSIC, no score, no voices, no dialogue, no narration.")
AUDIO_RUN = ("AUDIO: NO MUSIC. Only real, diegetic sound: the rising whine of Marlin's electric ducted fan, rushing water, spray "
             "hissing off the hull and the foil, wind. NO MUSIC, no score, no voices, no dialogue, no narration.")
# Round 2 for shots dominated by previz spray (03 Task): a photoreal Marlin frame as @Image2, so the model has a real-world
# target (as the go-fast photo was for shot 01) instead of only the CG reference sheet.
PHOTO_REF = {'shotf1': ROOT / 'public/frames/v2/a07.jpg', 'shot07': ROOT / 'public/frames/v2/a07.jpg', 'shotk1': ROOT / 'public/frames/v2/a09.jpg'}
PHOTO_TXT = ("@Image2 is a photograph of the real Marlin at sea at night. Match its photographic realism: real wet surfaces, real "
             "heavy water, real white water and spray. The finished shot must look like @Image2, not like @Video1. The white "
             "streaks and specks in @Video1 are placeholder particles: replace them with real water, thick sheets of white water, "
             "foam, mist and droplets, backlit by the moon.")
# Round 3 for plates whose previz spray the model keeps copying (shot07, shotk1): the reference is softened (Gaussian blur),
# so it can carry only camera, composition and motion, and every detail has to come from the photographs.
SOFT = {'shot07': 5, 'shotk1': 4}
SOFT_TXT = ("@Video1 is deliberately soft and blurred: take ONLY the camera, composition, timing and motion from it, and create every "
            "detail (the vessel, the water, the white water and spray) sharp and photographic, from @Image1 and @Image2.")
# Round 5 / v6.4 on (the client's method, 30 Nov): @Video1 is the shot's untextured grey CLAY render (blender/render_clay.sh:
# geometry, camera and motion only; no materials, sky, water effects or spray), and @Image1 is the client's approved frame (frame 0
# of the fal go-fast output, shot 01) for lighting, colour, atmosphere and sea. Nothing in the references can be copied but the shot
# itself and the look.
LOOK_DIR = ROOT / 'public/seedance/look'
CLAY_LOOK = {  # shot -> approved frames. The client's pick (30 Nov): frame 0 of the fal go-fast output (shot 01), for every shot.
    shot: ['approved_shot01_f0'] for shot in ('shot07', 'shot09', 'shotr2', 'shott1')
}
# Top-down: with the go-fast frame alone the model turned Marlin into the go-fast (crew, cargo). A photoreal Marlin frame from
# above (shotc1, v6.2) is added as @Image2, for the vessel's design only; the lighting still comes from @Image1.
CLAY_LOOK['shott1'] = ['approved_shot01_f0', 'shotc1_f30']
CLAY_ID = ("@Image2 shows the real Marlin from above: use it only for the vessel's design and materials; the lighting and the look "
           "come from @Image1. There is no boat, no crew and no cargo in this shot: the only vessel is Marlin, the white shape in "
           "@Video1.")
CLAY_COMMON = ("Live-action shot. @Video1 is an untextured grey clay render of this shot: no materials, no lighting, no water effects. "
               "Copy EXACTLY its camera movement (position, lens, height, path, speed and timing), its framing and composition, and "
               "the position, motion and attitude of the vessel, frame for frame, as one continuous {secs}-second shot with no cuts. "
               "Take nothing else from it: nothing grey, clay-like or flat.")
CLAY_REF = ("@Image1 is a frame from an approved shot of this film. Apply its lighting, colour, atmosphere, sky and sea exactly: the "
            "same moonlit night, the same cool silver moonlight and glittering moon path, the same dark, heavy sea and the same "
            "wet, silver highlights. Take only the look from @Image1: the boat in it does not appear in this shot. The vessel here is "
            "Marlin, with the shape and motion of the vessel in @Video1: an uncrewed surface vessel with a long, low, rounded hull; "
            "a large ring-shaped duct at the stern with a three-bladed propeller; a short mast with a crossbar and an antenna on the "
            "duct; a swept tail fin; and under the hull a single thin, swept hydrofoil strut. Make it real: a matte dark-grey "
            "composite hull with a wet sheen and fine panel lines, a satin-grey duct and propeller, no markings, no lights and no "
            "one on board.")
CLAY_SHOTS = {
    'shot07': "Marlin starts at rest on the dark sea, then accelerates hard: white water and spray burst from the stern and along "
              "the hull, the hull rises clear of the water onto its hydrofoil, and it runs fast out of frame to the right, leaving a "
              "long white wake across the moon path. Real, heavy white water, foam and mist, backlit by the moon.",
    'shot09': "A low tracking shot alongside Marlin flying on its hydrofoil at high speed: the hull is lifted clear of the water and "
              "only the strut cuts the surface, throwing a fan of real white spray and mist and leaving a white wake; the moon path "
              "glitters on the sea beyond.",
    'shotr2': "Head-on: Marlin races straight towards the camera on its hydrofoil, the hull clear of the water and the strut throwing "
              "real spray, the moon high in the sky behind it and its path glittering on the water.",
    'shott1': "Top-down, from high above: Marlin flies on its hydrofoil across the dark sea, the strut and stern leaving a long, "
              "bright white wake of real foam behind it, the sea surface textured and catching the moonlight.",
}
FOIL = ("Under the hull, Marlin has a single thin, swept hydrofoil strut (as in @Image1); when it is up to speed the hull lifts "
        "clear of the water and only the strut cuts the surface.")
SHOTS = {  # shot -> (name, shot description[, audio])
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
    # 03 Task (0:14-0:21)
    'shotf1': ('The fan comes alive', "Close shot on Marlin's stern for the whole shot (the camera stays close and never pulls back): the ring-shaped duct and its three-bladed propeller fill the "
               "frame as in @Video1. The propeller starts from rest and spins up fast until the blades blur, and a burst of white "
               "spray and mist is thrown off the stern into the moonlight as the vessel starts to move. The camera moves exactly as "
               "in @Video1.", AUDIO_RUN),
    'shot07': ('Lift onto the foil', "Marlin starts at rest on the dark sea, then accelerates hard: white water and spray burst from "
               "the stern, the hull rises clear of the water onto its hydrofoil, and it runs fast out of frame to the right, leaving a "
               "long white wake across the moon path, all exactly as in @Video1. The camera moves exactly as in @Video1. " + FOIL,
               AUDIO_RUN),
    'shotk1': ('The strut slicing the surface', "Very low tracking shot just above the water, beside Marlin as it flies at high "
               "speed: the hull is lifted clear of the water above the camera and only the thin, swept hydrofoil strut slices "
               "through the surface, throwing a fan of white spray, exactly as in @Video1. The duct shows above the hull, and the "
               "moon path glitters on the water behind. " + FOIL, AUDIO_RUN),
}


def prompt_clay(shot):
    _, n = plate_info(shot)
    ident = [CLAY_ID] if len(CLAY_LOOK[shot]) > 1 else []
    return '\n\n'.join([CLAY_COMMON.format(secs=target(n) // 24), CLAY_REF] + ident + [CLAY_SHOTS[shot], LOOK, AUDIO_RUN, CLEAN])


def prompt(shot, soft=False):
    _, n = plate_info(shot)
    audio = SHOTS[shot][2] if len(SHOTS[shot]) > 2 else AUDIO
    parts = ([COMMON.format(secs=target(n) // 24)] + ([SOFT_TXT] if soft and shot in SOFT else []) + [MARLIN_TXT]
             + ([PHOTO_TXT] if shot in PHOTO_REF else []) + [SHOTS[shot][1], LOOK, audio, CLEAN])
    return '\n\n'.join(parts)


def target(n):
    """Frames the model makes for a plate of n frames: at least 4 s, in whole seconds."""
    return max(96, 24 * -(-n // 24))


def plate_info(shot, clay=False):
    p = ROOT / (f'public/blender/clay/{shot}.mp4' if clay else f'public/blender/{shot}.mp4')
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', str(p)],
                           capture_output=True, text=True, check=True).stdout.strip())
    return p, n


def reference(shot, soft=False, clay=False):
    """The plate at the model's length (target frames at 24 fps): slowed with motion interpolation when it is shorter."""
    p, n = plate_info(shot, clay)
    T = target(n)
    out = OUT / 'refs' / f'{shot}_{T // 24}s{"_soft" if soft else ""}{"_clay" if clay else ""}.mp4'
    out.parent.mkdir(parents=True, exist_ok=True)
    f = (T - 1) / (n - 1)  # first and last plate frames land on output frames 0 and T-1
    vf = (f'setpts={f:.6f}*PTS,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1,tpad=stop_mode=clone:stop=8,trim=end_frame={T},setpts=N/24/TB'
          if n < T else f'trim=end_frame={T},setpts=N/24/TB')
    if soft:
        vf += f',gblur=sigma={SOFT[shot]}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(p), '-vf', vf, '-frames:v', str(T), '-fps_mode', 'passthrough', '-an', '-c:v', 'libx264', '-crf', '14',
                    '-pix_fmt', 'yuv420p', str(out)], check=True)
    return out


def run(job):
    shot, s, refs, soft = job
    images = [refs['marlin']] + ([refs[f'photo_{shot}']] if f'photo_{shot}' in refs else [])
    task = (dict(task='editing') if soft == 'edit' else
            dict(task='reference', duration=str(target(plate_info(shot)[1]) // 24), aspect_ratio='16:9'))
    if soft == 'clay':
        images = [refs[f"look_{shot}_{i}"] for i in range(len(CLAY_LOOK[shot]))]
    body = dict(prompt=prompt_clay(shot) if soft == 'clay' else prompt(shot, soft is True), video_urls=[refs[shot]], image_urls=images,
                resolution='1080p', generate_audio=True, bitrate_mode='high', **task)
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
    T = target(n)
    k = (n - 1) / (T - 1)  # the inverse of reference(): output frame T-1 -> plate frame n-1
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-an', '-vf',
                    f'trim=end_frame={T},setpts={k:.6f}*PTS,fps=24:round=near,tpad=stop_mode=clone:stop=8,trim=end_frame={n},setpts=N/24/TB',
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
    seeds = range(1, SEEDS + 1)
    if args and args[0] == '--seeds':  # e.g. --seeds 3,4 for a second round without overwriting the first
        seeds, args = [int(x) for x in args[1].split(',')], args[2:]
    soft = bool(args) and args[0] == '--soft'  # round 3: softened references for the plates listed in SOFT
    args = args[1:] if soft else args
    edit = bool(args) and args[0] == '--edit'  # round 4: the 'editing' task restyles the plate itself (length follows the plate)
    args = args[1:] if edit else args
    clay = bool(args) and args[0] == '--clay'  # v6.4 on: clay render + approved frames (CLAY_LOOK)
    args = args[1:] if clay else args
    refs = {'marlin': upload(MARLIN, 'image/jpeg')}
    for shot in args:
        refs[shot] = upload(reference(shot, soft and shot in SOFT, clay), 'video/mp4')
        if clay:
            for i, name in enumerate(CLAY_LOOK[shot]):
                refs[f'look_{shot}_{i}'] = upload(LOOK_DIR / f'{name}.jpg', 'image/jpeg')
        elif shot in PHOTO_REF:
            refs[f'photo_{shot}'] = upload(PHOTO_REF[shot], 'image/jpeg')
    print('uploaded references', flush=True)
    with ThreadPoolExecutor(6) as ex:
        for shot, s, st in ex.map(run, [(shot, s, refs, 'clay' if clay else 'edit' if edit else soft) for shot in args for s in seeds]):
            print(shot, s, st, flush=True)
