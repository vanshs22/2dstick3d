"""sound_mix: the film's sound, made and mixed. Every sound event of audio.json becomes a real sound from Earshot (github.com/Leonxlnx/earshot, MIT: `pip install <clone>`), placed on its picture, in the acoustics of its place, under the voice.
    <python with earshot> studio/sound_mix.py <film dir> <out dir> [--voice voice.wav]      writes mix.wav, stems (voice, fx, ambience), sound_report.json; exit 1 when an event has no honest sound
The name of an event is looked up in WANT first (a sound built from recorded parts, tuned for film), then asked for in words. Earshot says when it only guesses: a guess is a fault here, never a silent stand-in."""
import json, os, re, subprocess, sys, wave
import numpy as np
SR = 48000; DB = lambda x: 10 ** (x / 20)
P = lambda s, **k: dict(sound=s, **k)
# event words -> layers. pitch in semitones, gain in dB, at in s, lowpass in Hz
WANT = [
 (r'silence|crowd hush|murmur stops', []),
 (r'rope (creak|strain)', [P('door/creak', pitch=-4, gain=-5, dur=2.2), P('ratchet/wrench', pitch=-9, gain=-22, lowpass=1200)]),
 (r'rope snap', [P('whip/crack', gain=0), P('hit/wood', pitch=-6, gain=-4), P('whoosh/rope', at=.05, gain=-5)]),
 (r'spring creak', [P('door/creak', pitch=5, gain=-6), P('hit/metal', pitch=-3, gain=-22)]),
 (r'spring hum', [P('hit/metal', pitch=-12, gain=-7), P('bell/bike', pitch=-19, gain=-18, lowpass=900)]),
 (r'(wood|timber) creak', [P('door/creak', pitch=-7, gain=-2)]), (r'(timber|wood) rattle', [P('hit/wood', gain=-6), P('hit/wood', at=.11, pitch=-3, gain=-9), P('hit/wood', at=.19, pitch=2, gain=-12), P('hit/wood', at=.3, pitch=-2, gain=-15)]),
 (r'heavy crash', [P('break/crate', pitch=-5), P('boom/deep', gain=-4), P('tree/fall', gain=-9, at=.05), P('hit/wood', pitch=-9, at=.12, gain=-3)]), (r'(wood )?splinter', [P('break/crate', pitch=2, gain=-5), P('step/twigs', at=.2, gain=-10)]), (r'dust settl', [P('step/gravel', pitch=4, gain=-16, lowpass=3500), P('fall/air', gain=-18, lowpass=1500)]),
 (r'metal tick', [P('ratchet/wrench', gain=-4, dur=.5)]), (r'metal clang', [P('hit/metal', pitch=-5), P('impact/metal', gain=-3), P('boom/short', gain=-6)]), (r'metal ring', [P('hit/metal', pitch=-2, gain=-4), P('bell/desk', pitch=-14, gain=-14)]),
 (r'axe whoosh', [P('whoosh/heavy'), P('whoosh/blade', gain=-7)]), (r'axe thud|axe chop', [P('hit/wood', pitch=-5), P('knife/chop', pitch=-8, gain=-2), P('boom/short', gain=-9)]),
 (r'crowd gasp', [P('gasp/breath', pitch=d, at=t, gain=g) for d, t, g in ((0, 0, -4), (-4, .05, -6), (3, .08, -7), (-7, .11, -7), (5, .15, -10), (-2, .2, -9))]),
 (r'cheer', [P('crowd/cheer')]), (r'applause', [P('applause/audience', gain=-3)]), (r'(hall|crowd).*murmur|murmur', [P('cafe/busy', gain=-14, lowpass=2600, dur=2.6)]), (r'one voice', [P('gasp/breath', pitch=-5, gain=-14, lowpass=1800)]),
 (r'low swell|swell', [P('sub/swell', gain=-6)]), (r'(lift|elevator) chime', [P('elevator/ding', gain=-6)]), (r'footsteps', [P('step/stone', at=.48 * i, pitch=(0, 1, -1)[i % 3], gain=-8) for i in range(3)]), (r'doors? slide', [P('door/slide', pitch=-5, gain=-4), P('rumble/quake', gain=-24, dur=1.2)]), (r'soft thud', [P('impact/deep', gain=-10, lowpass=500), P('door/close', pitch=-4, gain=-14)]),
 (r'footsteps on grass', [P('step/grass', at=0.5 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-7) for i in range(4)]),
 (r'footsteps on leaves', [P('step/leaves', at=0.5 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-7) for i in range(4)]),
 (r'footsteps on gravel', [P('step/gravel', at=0.5 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-7) for i in range(4)]),
 (r'footsteps on sand', [P('step/powder', at=0.5 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-7) for i in range(4)]),
 (r'footsteps on stone', [P('step/stone', at=0.5 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-7) for i in range(4)]),
 (r'footsteps on concrete', [P('step/concrete', at=0.5 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-7) for i in range(4)]),
 (r'footsteps on wood', [P('step/floorboard', at=0.5 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-7) for i in range(4)]),
 (r'footsteps on tile', [P('step/tile', at=0.5 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-7) for i in range(4)]),
 (r'running on grass', [P('step/grass', at=0.27 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-5) for i in range(6)]),
 (r'running on leaves', [P('step/leaves', at=0.27 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-5) for i in range(6)]),
 (r'running on gravel', [P('step/gravel', at=0.27 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-5) for i in range(6)]),
 (r'running on sand', [P('step/powder', at=0.27 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-5) for i in range(6)]),
 (r'running on stone', [P('step/stone', at=0.27 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-5) for i in range(6)]),
 (r'running on concrete', [P('step/concrete', at=0.27 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-5) for i in range(6)]),
 (r'running on wood', [P('step/floorboard', at=0.27 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-5) for i in range(6)]),
 (r'running on tile', [P('step/tile', at=0.27 * i, pitch=(0, 1, -1, 2)[i % 3], gain=-5) for i in range(6)]),
 (r'hands at work', [P('cloth/rustle', gain=-12), P('hit/wood', gain=-20, at=.12)]), (r'hand takes', [P('glass/set', gain=-10)]), (r'wet lick', [P('cloth/rustle', gain=-16), P('pop/bubble', gain=-10, at=.1)]), (r'stir', [P('spoon/stir', gain=-6, dur=1.0)]), (r'door opens', [P('door/open', gain=-6)]), (r'door shuts', [P('door/close', gain=-5)]), (r'paper page', [P('paper/page', gain=-6)]), (r'cloth rustle', [P('cloth/rustle', gain=-9)]), (r'sleeve whoosh', [P('whoosh/cloth', gain=-10), P('cloth/rustle', gain=-16)]),
 (r'dog', [P('dog/bark', gain=-9)]), (r'rooster', [P('rooster/crow', gain=-12)]), (r'cow', [P('cow/moo', gain=-10)]), (r'owl', [P('owl/hoot', gain=-9)]), (r'wind gust', [P('wind/open', gain=-10, dur=2.5)]), (r'fire', [P('fire/camp', gain=-10, dur=2)]), (r'train', [P('train/pass', gain=-8, dur=2.5), P('train/horn', gain=-16)]), (r'splash', [P('water/plop', gain=-3)]), (r'typing', [P('typewriter/key', at=.11 * i, gain=-8) for i in range(6)]), (r'write|pencil', [P('pencil/write', gain=-8)]), (r'clock tick', [P('clock/mechanical', gain=-8, dur=1.6)]), (r'switch', [P('switch/industrial', gain=-6)]), (r'pour', [P('water/pour', gain=-7, dur=1.4)]), (r'coins', [P('coins/handful', gain=-6)]),
 (r'bright sting', [P('sting/soft', gain=-7), P('sparkle/burst', gain=-15)]), (r'big reveal', [P('sting/reveal', gain=-4), P('boom/deep', gain=-6)]), (r'rise', [P('rise/tension', gain=-6)]), (r'cymbal swell', [P('swell/cymbal', gain=-8)]), (r'drum ?roll', [P('roll/drum', gain=-7)]), (r'pop', [P('pop/bubble', gain=-4)]), (r'steam hiss', [P('steam_engine/chuff', gain=-6), P('kettle/boil', gain=-12, dur=1.5)]), (r'glass clink', [P('glass/clink', gain=-4)]), (r'laugh', [P('laugh/crowd', gain=-8)]), (r'jump back', [P('jump/spring', gain=-8)]), (r'ice crack', [P('ice/crack', gain=-3)]),
 (r'low rumble', [P('rumble/quake', gain=-4)]), (r'heartbeat', [P('heart/beat')]), (r'riser', [P('riser/tension', gain=-5)]), (r'reversed swell', [P('rise/reverse', gain=-4)]), (r'room tone', []), (r'city hum', [])]
