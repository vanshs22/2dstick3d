// t2: shot 'a' of films/test_porch.json on the porch_night set, staged to match Grave Bell ~20.5 s
import { build as porch } from '../sets/porch_night.js';
import { resolve } from '../web/blocking.js';
export async function build(ctx) {
  const { camera, dof, ink, bloom, grade, caption, placeCast, stage } = ctx;
  porch(ctx);
  const film = await (await fetch('/films/test_porch.json')).json();
  camera.fov = 50; camera.position.set(0.05, 1.3, -1.25); camera.lookAt(0.25, 0.75, 5); camera.rotation.z += 0.01;
  const cast = placeCast(resolve(film, 0));
  stage(cast.man, -0.52, 0.36); stage(cast.wife, 0.3, 0.33); stage(cast.kid, 0.02, 0.12);   // match the reference framing
  dof.focus.value = 3.1; dof.range.value = 0.9; dof.maxR.value = 6;
  ink.width.value = 2.0; ink.strength.value = 1.0; ctx.scene.environmentIntensity = 0.15; bloom.strength = 0.7; bloom.threshold = 1.0;
  grade.sat.value = 1.22; grade.gain.value.set(1.02, 1.0, 1.04);
  caption(film.shots[0].words.split(' ').slice(0, 2).join(' ').replace(',', ''));
}
