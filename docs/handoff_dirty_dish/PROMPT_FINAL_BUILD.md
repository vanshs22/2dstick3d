# FINAL CONSOLIDATED BUILD: SHARED LOOKDEV/RIG POLISH -> ALL 7 ROOMS -> COMPLETE ~60s STORYBOARD

Commit `d7760a3` is a huge breakthrough—the Blender-baked lighting, beveled bench/tiles, real finger-over-rim dish grip, and smooth continuous push-in work well. **Stop doing isolated single-room tests.**

Apply the 5 surgical fixes below to our shared renderer, lookdev, and character rig ONCE, build the remaining 6 rooms to this exact upgraded standard, and go straight to the **COMPLETE ~60s Alexander Fleming Full Storyboard**. Once I approve this storyboard, our next step is full GPU video generation—no more piecemeal test loops.

---

## PART 1: 5 SURGICAL FIXES TO SHARED ENGINE & ROOM 1 TEMPLATE (DO FIRST)
Fix these across our shared shader/rig/room pipeline so ALL 7 rooms inherit them automatically:

1. **Kill Striped Camera Ghosting Immediately:**
   - Disable the multi-frame stepped motion-blur blending that causes vertical/diagonal ghost stripes during fast camera pushes (`EE8B6573` / `video_1.mp4` 3.3s–5.3s).
   - Keep camera frames crisp and ghost-free at 30 fps; apply 1-frame drawn smears ONLY on rapid 2D hand/prop throws (on ones).
2. **Upgrade 3D Background Style to Match Train-Reference Storybook Richness:**
   - **Shallow DOF Separation:** Enable clean, creamy background Depth of Field (`DepthOfFieldEffect`, focused on character eyes/hero prop, `cInf 10–14 px` on medium/close shots, `0 px` on establishing wides) so crisp 2D characters pop off the 3D set like the Train reference.
   - **Richer Storybook Palette & Softer Tile Grout:** Deepen color richness slightly (warmer wood/terracotta/brick, cleaner sky blues outside windows, less chalky/washed-out midtones) and soften subway-tile grout contrast by ~40% so background walls never visually compete with the character's head.
   - **Fix the Blown-Out Purple Hanging Lamp:** Replace the glowing lavender wireframe dome with an opaque painted dark-green/brass enamel industrial pendant shade casting a soft warm tungsten inner glow (no white-purple bloom halo).
   - **Upgrade Close-Up Petri Dish Geometry:** Replace the flat blurry green clover / diamond-pixel texture on the held dish with a tactile 3D sculpted fuzzy blue-green mycelium colony + crisp translucent agar meniscus so pushing into it bridges seamlessly into the inside-dish micro-world.
3. **Fix Character Proportions, Organic Limb Curves & Alive Acting:**
   - **3.5 Head-Heights & Longer Legs:** Fix coat-to-leg ratio so adult characters genuinely hit `3.5 HH` with readable legs beneath the coat (not 3.2 HH).
   - **Gentle Organic Limb Curves & Crisp Face Polish:** Replace razor-straight rigid arms with subtle Bezier curve bending on elbows/legs (eliminating the mechanical 90° hinge joint and grey elbow ball), add subtle bright-contrast warmth to the face so it reads as cleanly as the Train reference (keep our clean spectacles/hair/bow-tie design), and inspect the `HEAD_3Q` view visually in stills.
   - **Whole-Body Living Movement:** During continuous camera pushes (like lifting the dish), animate subtle shoulder breathing, weight shift, and a 5–8° head/torso lean toward the prop so the actor never stands frozen like a mannequin.
   - **Finish Unbuilt Character Pieces Now:** Complete foot locking (zero foot skating), 1-frame smears on fast tosses, and the 3 remaining 2-layer hand-grip task poses: `writing_at_desk` (fountain pen on bench manuscript—never floating paper), `carry_tray_two_hands` (gripping bedpan side rims), and `administer_medicine` (leaning over bed with syringe/vial).
4. **Fix False-Positive Physics Rule:**
   - In `logic.py`, exempt intentional `push_into_prop` / `pass_through_actor` camera transitions from the limb-at-edge failure when the actor is purposefully sliding out of frame as the camera enters a held prop.
   - Add the missing room-density check (`>= 12` meaningful props/architectural details per set shell).
5. **Run All Missing Checks:**
   - Run `gate.py`, `shake.py`, `logic.py`, `audio_qa.py`, and `tests/run_all.sh` across the full pipeline—do not skip any check.

---

