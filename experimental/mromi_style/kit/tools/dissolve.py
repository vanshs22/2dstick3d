# DISSOLVE_FRAMES-frame dissolves (default 6, the references' length) at cuts, as a pass on the encoded picture: from the cut frame n, frames n..n+N-1 blend the last frame of the
# outgoing shot (n-1, held) into the incoming shot at 1/(N+1) .. N/(N+1). One render of the scene per frame (no second WebGL canvas).
# shortcut: the outgoing shot is held, not running; fine for 6 frames (0.2 s), a long dissolve would need both shots rendered.
# usage: python3 tools/dissolve.py in.mp4 out.mp4 t1 [t2 ...]   (cut times in seconds; 30 fps)
import subprocess, sys, json, numpy as np
import os; NF = int(os.environ.get('DISSOLVE_FRAMES', '6'))
src, dst, cuts = sys.argv[1], sys.argv[2], sorted(round(float(t) * 30) for t in sys.argv[3:])
p = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', src], capture_output=True, text=True, check=True).stdout)['streams'][0]
W, H = p['width'], p['height']; N = W * H * 3
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
i, prev, held, done = 0, None, None, 0
while True:
    b = dec.stdout.read(N)
    if len(b) < N: break
    fr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    k = next((i - c for c in cuts if 0 <= i - c < NF), None)
    if k == 0: held = prev
    if k is not None and held is not None:
        a = (k + 1) / (NF + 1); out = (held.astype(np.float32) * (1 - a) + fr.astype(np.float32) * a + 0.5).astype(np.uint8); done += 1
    else: out = fr
    enc.stdin.write(out.tobytes()); prev = fr; i += 1
enc.stdin.close(); enc.wait(); dec.wait()
print(f'dissolve: {len(cuts)} cuts, {done} blended frames, {i} frames')
