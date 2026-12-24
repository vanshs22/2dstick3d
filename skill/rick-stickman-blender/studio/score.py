"""score: one piece of music for the whole film, composed and played by Earshot (github.com/Leonxlnx/earshot, MIT). The same tune runs from the first word to the last; the energy of each row says how many instruments play.
    y = score.bed(total seconds, [(start, end, energy 1..5)], answer=second of the answer, mood='playful|warm|dark', seed)      -> stereo at 48 kHz, loudest 400 ms at about -20 dBFS
The tempo is bent by a few percent so that a bar begins exactly on the answer: the picture, the word and the downbeat fall together."""
import numpy as np
SR = 48000
MOOD = dict(playful=dict(style='playful', mode='major'), curious=dict(style='playful', mode='dorian'), warm=dict(style='warm', mode='major'), dark=dict(style='warm', mode='minor'))
NEED = dict(comp=1, texture=1, keys=1, bass=2, arp=2, drum=3, motif=4)   # the row energy from which a kind of part plays


def tempo(bpm, answer, lead=0.0):
    """nearest tempo whose bar line falls on the answer"""
    if not answer or answer - lead < 3: return bpm
    bar = lambda b: 240 / b; n = round((answer - lead) / bar(bpm)); return 240 * n / (answer - lead) if n else bpm


def gains(n, rows, need, soft=.35):
    g = np.zeros(n)
    for a, b, e in rows: g[int(a * SR):int(b * SR)] = 0 if e < need else min(1, .62 + .19 * (e - need))
    if need == 1: g = np.maximum(g, .6)   # the main instrument never stops
    k = max(1, int(soft * SR / 480)); q = np.convolve(np.pad(g[::480], k, 'edge'), np.ones(k) / k, 'same')[k:-k]; return np.interp(np.arange(n), np.arange(0, n, 480)[:len(q)], q)


def bed(total, rows, answer=None, mood='playful', seed=7):
    from earshot.forge import dsp; from earshot.synth import music
    m = MOOD[mood]; st = music.STYLES[m['style']]; bpm = tempo(st['bpm'], answer, .04); bars = max(4, int(np.ceil((total - .4) / (240 / bpm)))); plan = music.compose(m['style'], dsp.rng(seed), bpm=bpm, bars=bars, mode=m['mode'], energy=.35, loop=False)
    y, parts = music.render(plan, dsp.rng(seed), stems=True); n = int(total * SR); kind = {p['name']: p.get('pattern') or 'texture' for p in plan['parts']}; dry = sum(parts.values()); wet = y / max(1e-9, np.abs(y).max()) ; k = np.abs(dry).max(); room = y - dry * float((y * dry).sum() / max(1e-9, (dry * dry).sum())); out = np.zeros((n, 2))
    fit = lambda x: np.vstack([x, np.zeros((max(0, n - len(x)), 2))])[:n]
    for name, x in parts.items(): out += fit(x) * gains(n, rows, NEED.get(kind[name], 2))[:, None]
    out += fit(room) * gains(n, rows, 1)[:, None] * .8; w = int(.4 * SR); loud = max(np.sqrt((out[i:i + w] ** 2).mean()) for i in range(0, max(1, n - w), w)); out *= .1 / max(1e-9, loud)
    f = int(.35 * SR); out[-f:] *= np.linspace(1, 0, f)[:, None]; return out, dict(style=m['style'], mode=plan['mode'], bpm=round(bpm, 2), bars=bars, parts={k: kind[k] for k in parts})


# ---- one short tune per mood, so a change of beat is heard as a change of music
MOODY = ('hook_mystery', 'reveal_wonder', 'micro_creepy', 'chaos_comedy', 'silence_drop')


