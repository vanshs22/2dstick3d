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


if __name__ == '__main__':
    assert abs((25.0 - .04) / (240 / tempo(120, 25.0, .04)) % 1) < 1e-6 or abs((25.0 - .04) / (240 / tempo(120, 25.0, .04)) % 1 - 1) < 1e-6; g = gains(SR * 4, [(0, 2, 1), (2, 4, 5)], 3); assert g[SR] < .01 and g[3 * SR] > .9; assert gains(SR * 4, [(0, 4, 1)], 1).min() >= .55; print('score ok')
