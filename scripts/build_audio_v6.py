"""Animatic v6.0 soundtrack (client updates of 23 Nov): the v4.0 score and beat grid, the option B narrator (Clyde) with the
client's new lines, the v4.0 sound design updated for the new scenes, and the v5.2 rule that the audio never goes blank.

  /opt/venv-audio/bin/python scripts/build_audio_v6.py
  /opt/venv-audio/bin/python scripts/build_audio_v6.py --master-only

Beat grid (the v4.0 score): t(k) = 0.345 + k * 60/104. src/v6/timeline.ts uses the same numbers.
Changes against v4.0's sound: 02-2 is a C2 tasking coming in over satcom (no sensor sweep); 03 Task has no "detect" ping;
hits on 01 SPRINT, 02 SHADOW, 03 STOP; 06 Stop is the hero shot (authorization tone, net launch, the swerve, the props
fouling, the outboards dying) with the score ducking under the stop instead of dropping out; a dark drone in the score's key
(F minor) and a heartbeat keep the tension wherever the score is low.
"""
import json, pathlib, subprocess, sys
import numpy as np
import soundfile as sf
from pedalboard import Pedalboard, Compressor, Limiter, HighpassFilter, PeakFilter, HighShelfFilter, Reverb, Gain

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_audio_v3 as A
import build_audio_v4 as B4
import build_audio_v5 as B5

ROOT = pathlib.Path(__file__).resolve().parent.parent
V6 = ROOT / 'public/audio/v6'
V4 = ROOT / 'public/audio/v4'
SR, DUR = A.SR, 60.0
BEAT, T0 = 60 / 104, 0.345
n_, smoothstep = A.n_, A.smoothstep
fade, loop, speed, norm, st, lp, panned = B4.fade, B4.loop, B4.speed, B4.norm, B4.st, B4.lp, B4.panned
sub_boom, swish, ui_ping, heartbeat = B4.sub_boom, B4.swish, B4.ui_ping, B4.heartbeat
src4, src5, Bus, chime, sweep_filter = B5.src4, B5.src5, B5.Bus, B5.chime, B5.sweep_filter


def t(k):
    return T0 + k * BEAT


HERO_FROM = 2 / 24
FIRE = t(66) + 2.3 - HERO_FROM  # the lead Marlin fires the net (hero plate z1)
SWERVE = t(66) + 3.3 - HERO_FROM
FOUL = t(66) + 4.671 - HERO_FROM
VO = dict(v01=1.0, v02=5.25, v03=8.1, v04=9.9, v05=14.75, v06=21.75, v07=24.45, v08=27.0, v09=35.7, v10=38.3,
          v11=t(84) - 0.04, v12=t(88) - 0.04, v13=t(92) - 0.04, v14=t(96) + 0.62)
F1 = 43.654  # the v4.0 score sits in F minor


def drone(dur, seed=5):
    """Dark sustained bed on F: sub, octave, fifth; slowly breathing, with low filtered air."""
    r = np.random.default_rng(seed)
    tt_ = A.tt(dur)
    x = np.zeros(len(tt_))
    for f, a in ((F1, 1.0), (2 * F1, 0.7), (3 * F1, 0.3), (4 * F1, 0.2), (6 * F1, 0.05)):
        for det in (-0.25, 0.0, 0.3):
            x += a * np.sin(2 * np.pi * (f + det) * tt_ + r.uniform(0, 6.28))
    x *= 1 + 0.18 * np.sin(2 * np.pi * 0.11 * tt_) + 0.08 * np.sin(2 * np.pi * 0.37 * tt_ + 1.0)
    air = A.filt(A.colored(dur, 1.2), 'low', 420) * (1 + 0.5 * np.sin(2 * np.pi * 0.07 * tt_))
    y = A.rms_norm(x, -20) + A.rms_norm(air, -30)
    return np.stack([y, np.roll(y, 37)], axis=1)


def data_burst(n=10, span=0.35, seed=1):
    """A datalink packet: a quick run of soft high blips."""
    r = np.random.default_rng(seed)
    out = np.zeros(n_(span + 0.1))
    for i in range(n):
        b = A.blip(r.choice([2093.0, 2349.0, 2637.0, 3136.0]), 0.018, 0.008)
        j = n_(span * i / n)
        out[j:j + len(b)] += b[:len(out) - j]
    return out


def duck(vo_lens, depth_db, tt, lead=0.15, tail=0.3):
    d = np.zeros(len(tt))
    for k, s in VO.items():
        e = s + vo_lens[k]
        d = np.maximum(d, depth_db * smoothstep((tt - (s - lead)) / lead) * (1 - smoothstep((tt - e) / tail)))
    return (10 ** (-d / 20))[:, None]