def _note(hz, sec, harm=((1, 1.0),), attack=.005, decay=None):
    t = np.arange(int(sec * SR)) / SR; y = sum(a * np.sin(2 * np.pi * hz * k * t) for k, a in harm)
    env = np.minimum(1, t / attack) * (np.exp(-t / decay) if decay else np.minimum(1, (sec - t) / min(.25, sec / 3))); return y * env


def _phrase(name, sec):
    n = int(sec * SR); y = np.zeros(n); add = lambda x, at: (lambda i: y.__setitem__(slice(i, i + len(x[:n - i])), y[i:i + len(x[:n - i])] + x[:n - i]))(int(at * SR)) if at < sec else None
    if name == 'hook_mystery':   # dry plucked strings, a question that climbs
        for i, m in enumerate((57, 60, 64, 63) * 8): add(_note(_hz(m), .3, ((1, 1), (2, .45), (3, .2)), .002, .07), .22 * i)
    elif name == 'reveal_wonder':   # a held chord that opens
        for m in (48, 55, 60, 64, 67, 72): add(.35 * (_note(_hz(m), sec, ((1, 1), (2, .25)), .5) + _note(_hz(m) * 1.004, sec, ((1, 1),), .5)), 0)
    elif name == 'micro_creepy':   # a low reed that stumbles, and something buzzing
        for i, m in enumerate((38, 41, 39, 44, 38) * 6): add(_note(_hz(m), .2, ((1, 1), (3, .5), (5, .3), (7, .15)), .02), .27 * i)
        add(.08 * _note(176, sec, ((1, 1), (2, .7), (3, .5)), .1) * (.6 + .4 * np.sin(2 * np.pi * 11 * np.arange(n) / SR)), 0)
    elif name == 'chaos_comedy':   # oom-pah, striding
        for i in range(24): add(_note(_hz((43, 50)[i % 4 // 2]), .18, ((1, 1), (2, .3)), .004, .09), .36 * i); [add(.4 * _note(_hz(m), .12, ((1, 1), (2, .5)), .003, .05), .36 * i + .18) for m in (59, 62, 67)]
    return y


def _hz(midi): return 440 * 2 ** ((midi - 69) / 12)


def moods(total, rows, fade=.18):
    """rows = [(start, end, mood)] -> stereo, loudest 400 ms at about -20 dBFS; silence_drop is silence"""
    n = int(total * SR); out = np.zeros(n)
    for a, b, name in rows:
        i = int(a * SR); x = _phrase(name, min(total, b + fade) - a); f = min(len(x) // 2, int(fade * SR))
        if f: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        out[i:i + len(x)] += x[:n - i]
    w = int(.4 * SR); loud = max(np.sqrt((out[i:i + w] ** 2).mean()) for i in range(0, max(1, n - w), w)); out *= .1 / max(1e-9, loud)
    return np.stack([out, out], 1), dict(moods=[r[2] for r in rows])


if __name__ == '__main__':
    R = [(0, 1, 'hook_mystery'), (1, 2, 'reveal_wonder'), (2, 3, 'micro_creepy'), (3, 4, 'chaos_comedy'), (4, 5, 'silence_drop')]; y, _ = moods(5.0, R)
    top = lambda s: (lambda f: (f * np.arange(len(f))).sum() / f.sum())(np.abs(np.fft.rfft(y[int((s + .3) * SR):int((s + .7) * SR), 0])))
    assert len({round(float(top(i)) / 40) for i in range(4)}) == 4 and np.abs(y[int(4.3 * SR):]).max() == 0, [top(i) for i in range(4)]
    assert abs((25.0 - .04) / (240 / tempo(120, 25.0, .04)) % 1) < 1e-6 or abs((25.0 - .04) / (240 / tempo(120, 25.0, .04)) % 1 - 1) < 1e-6; g = gains(SR * 4, [(0, 2, 1), (2, 4, 5)], 3); assert g[SR] < .01 and g[3 * SR] > .9; assert gains(SR * 4, [(0, 4, 1)], 1).min() >= .55; print('score ok')
