// Place archetypes: what a real place of this kind contains, at real scale. A story starts from one and adds its specifics.
// Coordinates: x right, z away from the default camera (front of the set is z≈0, back wall/horizon at +z). Metres.
// items: { id (Poly Haven model) | prop (props3d builder) , at:[x,z] | on:'<id>' (+dx,dz) | against:'back'|'left'|'right' (+at) | wall:'back'+at:[x,y] | ceiling:[x,z], rot (rad) }
export const ARCHETYPES = {
  kitchen: { kind: 'interior', light: 'window', room: { w: 5.2, d: 4.2, h: 2.75, floor: { kind: 'planks', base: '#a87a52', seam: '#4a3020', n: 8 }, wall: { kind: 'plaster', base: '#e9dcc0' }, wainscot: '#7a9a8a', window: { wall: 'back', x: -0.6, w: 1.4, h: 1.2, sill: 1.0 } },
    items: [
      { id: 'electric_stove', against: 'back', at: [1.5] }, { id: 'pot_enamel_01', on: 'electric_stove', dx: -0.15 },
      { id: 'Shelf_01', against: 'left', at: [1.6], rot: Math.PI / 2 },
      { id: 'small_wooden_table_01', at: [0, 1.2] }, { id: 'dining_chair_02', beside: 'small_wooden_table_01', side: 'left' }, { id: 'dining_chair_02', beside: 'small_wooden_table_01', side: 'right', dz: 0.15 },
      { id: 'wooden_cutting_board', on: 'small_wooden_table_01', dx: -0.25 }, { id: 'yellow_onion', on: 'small_wooden_table_01', dx: -0.2, dz: 0.05 }, { id: 'jug_01', on: 'small_wooden_table_01', dx: 0.25 }, { id: 'food_apple_01', on: 'small_wooden_table_01', dx: 0.45, dz: -0.1 },
      { id: 'wall_clock', wall: 'back', at: [0.6, 2.05] }, { id: 'hanging_industrial_lamp', ceiling: [0, 2.2], height: 0.9 }, { id: 'wicker_basket_01', at: [-2.0, 0.6] },
    ] },
  beach: { kind: 'exterior', ground: { kind: 'sand', base: '#e6cf9a' }, sea: { z: 9, color: '#2f8fb8' }, flat: [0, 4, 30],
    items: [
      { id: 'island_tree_01', at: [-5.5, 6] }, { id: 'island_tree_02', at: [4.8, 10.5], rot: 1, height: 6.5 }, { id: 'island_tree_01', at: [9, 7], rot: 2.2 },
      { id: 'coast_rocks_03', at: [6.5, 12] }, { id: 'sand_rocks_small_01', at: [-2.5, 5] }, { id: 'lambis_shell', at: [0.6, 1.6] },
      { id: 'lifebuoy', at: [-3.4, 3.2], rot: 0.4 }, { id: 'wooden_bucket_01', at: [1.4, 2.3] }, { id: 'ship_pinnace', at: [-30, 150], rot: 0.6, y: -1, height: 30 },   // a tall ship far out at sea, true size
    ] },
};
