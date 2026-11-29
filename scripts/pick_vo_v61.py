"""v6.1 narration, round 2: keep, for every line, the take that sounds most like the approved Drill Instructor sample
(public/audio/v6/military/voice-1_drill-instructor, the three lines the client chose the voice from).

The designed voices come out similar in timbre, and what told them apart in the samples was the delivery: Voice 1 is low,
deliberate and menacing, Voice 3 (Gunnery Sergeant) higher, faster and more urgent. Round 1 was picked for energy and drifted
toward the higher, pushier read. Here a take must:
  1. have the right words (Whisper) and no glitches or shouting (listening model);
  2. sound like the sample: speaker similarity (WavLM x-vectors) to the sample, counted against similarity to the Voice 3
     sample, and a median pitch near the sample's (about 120 Hz);
  3. fit the line's slot on the v6.0 timeline.
Lines 6-8 are the sample's own takes and are not re-picked.

  /opt/venv-audio/bin/python scripts/pick_vo_v61.py
Writes public/audio/v61/vo/<line>.wav and picks.json (with every candidate's scores).
"""
import json, os, pathlib, shutil, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, librosa, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pick_vo_v5 import LINES, FITS, check, norm
from vo_rate_v5 import transcribe

ROOT = pathlib.Path(__file__).resolve().parent.parent
VO = ROOT / 'public/audio/v61/vo'
MIL = ROOT / 'public/audio/v6/military'
SAMPLE, GUNNY = MIL / 'voice-1_drill-instructor', MIL / 'voice-3_gunnery-sergeant'
PICK = ['v01', 'v02', 'v03', 'v04', 'v05', 'v09', 'v10', 'v11', 'v12', 'v13', 'v14']
FIT = {**FITS, 'v01': 4.0, 'v04': 2.5, 'v09': 2.4, 'v10': 2.3, 'v14': 2.0}  # v10 must clear the net launch, v09 run into v10


class Spk:
    def __init__(self):
        from transformers import AutoFeatureExtractor, WavLMForXVector
        torch.set_num_threads(4)
        self.fe = AutoFeatureExtractor.from_pretrained('microsoft/wavlm-base-plus-sv')
        self.m = WavLMForXVector.from_pretrained('microsoft/wavlm-base-plus-sv').eval()

    def __call__(self, paths):
        x = np.concatenate([np.concatenate([librosa.load(str(p), sr=16000, mono=True)[0], np.zeros(3200, np.float32)]) for p in paths])
        with torch.no_grad():
            e = self.m(**self.fe(x, sampling_rate=16000, return_tensors='pt')).embeddings[0]
        return torch.nn.functional.normalize(e, dim=-1).numpy()


def f0_median(p):
    y, sr = librosa.load(str(p), sr=22050, mono=True)
    f0, _, _ = librosa.pyin(y, fmin=55, fmax=400, sr=sr, frame_length=1024)
    f0 = f0[~np.isnan(f0)]
    return float(np.median(f0)) if len(f0) else 0.0


def main():
    spk = Spk()
    ref, gunny = (spk([d / f'v0{i}.wav' for i in (6, 7, 8)]) for d in (SAMPLE, GUNNY))
    ref_f0 = float(np.median([f0_median(SAMPLE / f'v0{i}.wav') for i in (6, 7, 8)]))
    takes = sorted(p for p in (VO / 'takes').glob('*_*.wav') if p.stem.rsplit('_', 1)[0] in PICK)
    words = transcribe([str(p) for p in takes])
    rows = []
    for p in takes:
        line = p.stem.rsplit('_', 1)[0]
        e = spk([p])
        f0 = f0_median(p)
        dur = librosa.get_duration(path=str(p))
        st = abs(12 * np.log2(f0 / ref_f0)) if f0 else 0.0  # unvoiced one-word takes ("Sprint", "Stop") carry no pitch
        rows.append(dict(take=p.name, line=line, heard=words[str(p)], words_ok=norm(words[str(p)]) == norm(LINES[line]),
                         sim=round(float(ref @ e), 3), sim_gunny=round(float(gunny @ e), 3), f0=round(f0, 1), dur=round(dur, 2),
                         fits=dur <= FIT.get(line, 99.0),
                         score=round(float(ref @ e) + (float(ref @ e) - float(gunny @ e)) - 0.03 * st, 3)))
    # the listening check only on each line's best-scoring candidates
    short = []
    for line in PICK:
        rs = sorted([r for r in rows if r['line'] == line and r['words_ok'] and r['fits']], key=lambda r: -r['score'])
        short += rs[:4]
    with ThreadPoolExecutor(8) as ex:
        for r, iss in zip(short, ex.map(lambda r: check(VO / 'takes' / r['take']), short)):
            r.update(iss)
    picks = {}
    for line in PICK:
        ok = [r for r in short if r['line'] == line and r.get('glitch') is False and r.get('shouting') is False]
        if not ok:
            print(f'{line}: NO CLEAN CANDIDATE'); continue
        best = max(ok, key=lambda r: r['score'])
        picks[line] = best['take']
        shutil.copy(VO / 'takes' / best['take'], VO / f'{line}.wav')
        print(f"{line} {best['take']:10s} score {best['score']:.3f} sim {best['sim']:.3f} (gunny {best['sim_gunny']:.3f}) "
              f"f0 {best['f0']:5.1f} (sample {ref_f0:.0f}) {best['dur']:.2f}s | {best['heard']}")
    for k in ('v06', 'v07', 'v08'):
        shutil.copy(SAMPLE / f'{k}.wav', VO / f'{k}.wav')
        picks[k] = f'approved sample {k}'
    json.dump(dict(picks=picks, ref_f0=ref_f0, rows=rows, method=__doc__), open(VO / 'picks.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
