// every Forma asset the harbour test needs (plain data: read by `node forma/cli.mjs build scenes/harbour_forma.spec.mjs`). Keep in sync with scenes/harbour_common.js.
export const FORMA = [
  ['pier', { len: 10.2, wid: 6.0, deckTop: 0.91 }], ['ship', {}],
  ['building', { w: 7, d: 5, floors: 3, wall: 'brick', seed: 5 }], ['building', { w: 8, d: 5, floors: 2, wall: 'brick', roof: 'gable', bays: 4, seed: 9 }], ['building', { w: 9, d: 5, floors: 4, wall: 'plaster', bays: 4, seed: 11 }],
  ['lamp', { h: 3.4 }],
  ['crate', { w: 0.9, d: 0.7, h: 0.7, seed: 1 }], ['crate', { w: 0.9, d: 0.7, h: 0.7, seed: 2 }], ['crate', { w: 0.9, d: 0.7, h: 0.7, seed: 3 }],
  ['crate', { w: 1.2, d: 0.9, h: 0.9, seed: 20 }], ['crate', { w: 1.2, d: 0.9, h: 0.9, seed: 21 }], ['crate', { w: 1.2, d: 0.9, h: 0.9, seed: 22 }],
  ['barrel', { seed: 1 }], ['barrel', { seed: 2 }], ['barrel', { seed: 3 }],
  ['rope', { kind: 'coil', coils: 4 }], ['rope', { kind: 'span', dx: 2.6, dy: 0, dz: 2.1, sag: 0.4 }], ['post', { kind: 'piling', h: 1.4, below: 1.8 }],
  ['building', { w: 6, d: 5, floors: 2, wall: 'brick', roof: 'gable', bays: 3, seed: 14 }], ['building', { w: 7, d: 5, floors: 3, wall: 'plaster', bays: 3, seed: 17 }],
  ['crate', { w: 0.7, d: 0.55, h: 0.5, seed: 23 }],
];
