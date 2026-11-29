"""Animatic v6.1 soundtrack: v6.0's score, sound design and master with the narration re-recorded in Voice 1, the Drill
Instructor (client choice, 29 Nov). Lines keep v6.0's cue points; a line moves later only when the one before it now runs
longer, and the checks below flag any line that would run into a slam or the net launch.
"Nearest Marlins / Fifty miles / They close" are the exact takes from the approved voice sample.

  /opt/venv-audio/bin/python scripts/build_audio_v61.py
Writes public/audio/v61/{music,sfx,vo}.wav, mix.flac, timeline.json.
"""
import pathlib, shutil, sys
import soundfile as sf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_audio_v6 as B6

ROOT = B6.ROOT
V61 = ROOT / 'public/audio/v61'
SAMPLE = ROOT / 'public/audio/v6/military/voice-1_drill-instructor'
GAP = 0.2
LIMITS = {'v01': B6.VO['v02'], 'v04': B6.VO['v05'], 'v05': B6.t(36) - 0.1, 'v08': B6.t(50), 'v10': B6.FIRE - 0.05,
          'v13': B6.t(94), 'v14': 58.9}  # must end before: the next section, the 02 SHADOW slam, the net launch, the end


def place(lens):
    at, prev_end = {}, 0.0
    for k, t0 in B6.VO.items():
        at[k] = max(t0, prev_end + GAP) if k not in ('v11', 'v12', 'v13') else t0  # the three words stay on their hits
        prev_end = at[k] + lens[k]
    for k, lim in LIMITS.items():
        if at[k] + lens[k] > lim:
            print(f'WARNING {k} ends at {at[k] + lens[k]:.2f}, limit {lim:.2f}')
    return at


def main():
    for k in ('v06', 'v07', 'v08'):
        shutil.copy(SAMPLE / f'{k}.wav', V61 / 'vo' / f'{k}.wav')
    lens = {k: sf.info(str(V61 / 'vo' / f'{k}.wav')).duration for k in B6.VO}
    B6.VO = place(lens)
    B6.V6 = V61
    B6.main()


if __name__ == '__main__':
    main()