AMB = [(r'night', [('night/crickets', -6, 5000), ('wind/open', -12, 700)]), (r'sea|beach|coast', [('waves/sand', -4, 4000)]), (r'farm|field|meadow', [('wind/trees', -6, 2500), ('wind/open', -14, 700)]), (r'mountain|cliff', [('wind/mountain', -5, 1500)]), (r'hall|murmur|street|station|crowd', [('cafe/busy', -13, 1800), ('room_tone/quiet', -4, None)]), (r'machine|factory|workshop', [('room_tone/quiet', 0, None), ('rumble/quake', -14, 220)]), (r'traffic|modern|city', [('city/distant', 0, None)]), (r'wood|forest|bird', [('wind/window', -12, 900)]), (r'', [('room_tone/quiet', 0, None)])]
SIDE = .35   # how wide everything but the voice may be: the ten originals are nearly mono (correlation over .98), so a phone speaker loses nothing
def narrow(x, k=SIDE): m = x.mean(1, keepdims=True); return m + (x - m) * k
def peak(x): return max(float(np.abs(np.fft.irfft(np.pad(np.fft.rfft(x[i:i + SR, c]), (0, 3 * SR // 2 + 1 if len(x[i:i + SR]) == SR else 0)), 4 * SR if len(x[i:i + SR]) == SR else None) * (4 if len(x[i:i + SR]) == SR else 1)).max()) for i in range(0, len(x), SR) for c in (0, 1) if len(x[i:i + SR]) > 1)   # between the samples too
ROOM = [(r'hall|station|church|exhibition', .55, 2.4), (r'warehouse|factory|machine', .4, 1.7), (r'lobby|office|modern', .18, .6), (r'street|city|forest|traffic', .06, .5), (r'', .15, .5)]   # wet share, seconds of tail


def low(x, hz):
    if not hz: return x
    F = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F / np.sqrt(1 + (f / hz) ** 6)[:, None], len(x), axis=0)
def high(x, hz): F = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * (1 - 1 / np.sqrt(1 + (f / hz) ** 4))[:, None], len(x), axis=0) if hz else x
def tail(x, wet, sec):
    """the room answers: a decaying noise tail whose highs die first, after a gap that tells the distance of the walls"""
    if wet <= 0: return x
    n = int(sec * SR); r = np.random.default_rng(3); t = np.arange(n) / SR; ir = r.normal(size=(n, 2)) * np.exp(-6.9 * t / sec)[:, None]; ir = low(ir, 3500) * .6 + low(ir, 900); ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); m = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(ir, m, axis=0), m, axis=0); return np.vstack([x, np.zeros((n, 2))]) + y * wet
def put(bus, x, t): i = max(0, int(t * SR)); n = min(len(x), len(bus) - i); n > 0 and np.add(bus[i:i + n], x[:n], out=bus[i:i + n])
def save(p, x):
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')); import sfx_cc0
# a recording comes first (tools/sfx_cc0.py, CC0); a made sound only where no recording is fetched or listed
R = lambda name, **k: dict(sound='rec/' + name, **k)
REC = [
 (r'glass clink', [R('glass_01', gain=-4)]), (r'door shuts', [R('door_close_02', gain=-3)]), (r'footsteps on wood', [R(f'sfx100v2_footstep_wood_0{1 + i % 4}', at=.5 * i, gain=-8) for i in range(3)]),
 (r'paper page', [R('paper_01', gain=-6)]), (r'metal tick', [R('metal_01', gain=-8)]), (r'metal ring', [R('metal_05', gain=-5)]), (r'soft thud', [R('sfx100v2_wood_hit_01', gain=-6, lowpass=1800)]),
 (r'wet lick', [R('sfx100v2_footstep_wet_01', gain=-8)]), (r'\bpop\b', [R('plop_01', gain=-4), R('splash_01', at=.04, gain=-12)]),
]


def recorded(text):
    """the recorded layers for an event, or None when there is no recording of it on this machine"""
    hit = [L for rx, L in REC if re.search(rx, text, re.I)]
    return hit[0] if hit and all(os.path.exists(sfx_cc0.path(l['sound'][4:])) for l in hit[0]) else None


def decode(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, '<f4').reshape(-1, 2).astype(float)


def load(p):
    with wave.open(p) as w: a = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()) / 32768; sr = w.getframerate()
    a = np.repeat(a, 2, 1) if a.shape[1] == 1 else a; n = int(len(a) * SR / sr); t = np.arange(n) * sr / SR; return np.stack([np.interp(t, np.arange(len(a)), a[:, c]) for c in (0, 1)], 1)
def pick(T, text): return next(x for x in T if re.search(x[0], text, re.I))
def lufs_ish(x): e = high(x, 80); b = SR * 2 // 5; q = np.array([(e[i:i + b] ** 2).mean() for i in range(0, max(1, len(e) - b), b)]); q = q[q > 1e-7]; return -.7 + 10 * np.log10(2 * q[q > q.mean() * .1].mean()) if len(q) else -99



def swell(shots, n):
    """the whole mix breathes with the story: .8 dB per step of energy, over about half a second. A calm row is quieter, so the hit after it is felt"""
    k = 480; g = np.zeros(n // k + 1); [g.__setitem__(slice(int(s['start'] * SR / k), None), .8 * (s.get('energy', 3) - 3)) for s in shots]; return DB(np.interp(np.arange(n), np.arange(len(g)) * k, np.convolve(np.pad(g, 25, 'edge'), np.ones(51) / 51, 'valid')))

def main(film, out, voice=None):
    from earshot import sounds as C; from earshot.make import make
    A = json.load(open(f'{film}/audio.json')); shots = {s['id']: s for s in json.load(open(f'{film}/shots.json'))['shots']}; os.makedirs(out, exist_ok=True); T = A['total_s'] + .6; n = int(T * SR); fx, am = np.zeros((n, 2)), np.zeros((n, 2)); rep, seen = [], {}
    def shaped(l, seed):
        k = {q: l[q] for q in ('pitch',) if False}; y = decode(sfx_cc0.path(l['sound'][4:])) if l['sound'].startswith('rec/') else np.asarray(C.render(l['sound'], seed=seed)[0], float); y = y if y.ndim == 2 else np.stack([y, y], 1); y = y / max(1e-6, np.abs(y).max()) * .7
        if l.get('pitch'): r = 2 ** (l['pitch'] / 12); t = np.arange(int(len(y) / r)) * r; y = np.stack([np.interp(t, np.arange(len(y)), y[:, c]) for c in (0, 1)], 1)
        if l.get('dur') and len(y) > l['dur'] * SR: y = y[:int(l['dur'] * SR)].copy(); f = min(len(y), int(.25 * SR)); y[-f:] *= np.linspace(1, 0, f)[:, None]
        return low(y, l.get('lowpass')) * DB(l.get('gain', 0))
    for e in A['events']:
        s = shots[e['shot']]; seen[e['sound']] = sd = seen.get(e['sound'], 0) + 1; hit = [x for x in WANT if re.search(x[0], e['sound'], re.I)]; rec = recorded(e['sound']); hit = [(None, rec)] if rec else hit
        if hit: L = hit[0][1]; how = '+'.join(l['sound'] for l in L) or 'nothing (on purpose)'
        else:
            r = make(e['sound'], os.path.join(out, 'tmp.wav')); how = r['sound']; L = [P(r['sound'], gain=-4)]
            if r.get('unknown') or r.get('not_in_sound'): rep.append(dict(shot=e['shot'], sound=e['sound'], used=how, fault=f"Earshot does not know {r.get('unknown') or r.get('not_in_sound')}: add a line to WANT or build it")); continue
        rm = pick(ROOM, s['location']); x = np.zeros((int(6 * SR), 2)); f = s.get('sfx_fx') or {}
        for i, l in enumerate(L): put(x, shaped(l, sd * 7 + i), l.get('at', 0))
        x = x[:np.nonzero(np.abs(x).max(1) > 1e-4)[0][-1] + 1] if np.abs(x).max() > 1e-4 else x[:1]; x = high(low(x, f.get('lowpass')), f.get('highpass')); x = tail(x, min(1, rm[1] * f.get('room', 1)), rm[2] * min(1.6, f.get('room', 1))); put(fx, x * DB(e['level_db'] + 9), e['t']); rep.append(dict(shot=e['shot'], t=e['t'], sound=e['sound'], used=how))
    for lid in dict.fromkeys(s['location'] for s in shots.values()):   # a bed per place, cross-faded where the place changes
        text = f"{lid} {A['ambience'].get(lid, '')}"; bed = np.zeros((n, 2))
        for sid, g, lp in pick(AMB, text)[1]: y, _ = C.render(sid, seed=2); y = low(np.asarray(y, float), lp); y = y / max(1e-6, np.sqrt((y ** 2).mean())) * DB(-31 + g); bed += np.tile(y, (n // len(y) + 1, 1))[:n]
        env = np.zeros(n); [env.__setitem__(slice(int(s['start'] * SR), int((s['start'] + s['duration']) * SR)), 1) for s in shots.values() if s['location'] == lid]; k = int(.18 * SR); env = np.convolve(env, np.ones(k) / k, 'same') if n < 4e5 else np.interp(np.arange(n), np.arange(0, n, 480), np.convolve(env[::480], np.ones(18) / 18, 'same')); am += bed * env[:, None]
    for e in A['events']:   # silence is an event: the bed drops away
        if re.search('silence', e['sound']): i = int(e['t'] * SR); j = min(n, i + int(.8 * SR)); lo = .5 if (A.get('music') or {}).get('rows') else .08; d = np.interp(np.arange(n), [i - 2000, i, j, j + 12000], [1, lo, lo, 1]); am *= d[:, None]
    v = load(voice)[:n] if voice else np.zeros((1, 2)); vo = np.zeros((n, 2)); put(vo, v, 0)
    if voice: vo *= DB(-17 - lufs_ish(vo)); q = np.interp(np.arange(n), np.arange(0, n, 480), np.convolve([np.abs(vo[i:i + 480]).max() for i in range(0, n, 480)], np.ones(14) / 14, 'same')); duck = 1 - .6 * np.clip(q / .08, 0, 1); am *= duck[:, None]; fx *= (1 - .42 * np.clip(q / .08, 0, 1))[:, None]
    mu = np.zeros((n, 2)); tune = None; Q = A.get('music') or {}
    if Q.get('rows'):   # the bed lies 15 dB under the voice in the pauses, 18 under the words, and never stops
        import score
        if all(e_ in score.MOODY for _, _, e_ in Q['rows']): mu, tune = score.moods(T, Q['rows'])   # named moods: a tune each
        else: mu, tune = score.bed(T, Q['rows'], Q.get('answer'), Q.get('mood') or 'playful')
        mu = high(mu, 45) * DB(-17 - 13.5 - lufs_ish(mu)); mu *= (1 - .3 * np.clip(q / .08, 0, 1))[:, None] if voice else 1
    if Q.get('stop'): i_ = int(Q['stop'] * SR); mu[i_:i_ + 1500] *= np.linspace(1, 0, len(mu[i_:i_ + 1500]))[:, None]; mu[i_ + 1500:] = 0   # the music is cut dead
    fx, am, mu = narrow(fx), narrow(am), narrow(mu); m = (vo + fx + am + mu) * swell(shots.values(), n)[:, None]; m *= DB(-14 - lufs_ish(m)); pk = np.abs(m).max(1); lim = np.minimum(1, .8 / np.maximum(pk, 1e-6)); w = 480; g = np.array([lim[max(0, i - w):i + 2 * w].min() for i in range(0, n, w)]); m *= np.interp(np.arange(n), np.arange(0, n, w), np.convolve(np.pad(g, 2, 'edge'), np.ones(5) / 5, 'valid'))[:, None]   # look-ahead limiter
    m *= min(1, .83 / max(1e-6, peak(m)))   # -1.6 dB true peak: coding to AAC adds some
    for k, x in dict(mix=m, voice=vo, fx=fx, ambience=am, music=mu).items(): save(f'{out}/{k}.wav', x)
    os.path.exists(f'{out}/tmp.wav') and os.remove(f'{out}/tmp.wav'); bad = [r for r in rep if 'fault' in r]; json.dump(dict(music=tune, true_peak_db=round(20 * np.log10(max(1e-6, peak(m))), 2), events=rep, faults=len(bad), loudness_estimate=round(float(lufs_ish(m)), 1)), open(f'{out}/sound_report.json', 'w'), indent=1); [print('FAULT', r['shot'], r['sound'], r['fault']) for r in bad]; print(f'{len(rep)} events, {len(bad)} faults, about {lufs_ish(m):.1f} LUFS'); return len(bad)


if __name__ == '__main__': a = sys.argv; sys.exit(1 if main(a[1], a[2], a[a.index('--voice') + 1] if '--voice' in a else None) else 0)
