# Notes of the first Blender-rendered clip. Not part of the default route.

## Legacy: the 25_toaster clip (scenes/toaster_clip.py)
## Rules (what made the first frames wrong)
1. Light the subject from the camera side: the sun direction vector must have a negative Y (toward the camera); a back-lit scene reads as a silhouette. Sun strength 2.5-3 with AgX; 4+ clips the cream tiles to white.
2. Textures on big planes need object coordinates (TexCoord > Object into the brick or noise vector). With the default Generated coordinates a 14 m plane gets one tile.
3. Mix nodes: `ShaderNodeMix` with `data_type='RGBA'` has float sockets first; connect by index (`inputs[6]`, `inputs[7]`, `outputs[2]`), never by the names 'A' and 'B'.
4. Ink: Solidify + flipped normals gave a black head in Cycles. Build the shell with bmesh (vertices pushed out along their normals, faces reversed) and a material that is black on the far side only (Geometry > Backfacing: 0 emission, 1 transparent).
5. A wind field object needs `bpy.ops.object.effector_add(type='WIND')`; creating an empty and setting `.field` gives None.
6. The wireframe modifier needs faces: make the glasses ring with `cap_ends=True`, then `use_replace=True`.
7. Camera framing at 9:16: keep the man in the middle third and at least a quarter of the frame height. Aim the target at the man's x, not at the prop he stands near (s4 was cropped at the left until the target moved from x 3.6 to 3.05). Put tall props (plants, crates) outside the line from the camera to the man.
8. Two shots on the same table need different camera paths (height, side, travel of 1+ m), or the frames read as duplicates.
9. Grade in `tools/mux.sh` (MUX_EQ): selective green down, brightness -0.07, contrast 1.14, saturation 1.05. It lifts the checker count by one but does not fix the palette: the green hue share was 55 % against 0-23 % in the references. The fix is in the scene: olive grass, teal tree crowns, desaturated.
10. Part boundaries: render ranges on separate boxes and concat. A box can stop early (part h stopped at frame 95 of 100, part g never started): count frames with `ffprobe -count_frames` before assembling and re-render the missing range.

## GPU rounds (lessons)
- A background job dies when its tool call returns. Launch with `setsid nohup ... & disown`, then collect with `VAST_API_KEY=... bash experimental/mromi_style/tools/vast_collect.sh <instanceId> <round> --wait` in the foreground. The collector destroys only the id it is given.
- Never destroy an instance you did not create. List the account read-only first: other sessions' instances appear in the same list.
- Push before launching: the box downloads the branch as a tarball.
- Cost seen: about 0.04 to 0.06 USD per 90-frame Blender part (RTX 3060/3070, 720x1280, 40 samples, no motion blur), about 0.1 USD for a 30 s kit render.

## Results (toaster, 2026-12-16)
Final B: `experimental/mromi_style/final/final_B_blender_toaster_12s.mp4` (12 s, checker 14 of 23). See `references/NEW_REFERENCES.md` and `/STATUS.md`.
