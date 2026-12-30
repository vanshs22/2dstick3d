"""Draws an exported, baked film on a rented graphics card (Vast.ai) and brings the video back. Costs money: only with the owner's yes.
    python3 gpu.py <export dir> <out.mp4> [--shots a,b] [--n 24] [--w 540] [--h 960] [--fps 30] [--budget 0.20] [--max-min 60] [--card "RTX 3060"] [--dry]
The key is read from VAST_KEY_FILE (a curl config line: header = "Authorization: Bearer ..."). It stays here: the box gets the scenes and a one-time token.
The box is destroyed on every way out, and a second process destroys it at the time limit even when this one is killed."""
import argparse, json, os, secrets, signal, subprocess, sys, tarfile, time
API = 'https://console.vast.ai/api/v0'; HERE = os.path.dirname(os.path.abspath(__file__)); KEY = os.environ.get('VAST_KEY_FILE', ''); VIA = ['-p', '-x', os.environ['HTTPS_PROXY']] if os.environ.get('HTTPS_PROXY') else []; IMAGE = 'nvidia/cuda:12.4.1-base-ubuntu22.04'
BOX = r'''mkdir -p /in /out /w; exec > >(tee -a /out/log) 2>&1; T0=$(date +%s); say() { echo "== [$(( $(date +%s) - T0 ))s] $*"; }
export DEBIAN_FRONTEND=noninteractive; nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
(apt-get update -qq; apt-get install -y -qq --no-install-recommends curl ca-certificates xz-utils ffmpeg fonts-dejavu-core libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxrandr2 libxfixes3 libgbm1 libpango-1.0-0 libcairo2 libasound2 libegl1 libgl1 libgles2 libvulkan1) > /tmp/apt.log 2>&1 || { say "FAILED apt"; tail -3 /tmp/apt.log; }
curl -fsSL -m 200 https://nodejs.org/dist/v22.12.0/node-v22.12.0-linux-x64.tar.gz | tar xz -C /usr/local --strip-components=1; say "node $(node -v)"
cat > /w/srv.js <<'J'
const h=require('http'),f=require('fs');h.createServer((q,r)=>{const m=q.url.match(/^\/([^/]+)\/([A-Za-z0-9._-]+)$/);if(!m||m[1]!==process.env.TOKEN){r.statusCode=404;return r.end()}
if(q.method==='PUT'){const p='/in/'+m[2],w=f.createWriteStream(p+'.part');q.pipe(w);w.on('finish',()=>{if(f.statSync(p+'.part').size!=q.headers['content-length']){r.statusCode=400;return r.end('short')}f.renameSync(p+'.part',p);r.end('ok')});return}
const n='/out/'+m[2];if(!f.existsSync(n)){r.statusCode=404;return r.end()}r.setHeader('content-length',f.statSync(n).size);f.createReadStream(n).pipe(r)}).listen(8000)
J
node /w/srv.js & cd /w; npm init -y > /dev/null; npm i --silent --no-audit --no-fund three@0.187.0 playwright@1.63.0 && npx playwright install --only-shell chromium > /tmp/pw.log 2>&1 || say "FAILED npm or browser"; say "tools ready"
until [ -f /in/film.tar ]; do sleep 1; done; tar xf /in/film.tar -C /w; say "scenes here"; export NODE_PATH=/w/node_modules THREE_DIR=/w/node_modules/three; OK=
for g in gl-egl vulkan; do timeout 240 node film3d/render.mjs x --stills $PROBE --n 2 --gpu $g --out /tmp/p > /tmp/p.log 2>&1 && { OK=$g; break; }; say "no picture with $g: $(tail -n 3 /tmp/p.log | cut -c1-300 | tr '\n' ' ')"; done
[ -n "$OK" ] || { say "FAILED: the card does not draw for a browser here"; sleep 600; exit; }
say "drawing with $OK: $(grep -a '^GPU' /tmp/p.log)"; node film3d/render.mjs x --video /out/film.mp4 $RENDER --gpu $OK && say "FINISHED" || say "FAILED render"; sleep 900'''


