// node-safe (the gates import it; cards.tsx pulls @remotion/gsap, which node cannot load)
/** font size (px) that fits `text` on one line in `boxW` px, at most `maxPx`. Archivo Black advances about 0.78 em per digit or
 *  capital (measured worst case 'W'/'M' 0.9: kept for a margin), so a 4-digit year at 330 px needs ~1030 px: the 760 px card clipped it. */
export const fitPx = (text: string, boxW: number, maxPx: number, em = 0.82) => Math.min(maxPx, boxW / Math.max(1, String(text).length * em));
