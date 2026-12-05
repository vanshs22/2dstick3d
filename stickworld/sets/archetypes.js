// Place archetypes: what a real place of this kind contains, at real scale. A story starts from one and adds its specifics.
// Coordinates: x right, z away from the default camera (front of the set is z≈0, back wall/horizon at +z). Metres.
// items: { id (Poly Haven model) | prop (props3d builder) , at:[x,z] | on:'<id>' (+dx,dz) | against:'back'|'left'|'right' (+at) | wall:'back'+at:[x,y] | ceiling:[x,z], rot (rad) }
export const ARCHETYPES = {
  // a working kitchen: fitted base cabinets + worktop + tiled splashback along the back wall, stove set into the run, sink under the
  // window, wall cabinets, fridge, curtains, utensils, and cooking things ON the worktop/stove; a small table with two chairs.
  kitchen: { kind: 'interior', light: 'window', room: { w: 5.2, d: 4.2, h: 2.75, floor: { kind: 'tiles', base: '#c0643c', seam: '#6a3420' }, wall: { kind: 'plaster', base: '#f2c46a' }, window: { wall: 'back', x: -0.9, w: 1.3, h: 1.0, sill: 1.15 } },
    items: [
      // fitted run along the back wall: x -2.1..2.1; sink at x -0.9 UNDER the window; stove gap at x 1.2
      { prop: 'kitchenRun', against: 'back', at: [0], opts: { len: 4.2, gaps: [[0.9, 0.52]], sink: 3.0, lowSplash: [3.0, 1.45] } },   // opts are in the run's OWN x (0..len, seen from the room it runs right-to-left after the turn to face the room)
      { id: 'electric_stove', against: 'back', at: [1.2] },
      // wall zone: nothing over the window (x -1.55..-0.25, y 1.15..2.15) or in the stove's hood zone (x 0.9..1.5)
      { prop: 'wallCabinets', wall: 'back', at: [0.3, 1.95], opts: { len: 0.6, y: 0 } }, { prop: 'wallCabinets', wall: 'back', at: [1.95, 1.95], opts: { len: 0.6, y: 0 } },
      { prop: 'jarShelf', wall: 'back', at: [-1.85, 1.55], opts: { len: 0.5 } },
      { prop: 'utensilRail', wall: 'back', at: [0.65, 1.45], opts: { len: 0.5 } },
      { prop: 'curtains', wall: 'back', at: [-0.9, 1.65], opts: { w: 1.3, h: 1.0 } },
      { prop: 'hangingPans', wall: 'left', at: [1.6, 1.75] }, { prop: 'teaTowel', wall: 'left', at: [2.3, 1.1] },
      { prop: 'fridge', against: 'right', at: [3.2], rot: -Math.PI / 2 },
      // the working kit on the worktop / stove
      { id: 'pot_enamel_01', on: 'electric_stove', dx: -0.11, dz: -0.12, hide: ['lid'], fill: '#7a3414' }, { prop: 'fryingPan', on: 'electric_stove', dx: 0.17, dz: -0.12, rot: 0, overhang: 0.22 }   /* second front burner, handle out over the side like a real cook leaves it */,   // front burner: the stove's raised back panel hides anything at the back
      { prop: 'prepBoard', on: 'kitchenRun', dx: -1.7, dz: 0.08 }, { id: 'yellow_onion', on: 'kitchenRun', dx: -1.95, dz: -0.1 },
      { prop: 'knifeBlock', on: 'kitchenRun', dx: -1.4, dz: -0.1 }, { prop: 'dishRack', on: 'kitchenRun', dx: -0.3, dz: 0.0 },
      { prop: 'utensilCrock', on: 'kitchenRun', dx: 0.75, dz: -0.12 }, { prop: 'saucepan', on: 'kitchenRun', dx: 0.25, dz: 0.02 }, { id: 'vintage_electric_kettle', on: 'kitchenRun', dx: -1.0, dz: -0.05 }, { id: 'ceramic_pot', on: 'kitchenRun', dx: 1.85, dz: -0.05 },
      { id: 'wooden_bowl_01', on: 'kitchenRun', dx: 1.7, dz: 0.12 },
      { id: 'anthurium_botany_01', at: [-1.3, 4.05], y: 1.17, height: 0.3 }, { id: 'calathea_orbifolia_01', at: [-0.55, 4.05], y: 1.17, height: 0.28 },   // on the windowsill
      // breakfast table
      { id: 'small_wooden_table_01', at: [-0.6, 0.9] },
      { id: 'dining_chair_02', beside: 'small_wooden_table_01', side: 'left' }, { id: 'dining_chair_02', beside: 'small_wooden_table_01', side: 'right' },
      { id: 'carved_wooden_plate', on: 'small_wooden_table_01', dx: 0.35 }, { id: 'hamburger_buns', on: 'small_wooden_table_01', dx: -0.1 }, { id: 'tea_set_01', on: 'small_wooden_table_01', dx: -0.4 },
      { id: 'hanging_industrial_lamp', ceiling: [-0.6, 0.9], height: 0.9 }, { id: 'wall_clock', wall: 'left', at: [0.5, 2.15] },
    ] },
  beach: { kind: 'exterior', ground: { kind: 'sand', base: '#e6cf9a' }, sea: { z: 9, color: '#2f8fb8' }, flat: [0, 4, 30],
    items: [
      { id: 'island_tree_01', at: [-5.5, 6] }, { id: 'island_tree_02', at: [4.8, 10.5], rot: 1, height: 6.5 }, { id: 'island_tree_01', at: [9, 7], rot: 2.2 },
      { id: 'coast_rocks_03', at: [6.5, 12] }, { id: 'sand_rocks_small_01', at: [-2.5, 5] }, { id: 'lambis_shell', at: [0.6, 1.6] },
      { id: 'lifebuoy', at: [-3.4, 3.2], rot: 0.4 }, { id: 'wooden_bucket_01', at: [1.4, 2.3] }, { id: 'ship_pinnace', at: [-30, 150], rot: 0.6, y: -1, height: 30 },
      // Forma dressing: a beached rowing boat, driftwood pilings, a barrel and crate, a coil of rope
      { forma: 'boat', fp: {}, at: [4.3, 6.2], rot: 0.5 }, { forma: 'post', fp: { kind: 'piling', h: 1.1, below: 0.3 }, at: [-4.0, 7.4] }, { forma: 'post', fp: { kind: 'piling', h: 0.8, below: 0.3 }, at: [-4.7, 7.9] },
      { forma: 'barrel', fp: {}, at: [-4.6, 3.6], rot: 0.3 }, { forma: 'crate', fp: { w: 0.7, d: 0.55, h: 0.55 }, at: [-5.2, 4.3], rot: 0.5 }, { forma: 'rope', fp: { kind: 'coil', coils: 4 }, at: [3.0, 4.3] },   // a tall ship far out at sea, true size
    ] },
  // plain town ground: everything standing on it (street, buildings, trees, cars, clouds) comes from Forma (scenes/forma_town.js)
  townStreet: { kind: 'exterior', ground: { kind: 'plaster', base: '#8a8880' }, flat: [0, 6, 160], items: [] },
  // Boston wharf in winter: snow-covered quay, a pier into dark water, a tall ship alongside, stacked ice, barrels and crates, brick warehouses behind.
  wharf: { kind: 'exterior', noShore: true, ground: { kind: 'plaster', base: '#8296b4' }, sea: { z: 6, color: '#2a4a62' }, flat: [0, 3, 30],
    items: [
      { prop: 'pier', at: [0, 10.1], opts: { len: 10.2, wid: 3.2 } }, { id: 'ship_pinnace', at: [-5.5, 12], rot: Math.PI / 2, y: -0.5, height: 11 },
      { prop: 'iceStack', at: [1.0, 8.2], opts: { cols: 2, rows: 2, layers: 3 }, y: 0.41 }, { prop: 'iceStack', at: [-1.0, 10.2], opts: { cols: 2, rows: 1, layers: 2 }, y: 0.41 },
      { prop: 'barrel', at: [-1.1, 7.0], y: 0.41 }, { prop: 'crate', at: [1.1, 11.0], y: 0.41 }, { prop: 'lampPost', at: [-2.6, 4.5] },
      { prop: 'building', at: [-8, -9], opts: { w: 7, h: 7.5, d: 5, color: '#b0503a' } }, { prop: 'building', at: [5, -10], opts: { w: 8, h: 6.5, d: 5, color: '#8a5a48' } },
      { prop: 'barrel', at: [-3.2, 2.0] }, { prop: 'crate', at: [3.4, 1.4] }, { prop: 'barrel', at: [3.8, 2.6] },
    ] },
  // inside the ship's hold: dark planks, ice blocks bedded in sawdust, a hanging lantern, barrels and ribs.
  shiphold: { kind: 'interior', light: 'lantern', room: { w: 5.0, d: 4.4, h: 2.5, floor: { kind: 'planks', base: '#6a4a2a' }, wall: { kind: 'planks', base: '#8a5a32' } },
    items: [
      { prop: 'sawdustPile', at: [-1.2, 3.2], opts: { r: 1.0, h: 0.55 } }, { prop: 'iceStack', against: 'back', at: [0.4], opts: { cols: 3, rows: 1, layers: 4 } }, { prop: 'iceStack', against: 'right', at: [2.4], opts: { cols: 1, rows: 3, layers: 3 } },
      { prop: 'barrel', against: 'left', at: [1.4] }, { prop: 'barrel', against: 'left', at: [2.3] }, { prop: 'crate', at: [-1.9, 1.4] },
    ] },
  // Calcutta dock in blazing sun: planks, palms, a ship alongside, crates and sacks, parasols.
  calcutta: { kind: 'exterior', ground: { kind: 'sand', base: '#c49a58' }, sea: { z: 7, color: '#2f8aa8' }, flat: [0, 3, 30],
    items: [
      { prop: 'pier', at: [0, 9.6], opts: { len: 10.2, wid: 4 } }, { id: 'ship_pinnace', at: [-6, 12], rot: Math.PI / 2, y: -0.5, height: 11 },
      { id: 'island_tree_01', at: [-7, 3.5] }, { id: 'island_tree_02', at: [7, 5], rot: 1, height: 6.5 }, { id: 'island_tree_01', at: [9, 1.5], rot: 2.2 },
      { prop: 'crate', at: [2.3, 8.0], y: 0.41 }, { prop: 'sack', at: [2.9, 7.2], y: 0.41 }, { prop: 'sack', at: [-1.9, 7.6], y: 0.41, opts: { color: '#c89050' } }, { prop: 'barrel', at: [-1.7, 9.0], y: 0.41 },
      { prop: 'parasol', at: [-2.4, 4.4] }, { prop: 'building', at: [-8, -9], opts: { w: 7, h: 6.5, d: 5, color: '#e8c070' } }, { prop: 'building', at: [5, -10], opts: { w: 8, h: 7, d: 5, color: '#c8704a' } },
    ] },
  // frozen pond at dawn: shore with snow, spruces, a hut with a chimney, ice stacked on the bank
  pond: { kind: 'exterior', ground: { kind: 'plaster', base: '#9fb4d0' }, flat: [0, 4, 40], items: [
    { prop: 'spruce', at: [-5.5, 1.5], opts: { h: 7 } }, { prop: 'spruce', at: [4.8, 0.5], opts: { h: 6 } }, { prop: 'spruce', at: [-8.5, 6], opts: { h: 8 } }, { prop: 'spruce', at: [8.5, 5], opts: { h: 7.5 } }, { prop: 'spruce', at: [-3.2, 17], opts: { h: 9 } }, { prop: 'spruce', at: [3.8, 19], opts: { h: 8 } }, { prop: 'spruce', at: [11, 13], opts: { h: 8 } },
    { prop: 'building', at: [-9.5, 11], opts: { w: 4, d: 3.5, floors: 1, color: '#7a4a32', snow: true } }, { prop: 'iceStack', at: [3.6, 2.6], opts: { cols: 3, rows: 2, layers: 3 } }, { prop: 'barrel', at: [-3.5, 2.8] }, { prop: 'crate', at: [-4.2, 3.4] } ] },
  // open ocean under a noon sun: nothing but water
  sea: { kind: 'exterior', noShore: true, ground: { kind: 'plaster', base: '#1a4a7a' }, sea: { z: -2000, color: '#1c6fb0' }, flat: [0, 4, 30], items: [ { id: 'ship_pinnace', at: [0, 9], rot: 0.5, y: -0.4, height: 11 } ] },
  // Calcutta harbour and dock under a blazing sun: domed colonial buildings, palms, a ship alongside, a derrick
  calcutta2: { kind: 'exterior', ground: { kind: 'sand', base: '#d8b070' }, sea: { z: 11, color: '#2f9ab8' }, noShore: true, flat: [0, 4, 30], items: [
    { prop: 'domeBuilding', at: [-9, -4], opts: { w: 9, d: 6, h: 7 } }, { prop: 'domeBuilding', at: [9, -5], opts: { w: 8, d: 6, h: 6, color: '#f0c898', dome: '#e8e0d0' } }, { prop: 'domeBuilding', at: [0, -12], opts: { w: 12, d: 7, h: 9, color: '#f6ecd0' } },
    { id: 'island_tree_01', at: [-8.5, 5.5] }, { id: 'island_tree_02', at: [7.5, 4.5], rot: 1, height: 6.5 }, { id: 'island_tree_01', at: [12, 3], rot: 2.2 }, { id: 'ship_pinnace', at: [-3, 15.5], rot: Math.PI / 2 + 0.15, y: -0.5, height: 12 },
    { prop: 'derrick', at: [2.2, 8.2], opts: { h: 6, boom: 3.6 }, y: 0.0 }, { prop: 'crate', at: [-2.2, 6.8] }, { prop: 'barrel', at: [-2.9, 7.4] }, { prop: 'sack', at: [3.6, 6.4] }, { prop: 'parasol', at: [-3.4, 4.0] }, { prop: 'parasol', at: [3.6, 3.4], opts: { color: '#2a7ac8' } } ] },
  // counting house: dark panelling, a long desk, ledgers, a window with a harbour view, shelves
  counting: { kind: 'interior', light: 'window', room: { w: 5.2, d: 4.4, h: 3.0, floor: { kind: 'planks', base: '#5a3a22' }, wall: { kind: 'plaster', base: '#7a5a3a' }, wainscot: '#3a2418', window: { wall: 'back', x: 1.4, w: 1.2, h: 1.5, sill: 0.9 } }, items: [
    { id: 'small_wooden_table_01', at: [-0.4, 2.2] }, { id: 'hanging_industrial_lamp', ceiling: [-0.4, 2.2], height: 0.8 }, { id: 'wall_clock', wall: 'left', at: [2.2, 2.3] }, { id: 'Shelf_01', forma: 'furniture', fp: { kind: 'shelf', w: 1.3, d: 0.4, h: 2.0 }, against: 'back', at: [-1.6] }, { id: 'dining_chair_02', at: [-1.6, 1.0], rot: 0.9 },
    // Forma dressing: door in the left wall, window frame in the opening, chest, crates, barrel (all optional: skipped when Forma is unavailable)
    { forma: 'door', fp: { w: 1.0, h: 2.1 }, wall: 'left', at: [1.0, 1.05] }, { forma: 'window', fp: { w: 1.2, h: 1.5 }, wall: 'back', at: [1.4, 1.65] },
    { forma: 'furniture', fp: { kind: 'chest', w: 1.0, d: 0.55, h: 0.6 }, against: 'right', at: [3.3] }, { forma: 'crate', fp: { w: 0.8, d: 0.6, h: 0.6 }, at: [2.0, 3.9], rot: 0.2 }, { forma: 'barrel', fp: {}, at: [-2.1, 3.8] } ] },
  // Boston wharf, richer: brick warehouses, a pier with scanned barrels/crates, a Dutch-built ship alongside, derrick over the water
  bostonWharf: { kind: 'exterior', noShore: true, ground: { kind: 'plaster', base: '#8296b4' }, sea: { z: 6, color: '#1f4468' }, flat: [0, 3, 30], items: [
    { prop: 'pier', at: [0, 10.1], opts: { len: 10.2, wid: 6.0 } }, { id: 'dutch_ship_large_01', at: [-9.5, 13.5], rot: Math.PI / 2, y: -1.5 },
    { id: 'Barrel_01', at: [-1.3, 6.2], y: 0.41 }, { id: 'Barrel_02', at: [-1.35, 7.0], y: 0.41 }, { id: 'wooden_crate_01', at: [1.2, 5.6], y: 0.41 }, { id: 'wooden_crate_02', at: [1.3, 6.5], y: 0.41, rot: 0.4 }, { id: 'wine_barrel_01', at: [1.1, 11.0], y: 0.41 },
    { prop: 'building', at: [-9, -9], opts: { w: 7, d: 5, floors: 3, color: '#b0503a', wall: 'brick', snow: true } }, { prop: 'building', at: [5, -10], opts: { w: 8, d: 5, floors: 2, color: '#8a5a48', wall: 'brick', snow: true } }, { prop: 'building', at: [-1, -16], opts: { w: 9, d: 5, floors: 4, color: '#9a4a3a', wall: 'brick', snow: true } },
    { prop: 'lampPost', at: [-1.5, 3.5] }, { prop: 'derrick', at: [1.0, 8.2], y: 0.41, rot: Math.PI, opts: { h: 7, boom: 3.4 } }, { id: 'Barrel_01', at: [-3.2, 2.2] }, { id: 'wooden_crate_01', at: [3.2, 2.6], rot: 0.5 } ] },
};
