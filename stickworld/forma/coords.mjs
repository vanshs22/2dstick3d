// COORDINATE + UNIT CONTRACT between Forma and three.js (single source of truth; web/formaAssets.js mirrors it).
//  unit:  1.0 = 1 metre in both (Forma default unit is metres; generators never call units()).
//  axes:  Forma Z-up right-handed  ->  glTF/three Y-up:  (x, y, z)_forma -> (x, z, -y)_three   (done by Forma's GLB exporter)
//  front: assets are authored with their front/length axis on Forma +y = three -z. Loader wraps each asset in a node rotated by PI so the front faces three +z (our harbour scenes look along +z).
//  pivot: assets are authored with origin at plan-centre (x=0, y=0 unless a generator documents otherwise) and z=0 at the ground contact level (waterline for ships/piers).
export const formaToThree = ([x, y, z]) => [x, z, -y];
export const frontYawFix = Math.PI;   // wrapper rotation.y so that Forma +y (front) = three +z
// bbox in forma frame {min:[x,y,z], max:[x,y,z]} -> bbox in the loader's wrapper frame (what scenes see: y up, front = +z, no extra yaw)
export const bboxToScene = (b) => { const p = [[b.min[0], b.min[1], b.min[2]], [b.max[0], b.max[1], b.max[2]]].map(([x, y, z]) => [-x, z, y]); /* three(x,z,-y) then yaw PI: (x,y,z)->(-x,y,-z) => (-x, z, y) */
  return { min: [Math.min(p[0][0], p[1][0]), Math.min(p[0][1], p[1][1]), Math.min(p[0][2], p[1][2])], max: [Math.max(p[0][0], p[1][0]), Math.max(p[0][1], p[1][1]), Math.max(p[0][2], p[1][2])] }; };
