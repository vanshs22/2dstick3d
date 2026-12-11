#!/bin/bash
# GPU probe for a rented Vast.ai box: finds which headless-chromium GL flag set uses the GPU and how fast it renders.
# Runs on the instance (onstart). Results are printed between ==PROBE== markers so they can be read from the instance log.
set -u
export DEBIAN_FRONTEND=noninteractive
echo "==PROBE== start $(date -u +%FT%TZ)"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader || echo "no nvidia-smi"
apt-get update -qq >/dev/null 2>&1
apt-get install -y -qq curl ca-certificates git ffmpeg python3 python3-pip xz-utils libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxrandr2 libgbm1 libpango-1.0-0 libcairo2 libasound2 libegl1 libvulkan1 libgl1 mesa-vulkan-drivers >/dev/null 2>&1
curl -fsSL https://deb.nodesource.com/setup_20.x | bash - >/dev/null 2>&1
apt-get install -y -qq nodejs >/dev/null 2>&1
mkdir -p /work/probe && cd /work/probe
npm init -y >/dev/null 2>&1
npm i three playwright >/dev/null 2>&1
npx playwright install chromium >/dev/null 2>&1
cp node_modules/three/build/three.module.js ./three.module.js
cat > index.html <<'E'
<!doctype html><canvas id=c width=720 height=1280></canvas>
<script type="module">
import * as T from './three.module.js';
const c=document.getElementById('c');const r=new T.WebGLRenderer({canvas:c,antialias:true,preserveDrawingBuffer:true});
const gl=r.getContext();const ext=gl.getExtension('WEBGL_debug_renderer_info');
const rend=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'?';
r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
const s=new T.Scene();const l=new T.DirectionalLight(0xffffff,2);l.position.set(5,8,5);l.castShadow=true;l.shadow.mapSize.set(4096,4096);s.add(l);s.add(new T.AmbientLight(0x404040));
const g=new T.SphereGeometry(.3,48,32);const m=new T.MeshStandardMaterial({color:0xaa8866,roughness:.5});
for(let i=0;i<400;i++){const o=new T.Mesh(g,m);o.position.set((i%20)-10,(i/20|0)*.1,((i*7)%20)-10);o.castShadow=o.receiveShadow=true;s.add(o)}
const f=new T.Mesh(new T.PlaneGeometry(40,40),m);f.rotation.x=-Math.PI/2;f.receiveShadow=true;s.add(f);
const cam=new T.PerspectiveCamera(40,720/1280,.1,100);cam.position.set(8,6,12);cam.lookAt(0,0,0);
r.render(s,cam);gl.finish();const t0=performance.now();
for(let i=0;i<10;i++){r.render(s,cam);gl.finish();const p=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,p)}
window.res={renderer:rend,ms_per_frame:(performance.now()-t0)/10};
</script>
E
cat > run.mjs <<'E'
import {chromium} from 'playwright';
import http from 'http';import fs from 'fs';
const srv=http.createServer((q,s)=>{const f='.'+(q.url==='/'?'/index.html':q.url.split('?')[0]);try{s.setHeader('content-type',f.endsWith('.js')||f.endsWith('.mjs')?'text/javascript':'text/html');s.end(fs.readFileSync(f))}catch{s.statusCode=404;s.end()}}).listen(8777);
const sets={
 swiftshader:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'],
 angle_gl:['--use-gl=angle','--use-angle=gl','--ignore-gpu-blocklist','--no-sandbox'],
 angle_egl:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist','--no-sandbox'],
 angle_vulkan:['--use-angle=vulkan','--enable-features=Vulkan','--ignore-gpu-blocklist','--no-sandbox'],
 egl:['--use-gl=egl','--ignore-gpu-blocklist','--no-sandbox']};
for(const [n,a] of Object.entries(sets)){
 try{const b=await chromium.launch({args:a});const p=await b.newPage({viewport:{width:720,height:1280}});
 await p.goto('http://localhost:8777/');await p.waitForFunction('window.res',null,{timeout:120000});
 const r=await p.evaluate('window.res');console.log('==PROBE== '+n+' '+JSON.stringify(r));await b.close()}
 catch(e){console.log('==PROBE== '+n+' FAIL '+String(e.message).split('\n')[0].slice(0,120))}}
srv.close();
E
node run.mjs
echo "==PROBE== done $(date -u +%FT%TZ)"
