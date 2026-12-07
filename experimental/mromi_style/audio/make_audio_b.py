# 30 s mix: voice (piper) + music bed (musicbox/vibes/pad, A minor, 84 bpm) ducked under speech + synthesized SFX on the picture's moves.
# Built on the DSP/instrument modules of mromidev/claude-animated-shorts (MIT) copied next to this file.
import sys, json, numpy as np
from dsp import *
import sfx_gen as G, instruments as I
D = sys.argv[1]; N = ns(30.0); r = rng(7)
voice, sr = read_wav(f'{D}/voice.wav') if True else None
voice = st(voice)[:, :N] if voice.ndim else voice
vo = np.zeros((2, N)); vo[:, :voice.shape[1]] = voice[:, :N]
W = json.load(open(f'{D}/words.json'))
def tw(word, n=1):
    k = 0
    for w, a, b in W:
        if w.strip('.,:').lower() == word.lower():
            k += 1
            if k == n: return a
    raise KeyError(word)
# ---- music: slow minor box-and-pad bed, never louder than the voice
m = np.zeros((2, N)); bpm = 84; beat = 60 / bpm
notes = [57, 60, 64, 60, 55, 59, 62, 59, 53, 57, 60, 57, 52, 56, 59, 56]   # Am  G  F  E  arpeggios
for i in range(int(30 / beat)):
    n = notes[i % len(notes)]
    place(m, pan(I.musicbox(I.m2f(n + 12), 0.5, rng(i), 1.4), -0.3 + 0.6 * (i % 2)), i * beat, 0.5)
for k, (a, ch) in enumerate([(0, [45, 52, 57]), (6, [43, 50, 55]), (12, [41, 48, 53]), (18, [40, 47, 52]), (24, [45, 52, 57])]):
    place(m, I.pad([I.m2f(x) for x in ch], 6.0, 0.35, rng(k), att=1.2, rel=1.2), a, 0.35)
place(m, I.pad([I.m2f(45), I.m2f(52), I.m2f(60)], 3.2, 0.4, rng(99), att=0.5, rel=2.0), 26.9, 0.45)
# duck under speech (voice envelope, 120 ms attack / 400 ms release)
env = np.abs(vo[0]); env = lp(env, 12.0); env = env / (env.max() + 1e-9); duck = 1 - 0.65 * np.clip(env * 3, 0, 1)
m *= duck[None, :]
# ---- sfx: one cue per visible action in remotion_story30b/SHOTLIST.md
s = np.zeros((2, N))
for word, lead in [('move', .5), ('phone', .5), ('box', .5), ('tower', .75), ('Career', .5), ('still', .8)]:
    t = tw(word) - lead
    place(s, pan(G.whoosh(0.9, rng(int(t * 10)), 0.28, 300, 2400), 0.2), max(0, t), 0.5)
place(s, pan(G.stick_slip(0.9, 14, rng(21)), 0.4), tw('move') + 0.35, 0.45)                       # his desk is pushed away
place(s, G.clink(rng(11), 1800, 0.12), tw('computer') + 0.05, 0.4); place(s, G.rattle(0.3, rng(12)), tw('computer') + 0.1, 0.25)   # monitor taken
place(s, G.clink(rng(13), 3300, 0.1), tw('phone') - 0.3, 0.3); place(s, G.clink(rng(14), 3300, 0.1), tw('phone') - 0.05, 0.3)       # phone rings, then is lifted
place(s, G.creak(0.8, rng(15)), tw('arrives') - 0.3, 0.35)                                       # door swings open
for k in range(5): place(s, pan(G.stroll_step(rng(k), 0.5), 0.3 - 0.1 * k), 9.4 + 0.42 * k, 0.45)   # boss walks in
place(s, G.push_thump(rng(16)), tw('box') + 0.15, 0.5)                                           # box set down
place(s, G.clink(rng(5), 2600, 0.5), tw('key') + 0.35, 0.35); place(s, G.clink(rng(6), 3300, 0.4), tw('key') + 0.5, 0.25)   # key chime
for k in range(5): place(s, pan(G.stroll_step(rng(40 + k), 0.5), -0.3 + 0.1 * k), 18.3 + 0.46 * k, 0.45)   # he walks to the door
place(s, G.creak(0.8, rng(8)), 20.6, 0.3)
for k in range(8): place(s, G.clink(rng(60 + k), 4200, 0.03), 23.1 + 0.4 * k, 0.12)             # empty-room clock
place(s, I.timpani(55, 0.7, rng(3), 2.4), 26.1, 0.5)             # callback hit as the old man appears
place(s, I.brush(0.5, rng(4), 0.5, True), 0.05, 0.3)
# ---- room tone bed per scene kind (scenes.json = same list the video's SCENES uses); crossfaded, ducked under speech
import os
bed = np.zeros((2, N))
if os.path.exists(f'{D}/scenes.json'):
    SC = json.load(open(f'{D}/scenes.json')); KIND = {'office': (1.0, 900, 0.10, 120), 'interior': (1.6, 500, 0.07, 90), 'street': (1.0, 2500, 0.16, 0),
                                                      'wind': (1.4, 1800, 0.14, 0), 'night': (1.8, 700, 0.08, 55)}   # (noise slope, lowpass Hz, level, hum Hz)
    import re; ROOMS = dict(re.findall(r"^\s+(\w+):\s+\{key.*?room: '(\w+)'", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine_patches', 'scene.ts')).read(), re.M))   # one source: scene.ts
    for i, (t0, kind) in enumerate(SC):
        t1 = SC[i + 1][0] if i + 1 < len(SC) else 30.0; room = ROOMS[kind]; a, b = ns(max(0, t0 - 0.25)), min(N, ns(t1 + 0.25)); n = b - a
        slope, f_lp, lev, hum = KIND[room]; r2 = rng(100 + i)
        x = lp(colored(n, r2, slope), f_lp) * lev * 0.35
        if hum: x = x + 0.012 * np.sin(2 * np.pi * hum * np.arange(n) / SR)
        e = np.ones(n); fi = min(n // 2, ns(0.5)); e[:fi] = np.linspace(0, 1, fi); e[-fi:] = np.linspace(1, 0, fi)
        bed[:, a:b] += (x * e)[None, :]
bed *= (1 - 0.35 * np.clip(env * 3, 0, 1))[None, :]
mix = vo * 1.0 + m * 0.5 + s * 0.6 + bed
L = integrated(mix); mix *= dbg(-14.0 - L)
pk = np.abs(mix).max()
if pk > 0.89: mix *= 0.89 / pk
write_wav(f'{D}/mix.wav', mix, 24)
print('LUFS', round(integrated(mix), 2), 'peak', round(20 * np.log10(np.abs(mix).max()), 1), 'dB', 'dur', mix.shape[1] / SR)
