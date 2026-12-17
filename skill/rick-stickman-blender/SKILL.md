---
name: rick-stickman-blender
description: Make a short vertical story clip (10-30 s) in the Rick's Clips look with Blender (bpy, Cycles) instead of the Remotion + three.js kit - physically lit sky and sun, soft shadows, haze with distance, depth of field, wind in grass and trees, floating air specks, ink-outlined stickmen, glTF props from the kit (Sculta models and CC0 sets). Use to compare against the kit render of the same story, or when a clip needs real path-traced light.
---

# rick-stickman-blender (a Blender copy of rick-stickman-3d, same story, same shots)
The story, voice, word times, shot list and props come from `rick-stickman-3d` (`$K/src/videos/<id>/`). This skill only changes the renderer: a Blender scene script builds the world, the stickman and the cameras from the same plan, Cycles renders it, ffmpeg adds captions and the voice mix. See `references/LAYERS.md` for what each layer is and why, `references/COMPARE.md` for the measured comparison with the kit.

## Build order (read first)
Every outdoor set is built in five stages, each with a check render: model, colour/materials, light/shadow, depth, grade. The manual, with the code and the checks, is `docs/BLENDER_BUILD_GUIDE.md`. The code is `tools/world_v2.py`, `build(sc, stage=N)`. Check renders come from `scenes/world_stages.py`. Dense things (forest, bushes, grass, flowers) are Geometry Nodes instances, never copied objects.
The cast is the kit's own characters, never Blender sticks: `tools/kit_cast.py` (cast list, kit `CastDump` render, `chardump_pack.py`, then `Cast.place`). Compare each frame to its reference with `scenes/ref_side.py`.

## Files
- `tools/sbl.py`: the library (sky + sun + mist, grass with wind (geometry nodes), swaying trees, air specks with a wind field, glTF import, text signs, inverted-hull ink, the `Stick` character with analytic 2-bone IK keyed every frame, cameras with depth of field, compositor haze + grade).
- `scenes/toaster_clip.py`: the 12 s clip of 25_toaster (five shots). Copy it for a new story: shots are `shot(name, f0, f1, cam_a, cam_b, target_a, target_b, focal, fstop)`, acting is the per-frame `if t < ...` block.
- `assets/`: the glTF props the scene loads (kit models; Sculta-built GLBs: toaster, shovel, furnace, parts, pit; CC0 table, plant, planter, crate).
- `tools/mux.sh`: frames -> mp4 with word captions (drawtext, Poppins ExtraBold) and the mix.wav of the kit video.
- Box side: `experimental/mromi_style/tools/vast_box_blender.sh` (Blender 4.2 tarball, Cycles OPTIX/CUDA, a frame range, mp4 out) started by `vast_round.sh` with `BOX_SCRIPT=vast_box_blender.sh`.

## Run
```
# local: bpy 4.2 in a venv (pip install bpy==4.2.0 wheel, python 3.11) + the X libs bpy links (libXxf86vm, libSM, libICE, libGL; on a read-only host take the .deb files and set LD_LIBRARY_PATH)
python scenes/toaster_clip.py --out /work/frames --res 270x480 --samples 12 --grass 0.08 --only 60,125,180,250,330     # a contact sheet: about 5 min on 8 CPU cores
# GPU box (two parts in parallel, 720x1280, 48 samples)
BOX_SCRIPT=vast_box_blender.sh EXTRA_ENV='{"PART":"1-180","TAG":"a","RES":"720x1280","SAMPLES":"48"}' bash experimental/mromi_style/tools/vast_round.sh <branch> <round> blender demo
```
Arguments after `--`: `--out`, `--res WxH`, `--samples N`, `--frames a-b`, `--only f1,f2,...`, `--gpu`, `--grass x` (blade density factor), `--no-render` (save a .blend).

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
