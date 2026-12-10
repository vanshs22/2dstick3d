#!/usr/bin/env python3
"""Average the 4 sub-frame renders of a shot into one motion-blurred picture, in LINEAR light.   REALISM_PLAN 1.9, render.sh MB=1

usage: motion_blur.py --png   out.png s0.png s1.png s2.png s3.png      (stills, e.g. tools/looktest.sh <video> <dir> <frame> base@0 base@1 base@2 base@3)
       motion_blur.py --video out.mp4 s0.mp4 s1.mp4 s2.mp4 s3.mp4      (render.sh: the 4 passes of one chunk, frame for frame; h264 crf 16 out)
       motion_blur.py --selftest
Sub-frame k is the frame rendered at time f + (k - 1.5) / 4 frames (composition prop `subframe`), so the 4 samples cover a 180 degree shutter.
Averaging happens on the decoded sRGB values converted to linear light (what a real shutter integrates), then re-encoded. Deterministic: no randomness.
Captions, cards and the film grain are identical in the 4 passes (the engine keeps them on the unshifted frame), so the average leaves them as they are.
"""
import subprocess, sys
import numpy as np

_T = np.arange(256, dtype=np.float32) / 255
DEC = np.where(_T <= 0.04045, _T / 12.92, ((_T + 0.055) / 1.055) ** 2.4).astype(np.float32)   # sRGB -> linear, 8 bit table


def enc(x):   # linear float -> sRGB uint8
    x = np.clip(x, 0, 1); return np.rint(np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - 0.055) * 255).astype(np.uint8)


def average(frames):
    acc = np.zeros(frames[0].shape, np.float32)
    for f in frames: acc += DEC[f]
    return enc(acc / len(frames))


def run_png(out, ins):
    from PIL import Image
    ims = [np.asarray(Image.open(p).convert('RGB')) for p in ins]
    assert len({i.shape for i in ims}) == 1, 'sub-frame stills differ in size'
    Image.fromarray(average(ims)).save(out)


def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'csv=p=0', p], capture_output=True, text=True, check=True).stdout.strip().split(',')
    return int(r[0]), int(r[1]), r[2]


def run_video(out, ins):
    w, h, fps = probe(ins[0]); n = w * h * 3
    assert all(probe(p) == (w, h, fps) for p in ins), 'sub-frame videos differ in size or fps'
    dec = [subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE) for p in ins]
    encp = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', fps, '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    k = 0
    while True:
        bufs = [d.stdout.read(n) for d in dec]
        if all(len(b) == 0 for b in bufs): break
        assert all(len(b) == n for b in bufs), f'sub-frame videos have different frame counts (frame {k})'
        encp.stdin.write(average([np.frombuffer(b, np.uint8).reshape(h, w, 3) for b in bufs]).tobytes()); k += 1
    encp.stdin.close()
    if encp.wait() != 0 or any(d.wait() != 0 for d in dec): sys.exit('motion_blur: ffmpeg failed')
    print(f'motion_blur: {k} frames -> {out}')


def selftest():
    # a white 16 px square moves 4 px per sub-frame on a mid-grey background: background must not change, the path must smear, linear energy must be kept
    fr = []
    for k in range(4):
        a = np.full((16, 44, 3), 118, np.uint8); a[4:12, 8 + 4 * k:24 + 4 * k] = 255; fr.append(a)
    m = average(fr)
    assert (m[:, 0:6] == 118).all() and (m[:, 38:] == 118).all(), 'static background changed'
    assert 118 < m[8, 10, 0] < 255 and 118 < m[8, 34, 0] < 255 and m[8, 22, 0] == 255, 'moving square did not smear'
    assert abs(float(DEC[m].mean()) - float(np.mean([DEC[f].mean() for f in fr]))) < 2e-3, 'linear energy not conserved'
    assert m[8, 10, 0] > 118 + 0.25 * (255 - 118) * 0.5, 'not averaged in linear light (a gamma-space mean would be darker)'
    print('motion_blur selftest ok')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--selftest']: selftest()
    elif a[:1] == ['--png'] and len(a) == 6: run_png(a[1], a[2:])
    elif a[:1] == ['--video'] and len(a) == 6: run_video(a[1], a[2:])
    else: sys.exit(__doc__)
