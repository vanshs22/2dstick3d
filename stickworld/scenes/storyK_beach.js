import { story } from './storyK_lib.js';
const S = story({ place: { archetype: 'beach', time: 'sunset' }, panels: [5, 6, 7], anchor: [0, 2.3], az0: 3.1416 });
export const PANELS = S.PANELS.map(p => ({ cap: p.cap })), build = S.build, frame = S.frame;
