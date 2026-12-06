import {GLTFLoader} from '/tmp/rk/animated-shorts-kit/code/node_modules/three-stdlib/loaders/GLTFLoader.js';
import fs from 'fs';
const A='/home/user/2dstick3d/stickworld/assets/forma/', out={};
const L=[['furniture__745ba2b0',0],['furniture__7342530f',0],['furniture__11a4f76e',0],['window__44797720',0],['door__506cc180',0],['lamp__0bed6bf6',0],['building__20e758de',2]];
const r=(a)=>Array.from(a,v=>Math.round(v*1000)/1000);
for(const [h,l] of L){ const b=fs.readFileSync(A+`${h}_lod${l}.glb`); await new Promise(res=>new GLTFLoader().parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'',g=>{ g.scene.updateMatrixWorld(true); const ms=[]; g.scene.traverse(n=>{ if(!n.isMesh)return; const geo=n.geometry.clone().applyMatrix4(n.matrixWorld); const c=n.material.color; ms.push({p:r(geo.attributes.position.array),n:r(geo.attributes.normal.array),i:Array.from(geo.index.array),c:c?'#'+c.getHexString():'#cccccc',em:n.material.emissive?'#'+n.material.emissive.getHexString():null}); }); out[h]=ms; res(); },e=>{console.log(h,e);res();})); }
fs.writeFileSync('/tmp/rk/animated-shorts-kit/code/src/videos/03_beanforma/formaData.ts','export type FM = {p: number[]; n: number[]; i: number[]; c: string; em: string | null};\nexport const FD: Record<string, FM[]> = '+JSON.stringify(out)+';\n');
console.log(Object.entries(out).map(([k,v])=>k+':'+v.length+' meshes').join(' '));
