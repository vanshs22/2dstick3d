// Fixture for the DRESS gate: hand-made boxes + camera through the pure core (dressOf, judge). Run: tools/dresstest.sh
import assert from 'node:assert';
import * as THREE from 'three';
import {dressOf, judge, type DObj, type Subj} from '../../check_dress';
const B = (id: string, fam: string, structural: boolean, c: number[], s: number[]): DObj => ({id, fam, structural, box: new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(...c), new THREE.Vector3(...s))});
const room = [B('floor', 'planks', true, [0, -0.01, 0], [18, 0.02, 40]), B('back', 'plaster', true, [0, 3, -6], [18, 6, 0.1]), B('left', 'plaster', true, [-9, 3, 0], [0.1, 6, 40]),
  B('right', 'plaster', true, [9, 3, 0], [0.1, 6, 40]), B('ceiling', 'ceil', true, [0, 6, 0], [18, 0.1, 40])];
const dressing = [B('shelf', 'shelf', false, [-0.6, 1.8, -5.6], [1.1, 3.6, 0.5]), B('door', 'door', false, [0.8, 1.1, -5.9], [0.9, 2.2, 0.1]), B('window', 'window', false, [0, 3.4, -5.93], [1, 1, 0.05]),
  B('picture', 'pic', false, [0.9, 3.1, -5.95], [0.6, 0.5, 0.05]), B('desk', 'desk', false, [0.2, 0.7, -4.5], [2.2, 1.4, 0.8]), B('plant', 'plant', false, [-1, 0.5, -3.5], [0.4, 1, 0.4]),
  B('lamp', 'lamp', false, [1.1, 0.9, -3.5], [0.3, 1.8, 0.3]), B('mug', 'mug', false, [0.1, 1, -2.5], [0.2, 0.2, 0.2])];   // the mug is 0.4 from the camera
const cam = new THREE.PerspectiveCamera(60, 9 / 16, 0.05, 80); cam.position.set(0, 1.2, -2); cam.lookAt(0, 1.8, -6); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
// subject: a person standing at (0, 0.9, -5.2) seen from the camera at z -2 (3.2 away): the head box in NDC, the nearest third is the first 1.07 units
const subj: Subj = {rect: [-0.15, -0.05, 0.15, 0.45], dist: 3.2};
const S3 = (objs: DObj[], sj: Subj | null = subj) => [0, 1, 2].map(() => dressOf(objs, cam, sj ?? undefined));
const bare = judge(S3(room)), dressed = judge(S3([...room, ...dressing]));
console.log('bare   ', bare); console.log('dressed', dressed);
assert(bare.msgs.some((m) => /^0 distinct dressing objects visible, need 6/.test(m)), 'bare: (a) must fail');
assert(bare.msgs.some((m) => /% of the frame is plaster \(back/.test(m)), 'bare: (b) must fail and name the wall ids');
assert(!bare.fg, 'bare: no foreground object');
assert.deepStrictEqual(dressed.msgs, [], 'dressed must pass (a) and (b)');
assert(dressed.fg && dressed.fgId === 'mug', 'dressed: the mug is a foreground object');
// foreground rules: far = not in the nearest third; blocking = shows pixels inside the subject rect; ground cover never counts; the frame edge may cut it
const fg = (o: DObj) => judge(S3([...room, ...dressing.filter((d) => d.id !== 'mug'), o])).fg;
assert(!fg(B('farpot', 'pot', false, [0.1, 1, -4], [0.2, 0.2, 0.2])), 'beyond the nearest third: no foreground');
assert(!fg(B('blocker', 'pot', false, [0, 1.6, -3.2], [0.5, 0.5, 0.3])), 'in front of the head box: no foreground');
assert(!fg({...B('tuft', 'grass', false, [0.1, 1, -2.5], [0.2, 0.2, 0.2]), fgOk: false}), 'ground cover (Scatter): no foreground');
assert(fg(B('edgepot', 'pot', false, [0.3, 1.3, -2.6], [0.4, 0.8, 0.4])), 'an object cut by the frame edge still counts');
assert(!judge(S3([...room, ...dressing], null)).fg, 'no subject: no foreground');
// distinct = object ids: a second chair counts, a repeat of the same id does not
const chairs = [B('chair_a', 'chair', false, [-0.3, 1.5, -4], [0.4, 1, 0.4]), B('chair_b', 'chair', false, [0.3, 1.5, -4], [0.4, 1, 0.4])];
assert.strictEqual(dressOf([...room, ...chairs], cam, subj).distinct, 2, 'a second chair counts');
// close-up of one object skips (a) and (b)
const cu = new THREE.PerspectiveCamera(40, 9 / 16, 0.05, 80); cu.position.set(0.3, 0.9, 0.3); cu.lookAt(0.3, 0.9, -0.5); cu.updateProjectionMatrix(); cu.updateMatrixWorld(true);
assert.deepStrictEqual(judge([dressOf([...room, ...dressing], cu)]).msgs, [], 'close-up is skipped');
console.log('DRESSTEST PASS');
