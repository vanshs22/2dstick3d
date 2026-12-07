// The "clean" look (measured on Ricks Clips, see references/look-ricks.md): flat cut-out characters (flat/FlatChar.tsx)
// in crisp, colorful 3D sets. Sets get no ink (only the characters carry an outline), a light cool shadow ramp, no
// painted noise, punchier contrast and saturation, bloom on glowing things, almost no depth-of-field blur.
// Use: import { STYLE } from "../mat/materials"; STYLE.clean = true;  (once, at module load)
//      <View mood={cleanMood("lamp")} ... blur={0.35}>
import { moodOf } from "../core/moods";
import type { MoodPreset } from "../core/moods";

export type CleanOpts = { exposure?: number; contrast?: number; saturation?: number; bloom?: number; light?: number };

export const cleanMood = (id: string, o: CleanOpts = {}): MoodPreset => {
  const m = moodOf(id);
  return {
    ...m,
    // the clean ramp keeps far more light than the toon ramp: scale the rig down so colors stay rich, not bleached
    lights: {
      ...m.lights,
      hemi: { ...m.lights.hemi, intensity: m.lights.hemi.intensity * 0.62 * (o.light ?? 1) },
      key: { ...m.lights.key, intensity: m.lights.key.intensity * 0.55 * (o.light ?? 1) },
      fill: { ...m.lights.fill, intensity: m.lights.fill.intensity * 0.8 },
      rim: { ...m.lights.rim, intensity: m.lights.rim.intensity * 0.7 },
    },
    camFill: { ...m.camFill, intensity: m.camFill.intensity * 0.6 },
    toon: { ...m.toon, shadowTint: [0.97, 0.99, 1.06], shadowAmt: 0.45, hiTint: [1.03, 1.0, 0.97], hiAmt: 0.3, rimAmt: 0.3, paint: 0 },
    post: {
      ...m.post,
      outline: { ...m.post.outline, enabled: false },
      bloom: { ...m.post.bloom, threshold: 1.3, strength: o.bloom ?? 0.35 },
      grade: { ...m.post.grade, exposure: m.post.grade.exposure * (o.exposure ?? 0.88), contrast: o.contrast ?? 1.2, saturation: o.saturation ?? 1.32, lift: "#0c0a10", highlightTint: "#fffaf2", gain: "#f8faff", shadowTint: "#28307a", splitAmount: 0.05, sharpen: 1.0 },
      vignette: { ...m.post.vignette, amount: 0.14 },
      grain: 0,
    },
  };
};