## PART 2: BUILD THE REMAINING 6 BLENDER AO-BAKED ROOMS TO THIS UPGRADED STANDARD
Build and bake (`~65 s` Cycles AO/lightmap per room -> Draco `.glb`, `UV2/uv1`, beveled geometry, Storybook saturation, DOF-ready depth, zero primitive CAD boxes) the remaining 6 locations:
1. **Inside-Dish Agar Micro-World:** Translucent amber-gold agar terrain with wet specular rim, sculpted velvety fuzzy blue-green *Penicillium* mycelium wall, realistic clear inhibition halo, and 3D-grounded bouncing bacteria characters (with splintering 3D cell wall + droplet splash burst—NO flat blue pentagons).
2. **2-Floor Architectural Cutaway (Fleming's Lab + La Touche's Downstairs Mycology Lab):** Real exposed wooden floor joists, dark cutaway cap faces, vertical pipe/stair hint, downstairs cluttered mold lab with glowing upward-drifting spores.
3. **Dusty Forgotten Archive / Decade Shelf:** Warm rim-lit amber flask draped in a delicate curved catenary spiderweb (NO straight white sticks), dusty stacked journals, drifting dust motes.
4. **Wartime Blackout Oxford Lab:** Dark blackout curtains, crisp X-taped window panes with dramatic blue-gray searchlight beams sweeping over a 3D skyline outside, steel/wood culture racks loaded with sculpted **white porcelain hospital bedpans** (tapered kidney/wedge silhouette with flared rim & handle—NO flat round pie tins).
5. **Moody 1941 Hospital Ward:** Tubular iron bed, cold navy twilight ambient vs. warm golden medicine vial glow, sculpted draped blanket over an unmistakable human body silhouette (chest/knees/feet contour) so both recovery and loss read emotionally and unmistakably.
6. **Towering Industrial Fermentation Factory:** Massive riveted/welded stainless steel fermentation vats, curved flanged overhead pipes, red wheel valves, brass pressure gauges, grated steel catwalks, overhead trusses, warm industrial lamps, and drifting steam wisps.

---

## PART 3: TIGHTENED ~60s SCRIPT, RECORDED CC0 FOLEY & TRUE 66–72 PX CAPTIONS
1. **Tighten Script (`~58–62 s`, `~210–225` words at `~215–225 WPM`, verified in `FACTS.md`):**
   - **Zero spoken calendar years** (`1928`, `1929`, `1941` removed from narration; use natural human time anchors).
   - **Cut the 8-second `lysozyme` sag:** Keep D. Merlin Pryce's tease sharp in a shared **Two-Shot + Vertical Single-Shoulder OTS** leading straight into Fleming's verified deadpan line: ***"That's funny."***
   - **Mechanism BEFORE the "saved millions" Climax & Accurate Biology:** Place the **bacterial cell-wall bursting** explainer right after the mold/window-vs-downstairs mystery, BEFORE Oxford/war/millions—and say **"bacteria"** (never *"a germ wears a wall"*).
   - Keep the **seamless loop callback** ending on Fleming's warning and tonight's leaning dish tower.
2. **Real Recorded CC0 Foley & Audio QA:** Use verified recorded CC0 Foley (glass clink, pen scratch, porcelain bedpan rattle, heavy oak door slam, steam hiss, quiet room tone—logged in `LICENCES.md`), FFmpeg sidechain ducking (`-14 LUFS`, `<= -1.5 dBTP`, distinct mood stems + real silence drops), verified via `audio_qa.py`.
3. **True `66–72 px` Mobile Captions:** Bold `Montserrat ExtraBold/Black` at `66–72 px` on `1080×1920`, `7–8 px` black stroke + drop shadow, `1–3` words per chunk, `2` frames early, zero broken quotes, locked inside the `Y = 1220–1400 px` universal safe zone, never covering faces or hero props.
4. **No 3-Alike Shot-Size Streaks:** Vary `W / M / C` rhythm continuously, use continuous camera glides/pushes (like our Room 1 dish push-in!) to connect spaces smoothly without jarring clone-style cut spam, and enforce true `40–60%` default character height (`15–18%` head height) with real Two-Shots/OTS for dialogue.

---

## PART 4: BUILD FULL STORYBOARD, PASS ALL 5 CRITICS >= 8.0, AND STOP FOR MY APPROVAL
1. Render **ONLY the storyboard stills locally** (fast—~4–6 min total on CPU, zero 3.4 h CPU video render!) and build:
   - `out/storyboard.png` (complete start/end panel grid for ALL shots of the ~60s film with burnt-in `66–72 px` captions),
   - `out/crops.png` (`1080p` detail crops proving: Room 1 lamp/DOF fix, `HEAD_3Q` view, writing-at-desk grip, porcelain bedpans, 2-floor cutaway, draped hospital bed, bursting bacterium, and industrial fermentation vats),
   - `out/storyboard.md` (full shot bible with narration, timings, lenses, camera moves, poses, and audio cues),
   - `out/storyboard.html` (interactive review page).
2. Run ALL automated checks (`tests/run_all.sh`, `logic.py`, `gate.py`, `shake.py`, `audio_qa.py`) until **0 faults / 0 failures**.
3. Run ALL **5 Parallel Independent AI Critics** (`Story`, `Camera`, `3D Lookdev`, `Acting`, `Blind Viewer`) on the **FINAL** storyboard images + `1080p` crops. Fix any defect below `8.0/10` and **re-score the final frames** until EVERY critic genuinely clears **`>= 8.0 / 10`**.
4. **HARD STOP — DELIVER FOR MY STORYBOARD APPROVAL (DO NOT RENDER FULL VIDEO YET):**
   - Commit & push to `claude/director-films`.
   - Send me: (a) `out/storyboard.png`, (b) `out/crops.png`, (c) final ~60s script + `storyboard.md` summary, and (d) final 5-Critic scorecards + all check results.
   - The moment I reply **"Approved"**, we immediately package and render the full 60 s 1080p video via **Kaggle GPU (`kaggle_run.mjs`)** and inspect the finished film!
