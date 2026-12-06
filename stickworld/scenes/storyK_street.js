import { story } from './storyK_lib.js';
const S = story({ place: { archetype: 'townStreet', time: 'golden', weather: 'clear', forma: true, formaStyle: 'dayClean' }, panels: [0, 1, 2], anchor: [0, 6], dress: true, light: 'goldenHarbour' });
export const PANELS = S.PANELS.map(p => ({ cap: p.cap })), build = S.build, frame = S.frame;