def curl(*a, data=None, m=40):
    r = subprocess.run(['curl', '-s', '-m', str(m), '-K', KEY, *a] + (['-H', 'Content-Type: application/json', '-d', json.dumps(data)] if data is not None else []), capture_output=True, text=True).stdout
    try: return json.loads(r)
    except ValueError: return {}


def mine(): return {i['id']: i for i in curl(API + '/instances/').get('instances', [])}


def destroy(i):
    for _ in range(6):
        curl('-X', 'DELETE', f'{API}/instances/{i}/'); time.sleep(3)
        d = curl(API + '/instances/')
        if 'instances' in d and i not in [x['id'] for x in d['instances']]: print('destroyed', i, flush=True); return
    print(f'!!! instance {i} may still run: destroy it in the Vast console now', flush=True)


def pack(x, shots, out):
    """only what the chosen shots need"""
    M = json.load(open(x + '/manifest.json')); S = [s for s in M['shots'] if not shots or s['id'] in shots]; bad = set(shots or []) - {s['id'] for s in S}
    if bad: sys.exit('no such shots: ' + ', '.join(sorted(bad)))
    names = ['manifest.json'] + sorted({f"sky_{s['place']}.hdr" for s in S}) + sorted({f"set_{s['place']}.lm.hdr" for s in S if os.path.exists(f"{x}/set_{s['place']}.lm.hdr")}) + [f'{n}.lit.glb' for n in sorted({'set_' + s['place'] for s in S} | {s['id'] for s in S})] + [s['id'] + '.move.bin' for s in S if s.get('move')]; gone = [n for n in names if not os.path.exists(os.path.join(x, n))]
    if gone: sys.exit('not baked: ' + ', '.join(gone))
    with tarfile.open(out, 'w') as t:
        for n in names: t.add(os.path.join(x, n), 'x/' + n)
        if os.path.isdir(x + '/relief'): t.add(x + '/relief', 'x/relief')
        for n in ('render.mjs', 'film.js', 'index.html'): t.add(os.path.join(HERE, n), 'film3d/' + n)
    return S