def build_music(vo_lens):
    m = A.load(V4 / 'music.mp3')[:n_(DUR)]
    m = np.pad(m, ((0, n_(DUR) - len(m)), (0, 0)))
    tt = np.arange(len(m)) / SR
    # 06 Stop: the score ducks under the stop (darker, lower) while the outboards die, then opens back up into the finale
    dip = sweep_filter(m, FOUL - 0.02, FOUL + 0.25, 16000, 520)
    dip = sweep_filter(dip, FOUL + 0.25, FOUL + 1.6, 520, 520)
    dip = sweep_filter(dip, FOUL + 1.6, t(80), 520, 16000)
    i0, i1 = n_(FOUL - 0.02), n_(t(80))
    m[i0:i1] = dip[i0:i1]
    ride = np.interp(tt, [0, t(8), t(24) - 0.1, t(24), t(36), FOUL - 0.02, FOUL + 0.2, FOUL + 1.6, t(80), t(96), 60],
                     [-1.0, -2.0, -1.0, 0.0, 0.5, 0.5, -6.0, -6.0, 1.0, 1.5, 1.5])
    return m * (10 ** (ride / 20))[:, None] * duck(vo_lens, 6.0, tt)


def build_sfx():
    b = Bus()
    impact, braam, whoosh, riser, suck, sonar = (norm(src4(n), -4, 'peak') for n in ('impact', 'braam', 'whoosh', 'riser', 'suck', 'sonar'))
    whoosh = norm(lp(whoosh, 6000), -6, 'peak')
    boom = st(norm(sub_boom(), -3, 'peak'))

    def hit(at, db=0.0, braam_db=-4.0, with_braam=True, boom_db=-2.0):
        db -= 4.0
        b.add(impact, at - 0.012, db)
        b.add(boom, at - 0.004, db + boom_db)
        if with_braam:
            b.add(fade(braam, 0.004, 0.9), at - 0.01, db + braam_db)

    def cut_whoosh(at, db=-13.0, p=0.0, rate=1.0):
        b.add(panned(speed(whoosh, rate), p) * 1.3, at - 0.16 / rate, db)
        b.add(panned(st(swish()), -p), at - 0.2, db - 5)

    def swell(at, dur=0.9, db=-12.0):
        b.add(fade(lp(suck[-n_(dur):], 3500), 0.05, 0.005), at, db, end_at=True)

    hb = st(norm(heartbeat(), -3, 'peak'))
    # ---- the tension bed: an F drone under the whole film, raised wherever the score is low
    tt = np.arange(n_(DUR)) / SR
    lvl = np.interp(tt, [0, t(8), t(9), t(20), t(24), t(25), t(56), t(57), t(60), t(61), FOUL, FOUL + 0.6, t(80), t(81), t(96), t(97), 59.0, 60.0],
                    [-40, -40, -24, -24, -28, -38, -38, -20, -20, -38, -38, -17, -18, -38, -38, -9, -9, -16])
    b.add(drone(DUR) * (10 ** (lvl / 20))[:, None], 0.0, 0.0)
    # ---- 01 the boat (v4.0)
    gofast = norm(src4('gofast'), -15)
    b.add(fade(loop(gofast, t(8) + 0.05, 0.5), 0.35, 0.07), 0.0, -1.0)
    hit(0, -4.0, with_braam=False)
    swell(t(8), 1.0, -10.0)
    # ---- 02-1 Marlin waits (v4.0): sea, a slow pulse, the second hit
    sea = norm(loop(src4('ocean_night'), t(24) - t(8) + 0.5, 1.2), -23)
    water = norm(A.water_and_wind(t(24) - t(8) + 0.5), -26)
    b.add(fade(sea + water[:len(sea)], 0.25, 0.5), t(8), 0.0)
    for i, k in enumerate(range(8, 20, 2)):
        b.add(hb, t(k), -11.0 + 0.9 * i)
    hit(12, -9.0, with_braam=False, boom_db=0.0)
    # ---- 02-2 C2 · MISSION INCOMING: the tasking comes down over satcom to the panel on the hull
    cut_whoosh(t(20), -15.0, 0.4)
    b.add(fade(lp(panned(st(swish(0.9, 250, 2400)), np.linspace(0.7, 0.0, n_(0.9))), 2600), 0.05, 0.2), t(20) - 0.05, -13.0)  # downlink
    b.add(st(chime()), t(20) + 0.12, -11.0)
    b.add(st(chime()), t(22) + 0.05, -13.0)
    for i, at in enumerate((t(20) + 0.45, t(21) + 0.2, t(21.6), t(22) + 0.45, t(23))):
        b.add(st(data_burst(10 + 2 * i, 0.32, seed=i)), at, -17.0)
    hum = st(A.filt(sum(np.sin(2 * np.pi * f * A.tt(t(24) - t(20))) * a for f, a in ((174.6, 1.0), (349.2, 0.35))), 'low', 700))
    b.add(fade(norm(hum, -30), 0.2, 0.3), t(20), 0.0)
    b.add(norm(B5.dark_riser(t(24) - t(21)), -6, 'peak'), t(24), -12.0, end_at=True)
    swell(t(24), 0.9, -11.0)
    # ---- 03 Task (no label): the cut to the display, the nearest Marlins light up, the fan, the lift
    hit(24, -1.0)
    b.add(st(chime()), t(24) + 0.05, -12.0)
    for i, k in enumerate((26, 26.5, 27)):
        b.add(panned(st(ui_ping(1175 * 1.26 ** i)), (-0.5, 0.1, 0.55)[i]), t(k), -16.0)
    fan = norm(lp(src4('fan_spool'), 3000), -14)
    b.add(fade(fan, 0.05, 0.25), t(28) - 0.15, -2.0)
    for i, k in enumerate((30, 30.5, 31)):
        b.add(panned(st(swish(0.36)), (-0.6, 0.0, 0.6)[i]), t(k) - 0.05, -15.0)
        b.add(st(A.blip(1568 + 260 * i, 0.05, 0.02)), t(k), -22.0)
    run = norm(lp(src4('run'), 3800), -17)
    roar = fade(loop(run, t(36) - t(32) + 0.1, 0.5), 0.6, 0.08)
    roar *= np.linspace(0.45, 1.25, len(roar))[:, None]
    b.add(roar, t(32), -3.0)
    b.add(lp(panned(norm(src4('passby'), -8, 'peak'), np.linspace(-0.8, 0.8, len(src4('passby')))), 3200), t(34) - 0.2, -7.0)
    cut_whoosh(t(33), -14, -0.4)
    cut_whoosh(t(35), -12, 0.4, 1.15)
    swell(t(36), 0.9, -9.0)
    # ---- 04 Close: 01 SPRINT, full power, a cut on every beat (shortened: ends on beat 50)
    hit(36, 0.0)
    bed = loop(run, t(50) - t(36), 0.6)
    tb = np.arange(len(bed)) / SR + t(36)
    env_ = np.ones(len(bed))
    for a_, b_ in ((42, 44), (48, 50)):  # display cuts: the engine bed steps back
        env_ *= 1 - 0.8 * smoothstep((tb - (t(a_) - 0.04)) / 0.05) * (1 - smoothstep((tb - t(b_) + 0.03) / 0.05))
    b.add(fade(bed * env_[:, None], 0.03, 0.06), t(36), -4.5)
    for i, k in enumerate((38, 39, 40, 44, 45, 46, 47, 48)):
        cut_whoosh(t(k), -13.0 + (i % 3), (-0.55, 0.55, 0.0)[i % 3], (1.0, 1.12, 0.9)[i % 3])
    for k in (42, 43, 48, 49):  # track updates on the display
        b.add(st(A.blip(1760.0, 0.06, 0.03)), t(k), -15.0)
        b.add(st(A.blip(2637.0, 0.03, 0.015)), t(k) + 0.09, -21.0)
    b.add(lp(panned(norm(src4('passby'), -8, 'peak'), np.linspace(0.7, -0.7, len(src4('passby')))), 3200), t(45) + 0.3, -8.0)
    swell(t(50), 0.9, -10.0)
    # ---- 05 Shadow: 02 SHADOW; they take station and hold; the score breaks down; eyes on
    hit(50, 0.0, -5.0)
    cut_whoosh(t(52), -15.0, 0.3)
    b.add(st(chime()), t(54) - 0.2, -16.0)  # the box closes on the display
    b.add(fade(norm(src4('splash'), -6, 'peak'), 0.002, 0.3), t(54) + 0.35, -9.0)  # off the foil at standoff
    idle = norm(src4('idle'), -21)
    b.add(fade(loop(idle, t(56) - t(54) + 0.3, 0.8), 0.3, 0.3), t(54), -2.0)
    swell(t(56), 1.0, -8.0)
    b.add(fade(norm(src4('underwater'), -20), 0.05, 0.4), t(56), 0.0)
    b.add(st(B4.sensor_hum(t(60) - t(56))), t(56), -28.0)
    for k in (57, 58.5):
        b.add(hb, t(k), -9.0)
    b.add(norm(B5.dark_riser(t(60) - t(57.5)), -6, 'peak'), t(60), -11.0, end_at=True)
    hit(60, -4.0, -8.0)
    b.add(st(ui_ping(1760)), t(60) + 0.3, -16.0)  # LIVE
    b.add(fade(loop(idle, t(66) - t(60) + 0.3, 0.8), 0.3, 0.3), t(60), -3.0)
    b.add(fade(loop(norm(src5('hull_slap'), -22), t(66) - t(60) + 0.3, 0.8), 0.4, 0.2), t(60), 0.0)
    cut_whoosh(t(62), -15.0, -0.3)
    b.add(st(A.blip(2093.0, 0.05, 0.02)), t(64) + 0.6, -16.0)  # line of sight
    b.add(st(B5.snare_roll(t(66) - t(64))), t(64), -20.0)
    swell(t(66), 1.0, -9.0)
    # ---- 06 Stop: the hero shot. Authorization arrives, the lead Marlin fires the V-net, the go-fast swerves into a leg,
    #      the props foul, the outboards choke and die. The climax hit lands on the foul.
    hit(66, +1.0, -3.0)
    b.add(fade(loop(gofast, FOUL - t(66) + 0.2, 0.5), 0.3, 0.12), t(66), -3.0)  # the go-fast flat out
    b.add(lp(panned(fade(loop(run, FIRE + 1.2 - t(66), 0.4), 0.3, 0.6), 0.5), 3800), t(66), -9.0)  # the lead Marlin ahead
    b.add(st(chime()), FIRE - 0.45, -9.0)  # C2 · STOP AUTHORIZED
    b.add(st(sub_boom(1.6, 36.0, 30.0, 0.6)), FIRE - 0.45, -14.0)
    b.add(fade(lp(norm(src5('net_launch'), -3, 'peak'), 6500), 0.002, 0.3), FIRE - 0.01, -2.0)
    b.add(boom, FIRE, -8.0)
    b.add(norm(B5.net_splashes(9, 1.3), -3, 'peak'), FIRE + 0.3, -7.0)
    b.add(lp(panned(st(swish(0.8, 200, 1500)), 0.7), 1800), FIRE + 0.6, -16.0)  # the lead peels off
    rev = speed(gofast, 1.05)
    b.add(fade(loop(rev, FOUL - SWERVE + 0.1, 0.3), 0.15, 0.08), SWERVE, -4.0)  # hard over, throttle up
    b.add(fade(norm(src4('splash'), -8, 'peak'), 0.002, 0.3), SWERVE + 0.35, -12.0)
    hit(FOUL, +2.0, -2.0, boom_db=0.0)
    b.add(fade(norm(src5('engines_bog'), -13), 0.02, 0.5), FOUL - 0.05, 0.0)
    b.add(fade(lp(norm(src5('prop_jam'), -16), 1800), 0.05, 0.4), FOUL - 0.1, -2.0)
    b.add(fade(loop(norm(src5('hull_slap'), -20), t(80) - (FOUL + 1.0) + 0.3, 0.8), 0.8, 0.4), FOUL + 1.0, 0.0)
    b.add(fade(loop(idle, t(80) - (FOUL + 1.2) + 0.3, 0.8), 0.6, 0.3), FOUL + 1.2, -4.0)
    for k in np.arange(FOUL + 0.8, t(79), 2 * BEAT):
        b.add(hb, k, -12.0)
    b.add(norm(B5.dark_riser(t(80) - t(77)), -6, 'peak'), t(80), -12.0, end_at=True)
    swell(t(80), 1.0, -10.0)
    # ---- 06 Converge · three words: SPRINT. SHADOW. STOP.
    hit(80, -3.0, -6.0)
    for i in range(5):
        b.add(st(A.blip(1318.5, 0.05, 0.03)), t(81) + 0.1 * i, -20.0)
    for k in (84, 88, 92):
        b.add(panned(speed(whoosh, 0.85), 0.0), t(k) - 0.3, -11.0)
        hit(k, +1.0, -3.0)
    for k in (85, 86, 87, 89, 90, 91, 93):  # a tick on every cut under the words
        cut_whoosh(t(k), -19.0, (-0.4, 0.4)[k % 2], 1.1)
    swell(t(96), 1.2, -6.0)
    b.add(norm(B5.dark_riser(t(96) - t(94)), -6, 'peak'), t(96), -9.0, end_at=True)
    # ---- end card: the biggest hit, a long ring, the name; the tail never goes blank. No engine.
    hit(96, +2.5, -2.0, boom_db=0.0)
    b.add(st(norm(sub_boom(3.6, 32.0, 60.0, 1.1), -3, 'peak')), t(96), -2.0)
    b.add(fade(lp(braam, 1200), 0.01, 2.2), t(96), -10.0)
    b.add(fade(norm(loop(src4('ocean_night'), 60.0 - t(96), 1.0), -22), 0.6, 1.0), t(96) + 0.3, 0.0)
    b.add(fade(lp(braam, 900), 0.4, 2.4), t(98), -13.0)  # a long low ring under the name
    b.add(st(sub_boom(2.0, 30.0, 25.0, 0.9)), 58.1, -10.0)
    b.add(st(sub_boom(1.2, 32.0, 30.0, 0.5)), 59.3, -10.0)
    return b.buf


