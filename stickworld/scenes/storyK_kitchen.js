import { story } from './storyK_lib.js';
const S = story({ place: { archetype: 'kitchen', time: 'morning' }, panels: [3, 4], anchor: [0.4, 1.6], az0: 3.1416, fov: 70, box: [-2.4, 2.4, -1.9, 1.9] });
export const PANELS = S.PANELS.map(p => ({ cap: p.cap })), build = S.build, frame = S.frame;