def main():
    q = argparse.ArgumentParser(); q.add_argument('x'); q.add_argument('out'); q.add_argument('--shots', default=''); q.add_argument('--n', type=int, default=24); q.add_argument('--w', type=int, default=540); q.add_argument('--h', type=int, default=960); q.add_argument('--fps', type=int, default=30)
    q.add_argument('--budget', type=float, default=.20); q.add_argument('--max-min', type=int, default=60); q.add_argument('--card', default='RTX 3060'); q.add_argument('--dry', action='store_true'); a = q.parse_args(); tar = a.out + '.tar'
    S = pack(a.x, [s for s in a.shots.split(',') if s], tar); size = os.path.getsize(tar) / 1e9; print(len(S), 'shots,', round(sum(s['duration'] for s in S), 2), 's,', round(size, 2), 'GB to send', flush=True)
    if a.dry: return
    if not os.path.exists(KEY): sys.exit('VAST_KEY_FILE is not set')
    Q = dict(gpu_name=dict(eq=a.card), num_gpus=dict(eq=1), rentable=dict(eq=True), verified=dict(eq=True), reliability2=dict(gt=.985), inet_down=dict(gt=300), inet_up=dict(gt=100), disk_space=dict(gt=25), cpu_cores_effective=dict(gte=6), cpu_ram=dict(gt=12000), direct_port_count=dict(gt=2), type='on-demand', order=[['dph_total', 'asc']], limit=40)
    O = [o for o in curl(API + '/bundles/', data=Q, m=60).get('offers', []) if o['dph_total'] <= .15]; O.sort(key=lambda o: (o.get('geolocation', '')[-2:] not in ('US', 'CA'), o['dph_total']))
    if not O: sys.exit('no fitting offer: nothing rented')
    iid = None; signal.signal(signal.SIGTERM, lambda *_: sys.exit('stopped')); signal.signal(signal.SIGHUP, lambda *_: sys.exit('stopped'))
    for o in O[:3]:
        rate = o['dph_total'] + o.get('storage_cost', 0) * 25 / 730; net = 2.5 * (o.get('inet_down_cost') or 0) + (size + .2) * (o.get('inet_down_cost') or 0); mins = min(a.max_min, int((a.budget - net) / rate * 60)); tok = secrets.token_hex(12); t0 = time.time(); wd = None
        env = {'TOKEN': tok, 'PROBE': S[0]['id'], 'RENDER': f"--n {a.n} --w {a.w} --h {a.h} --fps {a.fps}" + (f' --shots {a.shots}' if a.shots else ''), 'NVIDIA_DRIVER_CAPABILITIES': 'all', '-p 8000:8000': '1'}
        try:
            iid = curl('-X', 'PUT', f"{API}/asks/{o['id']}/", data=dict(client_id='me', image=IMAGE, disk=25, runtype='args', args=['bash', '-c', BOX], env=env), m=60).get('new_contract')
            if not iid: print('offer gone, next', flush=True); continue
            wd = subprocess.Popen(['bash', '-c', f'sleep {mins * 60 + 60}; for i in 1 2 3; do curl -s -m 30 -K "$1" -X DELETE {API}/instances/{iid}/; sleep 5; done', '_', KEY], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"rented {iid}: {o['gpu_name']} {o.get('geolocation')} {rate:.3f} USD/h, stops after {mins} min at the latest", flush=True); url = None; sent = False; seen = 0; done = None
            while time.time() - t0 < mins * 60:
                time.sleep(8); el = time.time() - t0
                if not url:
                    i = mine().get(iid, {}); pt = ((i.get('ports') or {}).get('8000/tcp') or [{}])[0].get('HostPort')
                    if i.get('actual_status') == 'running' and pt: url = f"http://{i['public_ipaddr'].strip()}:{pt}/{tok}/"; print(f'[{el:.0f}s] box runs', flush=True)
                    elif el > 420: print('box did not start in 7 min:', i.get('actual_status'), str(i.get('status_msg'))[:120], flush=True); break
                    continue
                L = subprocess.run(['curl', *VIA, '-sf', '-m', '20', url + 'log'], capture_output=True, text=True, errors='replace').stdout.splitlines()
                for l in L[seen:]: print(f'[{el:.0f}s] box:', l[:260], flush=True)
                seen = max(seen, len(L))
                if not L and el > 420: print('no answer from the box', flush=True); break
                if L and not sent:
                    r = subprocess.run(['curl', *VIA, '-s', '-m', '900', '-T', tar, '-H', 'Expect:', url + 'film.tar'], capture_output=True, text=True); sent = r.stdout == 'ok'; print(f'[{time.time() - t0:.0f}s] sent' if sent else f'sending failed: {r.returncode} {r.stdout[:200]}', flush=True)
                if any('FAILED' in l for l in L): done = False; break
                if any('FINISHED' in l for l in L): done = subprocess.run(['curl', *VIA, '-sf', '-m', '600', '-o', a.out, url + 'film.mp4']).returncode == 0; break
            print('time', round((time.time() - t0) / 60, 1), 'min, about', round(net + rate * (time.time() - t0) / 3600, 3), 'USD', flush=True)
        finally:
            if iid: destroy(iid); iid = None
            if wd: os.killpg(wd.pid, signal.SIGTERM)
        if done: os.remove(tar); print('video', a.out, os.path.getsize(a.out), 'bytes'); return
        if done is None and seen: break
    sys.exit('no video')


if __name__ == '__main__': main()