def build_vo():
    chain = Pedalboard([HighpassFilter(75), PeakFilter(180, gain_db=1.5, q=0.9), PeakFilter(3000, gain_db=3.0, q=0.8),
                        HighShelfFilter(8000, gain_db=2.0), Compressor(threshold_db=-22, ratio=4.0, attack_ms=3, release_ms=110), Gain(5.0)])
    verb = Pedalboard([Reverb(room_size=0.3, damping=0.55, wet_level=0.09, dry_level=1.0, width=0.9)])
    out = np.zeros((n_(DUR), 2))
    lens = {}
    for k, at in VO.items():
        x, sr = sf.read(V6 / 'vo' / f'{k}.wav', dtype='float32')
        assert sr == SR
        x = norm(x, -20.0)
        if k in ('v11', 'v12', 'v13', 'v14'):
            x = x * 10 ** (1.5 / 20)
        y = chain(x[None, :], SR)
        y = verb(np.repeat(y, 2, axis=0), SR).T
        lens[k] = len(x) / SR
        i0 = n_(at)
        out[i0:i0 + len(y)] += y[:len(out) - i0]
    return out, lens


TARGET_LUFS = -14.0
CEILING = 10 ** (-3.0 / 20)


def master(music, sfx, vo):
    mix = ((music + sfx + vo) * 10 ** (-6.0 / 20)).astype(np.float32)
    glue = Pedalboard([HighpassFilter(28), Compressor(threshold_db=-16, ratio=1.6, attack_ms=30, release_ms=250)])
    limiter = Pedalboard([Limiter(threshold_db=-2.6, release_ms=90)])
    pre = glue(mix.T, SR)
    gain_db = 0.0
    for _ in range(5):
        out = np.clip(limiter(pre * 10 ** (gain_db / 20), SR).T, -CEILING, CEILING)
        sf.write(V6 / 'mix_premaster.wav', out, SR, subtype='PCM_24')
        i_lufs, lra, peak, curve = B4.loudness(V6 / 'mix_premaster.wav')
        if abs(TARGET_LUFS - i_lufs) < 0.15:
            break
        gain_db += TARGET_LUFS - i_lufs
    out[-n_(0.9):] *= (np.linspace(1, 0, n_(0.9)) ** 1.5)[:, None]
    sf.write(V6 / 'mix_premaster.wav', out, SR, subtype='PCM_24')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(V6 / 'mix_premaster.wav'), '-ar', str(SR), '-c:a', 'flac', '-sample_fmt', 's16', str(V6 / 'mix.flac')], check=True)
    i_lufs, lra, peak, curve = B4.loudness(V6 / 'mix.flac')
    print(f'master gain {gain_db:+.1f} dB -> {i_lufs:.1f} LUFS, LRA {lra:.1f} LU, true peak {peak:.1f} dBFS')
    print('short-term loudness every 3 s:', ' '.join(f'{v:.0f}' for v in curve))


def main():
    if '--master-only' in sys.argv:
        music, sfx, vo = (sf.read(V6 / f'{n}.wav', dtype='float64')[0] for n in ('music', 'sfx', 'vo'))
        return master(music, sfx, vo)
    vo, vo_lens = build_vo()
    music = build_music(vo_lens) * 10 ** (-2.0 / 20)
    tt = np.arange(n_(DUR)) / SR
    sfx = build_sfx() * duck(vo_lens, 5.0, tt)
    for name, x in (('music', music), ('sfx', sfx), ('vo', vo)):
        sf.write(V6 / f'{name}.wav', x, SR, subtype='FLOAT')
    json.dump(dict(beat=BEAT, t0=T0, vo=VO, vo_lens=vo_lens, fire=FIRE, foul=FOUL), open(V6 / 'timeline.json', 'w'), indent=1)
    for name, at in VO.items():
        print(f'{name} {at:6.2f} -> {at + vo_lens[name]:6.2f}')
    master(music, sfx, vo)


if __name__ == '__main__':
    main()
