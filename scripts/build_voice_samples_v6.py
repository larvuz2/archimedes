"""Narrator samples on the v6.0 film: the same 10-second window (0:20.6-0:30.6: the 01 SPRINT slam through the 02 SHADOW
slam) with only the voice changed. The music and effects are the v6.0 soundtrack, ducked for the new lines, and the
master uses v6.0's measured gain, so the clips differ from the film only in the narrator.

  /opt/venv-audio/bin/python scripts/build_voice_samples_v6.py OUT.mp4 VO_DIR "LABEL"     # VO_DIR holds v06/v07/v08.wav
"""
import pathlib, subprocess, sys
import numpy as np
import soundfile as sf
from pedalboard import Pedalboard, Compressor, Limiter, HighpassFilter, PeakFilter, HighShelfFilter, Reverb, Gain

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_audio_v6 as B6

ROOT = B6.ROOT
SR, n_ = B6.SR, B6.n_
START, LEN = 20.6, 10.0
MASTER_GAIN_DB = -2.8  # v6.0's master gain (build_audio_v6.py: "master gain -2.8 dB -> -13.8 LUFS")
CACHE = ROOT / 'public/audio/v6/samples'
FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'


def place(lens):
    """v6.0 cue points, nudged later only if a longer read would run into the next line; the last must clear the SHADOW slam."""
    at = dict(v06=21.75, v07=24.45, v08=27.0)
    at['v07'] = max(at['v07'], at['v06'] + lens['v06'] + 0.2)
    at['v08'] = max(at['v08'], at['v07'] + lens['v07'] + 0.2)
    end = at['v08'] + lens['v08']
    if end > B6.t(50):
        print(f'WARNING: "They close on the contact" ends at {end:.2f}, after the SHADOW slam at {B6.t(50):.2f}')
    return at


def build_vo(vo_dir):
    chain = Pedalboard([HighpassFilter(75), PeakFilter(180, gain_db=1.5, q=0.9), PeakFilter(3000, gain_db=3.0, q=0.8),
                        HighShelfFilter(8000, gain_db=2.0), Compressor(threshold_db=-22, ratio=4.0, attack_ms=3, release_ms=110), Gain(5.0)])
    verb = Pedalboard([Reverb(room_size=0.3, damping=0.55, wet_level=0.09, dry_level=1.0, width=0.9)])
    xs = {k: sf.read(pathlib.Path(vo_dir) / f'{k}.wav', dtype='float32')[0] for k in ('v06', 'v07', 'v08')}
    lens = {k: len(x) / SR for k, x in xs.items()}
    at = place(lens)
    out = np.zeros((n_(B6.DUR), 2))
    for k, x in xs.items():
        y = verb(np.repeat(chain(B6.norm(x, -20.0)[None, :], SR), 2, axis=0), SR).T
        out[n_(at[k]):n_(at[k]) + len(y)] += y
    return out, lens, at


def main():
    out_mp4, vo_dir, label = sys.argv[1], sys.argv[2], sys.argv[3]
    CACHE.mkdir(parents=True, exist_ok=True)
    sfx_raw = CACHE / 'sfx_unducked.npy'
    if not sfx_raw.exists():
        np.save(sfx_raw, B6.build_sfx())
    vo, lens, at = build_vo(vo_dir)
    B6.VO = at  # duck() follows the cue points
    tt = np.arange(n_(B6.DUR)) / SR
    music = B6.build_music(lens) * 10 ** (-2.0 / 20)
    sfx = np.load(sfx_raw) * B6.duck(lens, 5.0, tt)
    mix = ((music + sfx + vo) * 10 ** (-6.0 / 20)).astype(np.float32)
    pre = Pedalboard([HighpassFilter(28), Compressor(threshold_db=-16, ratio=1.6, attack_ms=30, release_ms=250)])(mix.T, SR)
    master = np.clip(Pedalboard([Limiter(threshold_db=-2.6, release_ms=90)])(pre * 10 ** (MASTER_GAIN_DB / 20), SR).T, -B6.CEILING, B6.CEILING)
    seg = master[n_(START):n_(START + LEN)].copy()
    seg[:n_(0.25)] *= np.linspace(0, 1, n_(0.25))[:, None]
    seg[-n_(0.7):] *= (np.linspace(1, 0, n_(0.7)) ** 1.5)[:, None]
    wav = CACHE / (pathlib.Path(out_mp4).stem + '.wav')
    sf.write(wav, seg, SR, subtype='PCM_24')
    text = label.replace(':', r'\:').replace("'", '')
    vf = (f"drawtext=fontfile={FONT}:text='{text}':x=(w-text_w)/2:y=72:fontsize=40:fontcolor=white:box=1:boxcolor=black@0.62:boxborderw=18,"
          f"fade=t=in:st=0:d=0.2,fade=t=out:st={LEN - 0.35}:d=0.35")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{START}', '-t', f'{LEN}', '-i', str(ROOT / 'review/marlin-animatic-v6.0.mp4'),
                    '-i', str(wav), '-map', '0:v', '-map', '1:a', '-vf', vf, '-c:v', 'libx264', '-crf', '17', '-preset', 'medium',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out_mp4], check=True)
    print(out_mp4, ' '.join(f'{k} {at[k]:.2f}-{at[k] + lens[k]:.2f}' for k in at))


if __name__ == '__main__':
    main()
