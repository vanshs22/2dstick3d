// Place archetypes: what a real place of this kind contains, at real scale. A story starts from one and adds its specifics.
// Coordinates: x right, z away from the default camera (front of the set is z≈0, back wall/horizon at +z). Metres.
// items: { id (Poly Haven model) | prop (props3d builder) , at:[x,z] | on:'<id>' (+dx,dz) | against:'back'|'left'|'right' (+at) | wall:'back'+at:[x,y] | ceiling:[x,z], rot (rad) }
export const ARCHETYPES = {
  // a working kitchen: fitted base cabinets + worktop + tiled splashback along the back wall, stove set into the run, sink under the
  // window, wall cabinets, fridge, curtains, utensils, and cooking things ON the worktop/stove; a small table with two chairs.
  kitchen: { kind: 'interior', light: 'window', room: { w: 5.2, d: 4.2, h: 2.75, floor: { kind: 'tiles', base: '#c8b89a', seam: '#7a6a58' }, wall: { kind: 'plaster', base: '#f0e4c8' }, window: { wall: 'back', x: -0.9, w: 1.3, h: 1.0, sill: 1.15 } },
    items: [
      { prop: 'kitchenRun', against: 'back', at: [0], opts: { len: 4.2, gaps: [[3.3, 0.52]], sink: 1.2 } },   // spans x -2.1..2.1; sink at x -0.9 (under the window), stove gap at x 1.2
      { id: 'electric_stove', against: 'back', at: [1.2] },
      { prop: 'wallCabinets', wall: 'back', at: [-2.0 + 0.6, 1.85], opts: { len: 1.2, y: 0 } }, { prop: 'wallCabinets', wall: 'back', at: [1.95, 1.85], opts: { len: 0.6, y: 0 } },
      { prop: 'fridge', against: 'right', at: [3.2] },
      { prop: 'curtains', wall: 'back', at: [-0.9, 1.65], opts: { w: 1.3, h: 1.0 } },
      { prop: 'utensilRail', wall: 'back', at: [0.55, 1.55] },
      { id: 'pot_enamel_01', on: 'electric_stove', dx: -0.11, dz: 0.08 }, { id: 'brass_pan_01', on: 'electric_stove', dx: 0.12, dz: 0.1 },
      { id: 'vintage_electric_kettle', on: 'kitchenRun', dx: 0.35, dz: 0.05 }, { id: 'wooden_cutting_board', on: 'kitchenRun', dx: -1.75, dz: 0.08 },
      { id: 'yellow_onion', on: 'kitchenRun', dx: -1.8, dz: 0.1 }, { id: 'food_lime_01', on: 'kitchenRun', dx: -1.6, dz: 0.12 }, { id: 'wooden_bowl_01', on: 'kitchenRun', dx: -0.2, dz: 0.05 },
      { id: 'jug_01', on: 'kitchenRun', dx: 0.0, dz: -0.05 }, { id: 'ceramic_pot', on: 'kitchenRun', dx: 1.85, dz: -0.05 },
      { id: 'small_wooden_table_01', at: [-0.6, 0.9] },
      { id: 'dining_chair_02', beside: 'small_wooden_table_01', side: 'left' }, { id: 'dining_chair_02', beside: 'small_wooden_table_01', side: 'right' },
      { id: 'carved_wooden_plate', on: 'small_wooden_table_01', dx: 0.35 }, { id: 'hamburger_buns', on: 'small_wooden_table_01', dx: -0.1 }, { id: 'tea_set_01', on: 'small_wooden_table_01', dx: -0.4 },
      { id: 'hanging_industrial_lamp', ceiling: [-0.6, 0.9], height: 0.9 }, { id: 'wall_clock', wall: 'left', at: [1.5, 2.1] },
    ] },
  beach: { kind: 'exterior', ground: { kind: 'sand', base: '#e6cf9a' }, sea: { z: 9, color: '#2f8fb8' }, flat: [0, 4, 30],
    items: [
      { id: 'island_tree_01', at: [-5.5, 6] }, { id: 'island_tree_02', at: [4.8, 10.5], rot: 1, height: 6.5 }, { id: 'island_tree_01', at: [9, 7], rot: 2.2 },
      { id: 'coast_rocks_03', at: [6.5, 12] }, { id: 'sand_rocks_small_01', at: [-2.5, 5] }, { id: 'lambis_shell', at: [0.6, 1.6] },
      { id: 'lifebuoy', at: [-3.4, 3.2], rot: 0.4 }, { id: 'wooden_bucket_01', at: [1.4, 2.3] }, { id: 'ship_pinnace', at: [-30, 150], rot: 0.6, y: -1, height: 30 },   // a tall ship far out at sea, true size
    ] },
};
