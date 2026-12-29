// physics.mjs: rigid bodies of a shot, moved by Jolt (github.com/jrouwe/JoltPhysics, MIT, npm jolt-physics), one row a frame. Z is up, as in Blender.
//   node physics.mjs < spec.json > rows.json
// spec {fps, frames, scale, floor, statics: [{at:[x,y,z], half:[x,y,z]}], bodies: [{at, half, quat:[x,y,z,w], vel, spin, start: seconds (it holds still till then), bounce, friction}]}
// out: for each body, for each frame, [x, y, z, qx, qy, qz, qw]. Fixed steps of 1/60 s and one thread: the same spec gives the same rows.
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), kit = process.env.KIT_DIR || path.join(here, '../../../experimental/mromi_style/kit');
const init = (await import(pathToFileURL(path.join(kit, 'node_modules/jolt-physics/dist/jolt-physics.wasm-compat.js')))).default;

export async function simulate(spec) {
  const J = await init(), S = spec.scale ?? 10, fps = spec.fps ?? 30, STILL = 0, MOVING = 1;
  const pairs = new J.ObjectLayerPairFilterTable(2); pairs.EnableCollision(STILL, MOVING); pairs.EnableCollision(MOVING, MOVING);
  const layers = new J.BroadPhaseLayerInterfaceTable(2, 2); layers.MapObjectToBroadPhaseLayer(STILL, new J.BroadPhaseLayer(0)); layers.MapObjectToBroadPhaseLayer(MOVING, new J.BroadPhaseLayer(1));
  const cfg = new J.JoltSettings(); cfg.mObjectLayerPairFilter = pairs; cfg.mBroadPhaseLayerInterface = layers; cfg.mObjectVsBroadPhaseLayerFilter = new J.ObjectVsBroadPhaseLayerFilterTable(layers, 2, pairs, 2);
  const jolt = new J.JoltInterface(cfg), world = jolt.GetPhysicsSystem(), bi = world.GetBodyInterface(); world.SetGravity(new J.Vec3(0, 0, -9.81 * S));   // small things are simulated S times as big: Jolt is tuned for sizes over 10 cm
  const add = (half, at, quat, type, layer, q = {}) => {
    const h = half.map((x) => Math.max(1e-3, x) * S), shape = new J.BoxShape(new J.Vec3(...h), Math.min(.05, Math.min(...h) * .5), null);
    const c = new J.BodyCreationSettings(shape, new J.RVec3(...at.map((x) => x * S)), new J.Quat(...quat), type, layer); c.mRestitution = q.bounce ?? .25; c.mFriction = q.friction ?? .6;
    const body = bi.CreateBody(c); bi.AddBody(body.GetID(), J.EActivation_Activate); return body;
  };
  add([50, 50, .5], [0, 0, (spec.floor ?? 0) - .5], [0, 0, 0, 1], J.EMotionType_Static, STILL);
  for (const s of spec.statics ?? []) add(s.half, s.at, [0, 0, 0, 1], J.EMotionType_Static, STILL);
  const B = spec.bodies.map((b) => ({b, body: null, rows: []}));
  const still = (b) => [...b.at, ...(b.quat ?? [0, 0, 0, 1])];
  for (let f = 0; f < spec.frames; f++) {
    const t = f / fps;
    for (const q of B) if (!q.body && t >= (q.b.start ?? 0)) {
      q.body = add(q.b.half, q.b.at, q.b.quat ?? [0, 0, 0, 1], J.EMotionType_Dynamic, MOVING, q.b);
      bi.SetLinearVelocity(q.body.GetID(), new J.Vec3(...(q.b.vel ?? [0, 0, 0]).map((x) => x * S))); bi.SetAngularVelocity(q.body.GetID(), new J.Vec3(...(q.b.spin ?? [0, 0, 0])));
    }
    for (const q of B) {
      if (!q.body) { q.rows.push(still(q.b)); continue; }
      const p = q.body.GetPosition(), r = q.body.GetRotation();
      q.rows.push([p.GetX() / S, p.GetY() / S, p.GetZ() / S, r.GetX(), r.GetY(), r.GetZ(), r.GetW()].map((x) => Math.round(x * 1e5) / 1e5));
    }
    for (let k = 0; k < 2; k++) jolt.Step(1 / 60, 1);
  }
  return B.map((q) => q.rows);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  let text = ''; for await (const c of process.stdin) text += c;
  process.stdout.write(JSON.stringify(await simulate(JSON.parse(text))));
}
