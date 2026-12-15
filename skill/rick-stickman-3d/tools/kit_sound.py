#!/usr/bin/env python3
"""Music bed + SFX for a kit film, mixed under the UNTOUCHED voice (rules from the Drive cartoon-audio-short skill):
music = 14 % of the voice's gated RMS (-17 dB, the references sit 15-19 LU under the voice) as a sparse music-box bed over a quiet pad that never stops, SFX = 22 % with peaks capped at 0.7 x the voice peak, the plucks thin out before the twist and a sting hits,
one linear gain + peak limiter on the whole mix. Synthesised with numpy only.
  python3 tools/kit_sound.py voice.wav cues.json out.wav     cues.json = {"dur": s, "musicStop": s|null, "sfx": [{"t": s, "kind": "coin|thunk|scribble|whoosh|sting|ting|car"}]}"""
import json, os, sys, wave
import numpy as np
def rd(p):
    w = wave.open(p, 'rb'); n, ch, sr, sw = w.getnframes(), w.getnchannels(), w.getframerate(), w.getsampwidth(); a = np.frombuffer(w.readframes(n), dtype={1: np.uint8, 2: np.int16, 4: np.int32}[sw]).astype(np.float64)
    a = (a - 128) / 128 if sw == 1 else a / float(2 ** (8 * sw - 1)); return (a.reshape(-1, ch).mean(1) if ch > 1 else a), sr
def wr(p, a, sr):
    w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
def env(n, a=0.005, d=0.2, sr=24000):
    t = np.arange(n) / sr; return np.minimum(1, t / a) * np.exp(-t / d)
def tone(f, n, sr, k=1.0): t = np.arange(n) / sr; return np.sin(2 * np.pi * f * t * k)
def sfx(kind, sr, rng):
    if kind == 'coin': n = int(sr * 0.5); return (tone(2637, n, sr) + 0.6 * tone(3520, n, sr) + 0.3 * tone(5274, n, sr)) * env(n, 0.001, 0.12, sr) * 0.6
    if kind == 'ting': n = int(sr * 0.9); return (tone(1568, n, sr) + 0.5 * tone(2349, n, sr)) * env(n, 0.002, 0.3, sr) * 0.6
    if kind == 'thunk': n = int(sr * 0.35); t = np.arange(n) / sr; return (np.sin(2 * np.pi * (150 * np.exp(-t * 9) + 40) * t) * env(n, 0.002, 0.09, sr) + 0.3 * rng.standard_normal(n) * env(n, 0.001, 0.02, sr))
    if kind == 'scribble': n = int(sr * 0.12); x = rng.standard_normal(n); x = np.convolve(x, np.ones(6) / 6, 'same'); return x * env(n, 0.003, 0.05, sr) * 0.5
    if kind == 'whoosh': n = int(sr * 0.45); x = rng.standard_normal(n); k = np.hanning(n); return np.convolve(x, np.ones(40) / 40, 'same') * k * 1.6
    if kind == 'car': n = int(sr * 1.8); x = rng.standard_normal(n); return np.convolve(x, np.ones(120) / 120, 'same') * np.hanning(n) * 5
    if kind == 'sting': n = int(sr * 1.3); return (tone(65.4, n, sr) + 0.8 * tone(130.8, n, sr) + 0.5 * tone(196, n, sr) + 0.4 * tone(233, n, sr)) * env(n, 0.003, 0.5, sr) * 0.5
    return np.zeros(int(sr * 0.1))
def music(dur, sr, stop):
    """Sparse, tinkly bed (Master animated shorts section 10): music-box plucks on a pentatonic scale over a very quiet low pad, no beat and no kick.
    The pad never stops, so a pause between words is never silent (references: the pause floor sits 15-19 dB under the voice). Around `stop` (the twist) the plucks
    thin out to a third of their level instead of cutting dead."""
    n = int(dur * sr); t = np.arange(n) / sr; out = np.zeros(n); rng = np.random.default_rng(11)
    scale = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5]; pad = [(130.8, 0.5), (196.0, 0.35), (261.6, 0.25)]
    for f, a in pad: out += a * 0.2 * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * (0.85 + 0.15 * np.sin(2 * np.pi * t / 7.3 + f))
    out += 0.06 * np.convolve(rng.standard_normal(n), np.ones(24) / 24, 'same')   # room tone: the floor never reaches digital silence
    k, i = 0, 0.0
    while i < dur - 0.2:
        f = scale[(k * 2 + int(rng.integers(0, 3))) % len(scale)] * (0.5 if rng.random() < 0.18 else 1.0); seg = int(sr * 1.1); x = np.arange(seg) / sr
        note = (np.sin(2 * np.pi * f * x) + 0.45 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 9) + 0.2 * np.sin(2 * np.pi * f * 5.4 * x) * np.exp(-x * 16)) * np.exp(-x * 4.2) * np.minimum(1, x / 0.002)
        g = 0.33 if (stop is not None and i >= stop - 0.5) else 1.0
        o = int(i * sr); e = min(n, o + seg); out[o:e] += g * 0.5 * note[:e - o]
        i += float(rng.choice([0.34, 0.5, 0.68, 0.84])); k += 1
    return out
def gated_rms(a, sr): w = int(0.4 * sr); fr = [a[i:i + w] for i in range(0, len(a) - w, w // 2)]; r = np.array([np.sqrt(np.mean(f ** 2)) for f in fr]); g = r[r > r.max() * 0.1]; return float(np.sqrt(np.mean(g ** 2)))
if __name__ == '__main__':
    v, sr = rd(sys.argv[1]); cues = json.load(open(sys.argv[2])); rng = np.random.default_rng(7); n = len(v); dur = n / sr
    m = music(dur, sr, cues.get('musicStop')); s = np.zeros(n)
    for c in cues['sfx']:
        x = sfx(c['kind'], sr, rng); o = int(c['t'] * sr); e = min(n, o + len(x));
        if o < n: s[o:e] += x[:e - o]
    vr = gated_rms(v, sr); vp = np.abs(v).max()
    if np.abs(m).max() > 0: m *= float(os.environ.get('MUSIC_GAIN', '0.14')) * vr / max(1e-9, gated_rms(m, sr))
    if np.abs(s).max() > 0: s *= 0.15 * vr / max(1e-9, gated_rms(s[s != 0] if np.any(s != 0) else s, sr)); s = np.clip(s, -0.7 * vp, 0.7 * vp)
    mix = v + m + s; pk = np.abs(mix).max(); mix = mix * (0.95 / pk if pk > 0.95 else 1.0)
    wr(sys.argv[3], mix, sr); print(f'sound: voice rms {vr:.3f} peak {vp:.2f}; music {20*np.log10(max(1e-9, gated_rms(m, sr)) / vr):.1f} dB vs voice; sfx peak {np.abs(s).max():.2f} (cap {0.7*vp:.2f}); mix peak {np.abs(mix).max():.2f}')
