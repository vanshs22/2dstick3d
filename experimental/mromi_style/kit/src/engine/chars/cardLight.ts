// CARD LIGHT: lets the drawn character cards take the scene's light instead of being unlit stickers.
// A card is a flat MeshBasic sticker in the base rig; it ignored the sun, the sky, the ground and every shadow, so it read as pasted on.
// Here every card uses a patched MeshLambertMaterial (only so three.js binds the sun's shadow map; the shading is ours):
//  - sun shadow map lookup (trees, buildings, props throw their shadow over the character); the point is moved SELF_PUSH m toward
//    the sun first, so the invisible ShadowProxy bodies in rig.tsx never shadow their own card
//  - shade colour = the scene's sky and ground colours (ground bounce at the feet fading to sky light at the head), lit colour = the key
//  - heads: a soft ball form, darker on the side away from the sun and under the chin (the drawn face stays paper white in the light)
//  - fog, grade and tone mapping run after, as for the set
// Everything is a pure function of the frame (setCardLight is called once per frame before the cards render).
import * as THREE from 'three';
import {PREM} from '../look/premium';
import type {SceneKind} from '../look/scene';

export const CARD_U = {
  cSky: {value: new THREE.Vector3(0.64, 0.8, 1)}, cGround: {value: new THREE.Vector3(1, 0.9, 0.7)}, cKey: {value: new THREE.Vector3(1, 0.97, 0.9)},
  cShadeK: {value: 0.66},     // brightness of a card in shade (1 = same as in the sun)
  cLitW: {value: 1},          // 1 = sun shadow map decides; 0 = interior (no sun): a constant mix of shade and lit
  cInt: {value: 0.8},         // interior: how lit the card is (0 = shade, 1 = lit)
  cBounce: {value: 0.2},      // ground-colour bounce on the lit side near the floor
  cBall: {value: 0.62},       // head ball form strength
  cSelf: {value: 0.4},        // shadow lookup is moved this far toward the sun (m)
  cRimC: {value: new THREE.Vector3(1, 1, 1)}, cRimK: {value: 0.0},
};
const _c = new THREE.Color();
const norm = (hex: string, v: THREE.Vector3) => { _c.set(hex); const m = Math.max(_c.r, _c.g, _c.b, 1e-4); v.set(_c.r / m, _c.g / m, _c.b / m); };
/** per frame: the scene kind's colours (null = no scene kind: neutral white light) */
export function setCardLight(S: SceneKind | null) {
  if (!S) { CARD_U.cSky.value.set(1, 1, 1); CARD_U.cGround.value.set(1, 1, 1); CARD_U.cKey.value.set(1, 1, 1); CARD_U.cLitW.value = 0; CARD_U.cInt.value = 1; CARD_U.cShadeK.value = 1; return; }
  norm(S.sky, CARD_U.cSky.value); norm(S.ground, CARD_U.cGround.value); norm(S.key, CARD_U.cKey.value);
  const night = S.keyI < 0.5;
  CARD_U.cLitW.value = S.interior ? 0 : 1;
  CARD_U.cShadeK.value = S.interior ? 0.74 : night ? 0.7 : 0.66;
  CARD_U.cInt.value = S.interior ? 0.78 : 1;
  CARD_U.cRimC.value.set(...(_c.set(S.rim).toArray() as [number, number, number])); CARD_U.cRimK.value = Math.min(0.5, 0.25 * S.rimI);
}

