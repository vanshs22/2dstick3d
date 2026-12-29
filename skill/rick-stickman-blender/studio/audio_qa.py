"""audio_qa: listens with numbers, since nobody here has ears.
    python studio/audio_qa.py <film dir> <sound dir> <words.json> <film.mp4 | mix.wav> <words.ass>      prints the figures, writes audio_qa.json, exit 1 when one is out
A .wav in place of the film checks the sound alone, before any picture is rendered."""
import json, re, subprocess, sys, wave
import numpy as np


def load(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).mean(1) / 32768, w.getframerate()


def db(x): return float(20 * np.log10(max(1e-6, np.sqrt(np.mean(np.square(x))) if len(x) else 0)))


def cut(a, t0, t1): x, sr = a; return x[int(t0 * sr):int(t1 * sr)]


def centre(x, sr):
    f = np.abs(np.fft.rfft(x)); return float((f * np.fft.rfftfreq(len(x), 1 / sr)).sum() / max(1e-9, f.sum()))


def ff(mp4, *a): return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4, *a, '-f', 'null', '-'], capture_output=True, text=True).stderr


def check(film, snd, words, mp4, ass):
    Q = json.load(open(film + '/audio.json'))['music']; W = [x for r in json.load(open(words)) for x in r['words']]; R = {}; bad = []
    def want(name, value, ok): R[name] = value; ok or bad.append(name)
    L = ff(mp4, '-af', 'ebur128=peak=true', '-vn'); tail = L[L.rfind('Summary:'):]
    lufs = float(re.search(r'I:\s+(-?[\d.]+) LUFS', tail).group(1)); peak = float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', tail).group(1))
    want('lufs', lufs, -15 <= lufs <= -13); want('true_peak_dbtp', peak, peak <= -1.0)   # the mix is made at -1.5; coding to AAC adds a little
    wpm = round(60 * len(W) / (W[-1][2] - W[0][1])); want('words_per_minute', wpm, 170 <= wpm <= 205)   # the story gate's range: the voice at its own speed
    want('voice_starts_s', W[0][1], W[0][1] <= .12)
    vo, mu = load(snd + '/voice.wav'), load(snd + '/music.wav')
    said = [db(cut(vo, a, b)) - db(cut(mu, a, b)) for _, a, b in W if db(cut(mu, a, b)) > -90]
    duck = round(float(np.median(said)), 1); want('voice_over_music_db', duck, duck >= 14)
    for stop in [Q['stop']] if Q.get('stop') else [a for a, _, m in Q['rows'] if m == 'silence_drop']:
        drop = round(db(cut(mu, stop - .5, stop - .05)) - db(cut(mu, stop + .25, stop + .6)), 1); want(f'silence_drop_db_at_{stop:.1f}', drop, drop >= 18)
    C = [(m, round(centre(cut(mu, a + .2, b - .2), mu[1]))) for a, b, m in Q['rows'] if m != 'silence_drop' and b - a > .6]
    steps = [round(max(a, b) / max(1, min(a, b)), 2) for (p, a), (q, b) in zip(C, C[1:]) if p != q]; want('mood_pitch_steps', steps, all(s >= 1.2 for s in steps))
    said_ = re.sub(r'\{[^}]*\}', '', ' '.join(l.split(',', 4)[4] for l in open(ass).read().splitlines() if l.startswith('Dialogue')))
    norm = lambda s: re.findall(r"[a-z0-9']+", s.lower()); miss = len(norm(' '.join(w for w, _, _ in W))) - len(norm(said_)); want('caption_words_missing', miss, miss == 0)
    if not mp4.endswith('.wav'): V = ff(mp4, '-vf', 'freezedetect=n=0.001:d=0.4,blackdetect=d=0.05', '-an'); want('frozen_spans', V.count('freeze_start'), 'freeze_start' not in V); want('black_frames', V.count('black_start'), 'black_start' not in V)
    return R, bad


if __name__ == '__main__':
    R, bad = check(*sys.argv[1:6]); json.dump(dict(R, faults=bad), open(sys.argv[2] + '/audio_qa.json', 'w'), indent=1)
    for k, v in R.items(): print(('FAULT ' if k in bad else '      ') + k, v)
    print('audio:', len(bad), 'faults'); sys.exit(bool(bad))