const VERT_PARS = /* glsl */`
uniform vec3 premSunDir;
uniform float cSelf;
varying vec3 vFL;
varying float vCWY;
varying vec4 vCSh;
`;
const VERT_MAIN = /* glsl */`
  {
    vec3 cwp = (modelMatrix * vec4(transformed, 1.0)).xyz;
    vCWY = cwp.y;
    #if NUM_DIR_LIGHT_SHADOWS > 0
      vCSh = directionalShadowMatrix[ 0 ] * vec4(cwp + normalize(premSunDir) * cSelf, 1.0);
    #else
      vCSh = vec4(0.0);
    #endif
    vec3 cLw = normalize(premSunDir);
    vec3 cX = normalize(modelMatrix[0].xyz), cY = normalize(modelMatrix[1].xyz), cZ = normalize(cross(modelMatrix[0].xyz, modelMatrix[1].xyz));
    if (dot(cZ, normalize(modelMatrix[2].xyz)) < 0.0) cZ = -cZ;
    vFL = vec3(dot(cLw, cX), dot(cLw, cY), dot(cLw, cZ));
  }
`;
const FRAG_PARS = /* glsl */`
uniform vec3 cSky, cGround, cKey, cRimC;
uniform float cShadeK, cLitW, cInt, cBounce, cBall, cRimK;
uniform vec4 cHead, cHeadR;
varying vec3 vFL;
varying float vCWY;
varying vec4 vCSh;
`;
const FRAG_MAIN = /* glsl */`
  {
    float cVis = 1.0;
    #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
      DirectionalLightShadow cds = directionalLightShadows[ 0 ];
      cVis = getShadow( directionalShadowMap[ 0 ], cds.shadowMapSize, cds.shadowIntensity, cds.shadowBias, cds.shadowRadius, vCSh );
    #endif
    float cH = smoothstep(0.0, 1.6, vCWY);
    vec3 cAmb = mix(cGround, cSky, cH);
    vec3 cShade = cAmb * cShadeK;
    vec3 cLit = 1.14 * cKey * mix(vec3(1.0), cGround, cBounce * (1.0 - cH));
    float cK = mix(cInt, cVis, cLitW);
    if (cHeadR.z > 0.5) {
      // head: soft ball form from the texture's head-centred coordinates; sun side stays paper white
      vec2 fcm = vec2(vMapUv.x * cHead.x - cHead.z, (1.0 - vMapUv.y) * cHead.y - cHead.w);
      vec2 fhu = vec2(fcm.x / cHeadR.x, -fcm.y / cHeadR.y);
      vec3 fL = normalize(vec3(vFL.xy, max(vFL.z, 0.45)));
      float r2 = dot(fhu, fhu);
      vec3 fn = r2 < 1.0 ? vec3(fhu, sqrt(1.0 - r2)) : normalize(vec3(fhu, 0.0));
      float side = smoothstep(-0.7, 0.5, dot(fn, fL));
      float form = 1.0 - smoothstep(0.1, 0.95, length(fhu - fL.xy * 0.2 - vec2(0.0, 0.1)));
      float chin = smoothstep(-1.0, -0.05, fn.y);
      float ball = clamp(side * 0.55 + form * 0.45, 0.0, 1.0) * mix(0.55, 1.0, chin);
      cK = cK * mix(1.0, 0.4 + 0.6 * ball, cBall);
    }
    vec3 cCol = mix(cShade, cLit, cK);
    cCol += cRimC * cRimK * smoothstep(0.35, 1.0, 1.0 - vFL.z) * 0.0;
    outgoingLight = diffuseColor.rgb * cCol;
  }
`;

/** card material: same inputs as the old MeshBasicMaterial (map, alpha test, double side, toneMapped). head = head-centre dims (m) for the ball form */
export function cardMaterial(map: THREE.Texture, toneMapped: boolean, head?: {w: number; h: number; ax: number; ay: number; rx: number; ry: number}): THREE.MeshLambertMaterial {
  const m = new THREE.MeshLambertMaterial({map, alphaTest: 0.5, alphaToCoverage: true, side: THREE.DoubleSide, toneMapped});
  const own = {cHead: {value: new THREE.Vector4(head?.w ?? 0, head?.h ?? 0, head?.ax ?? 0, head?.ay ?? 0)}, cHeadR: {value: new THREE.Vector4(head?.rx ?? 1, head?.ry ?? 1, head ? 1 : 0, 0)}};
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, own, CARD_U, {premSunDir: PREM.premSunDir});
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + VERT_PARS).replace('#include <project_vertex>', '#include <project_vertex>\n' + VERT_MAIN);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + FRAG_PARS).replace('#include <opaque_fragment>', FRAG_MAIN + '\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => 'cardLight1';
  return m;
}
