# Sources and what was taken from each

| source | what it is | used for |
|---|---|---|
| youtube.com/@ricksclips3000 | the reference channel. 150 shorts listed; the newest ~33 are the story format | 20 auto-transcripts (`refs/scripts/`) gave STORY_FORMULA; 3 shorts uploaded by the user (Grave Bell, Instinct Crash, Roller Coaster) were measured |
| Drive "Ricks Clips's Workflow by NextStepYT" (1q5ZfbyQ…) | cartoon-audio-short SKILL.md, AI Master Playbook v2 PDF, cartoon-short-kit.zip (vanilla three.js + Playwright engine), toon.ts, three.module.js, Ref-1..6.mp4 | Ref-1/2/4/5 measured (Ref-3 = Instinct Crash, Ref-6 = Grave Bell). Audio mix rule (music -6 dB vs voice, SFX peaks 0.7x, music stops before the twist). Workflow phases (ideas → script → voice → render → title/thumbnail) |
| Drive "Video 2 - Premium Light Kit" (17jwIfKi…) | **animated-shorts-kit v2 = engine A** (Remotion + R3F, 20 stickman characters, downtown and grocery sets, takes camera, checkers, Lite/Full light) + MASTER_PROMPT | THE engine (`tools/setup.sh`). Its camera study of the same refs is in `measured/kitA_camera_grammar.md` |
| Drive "Version Six - Free Skill - Ep1" (1DmL1oTa…) | animated-shorts-kit v1 (older, no Full light tier) | superseded by v2 |
| Drive 11AuNQZI… | animated-3d-story-video SKILL + "Claude 3D Animation Master Prompts" PDF (@Huzaifa) | method: measure numbers not adjectives; still → 5 s clip → full; re-check your own assumptions |
| Drive file 1pBCV87v… | cartoon-shorts-kit (C): Blender bake/ink scripts, candy toon.ts, measure_look.py, detail_check.py | not used as the engine (bean-head look, Blender); `measure_look.py` and `detail_check.py` ideas are worth borrowing for colour QA |
| github.com/mromidev/claude-animated-shorts (D) | cartoon-3d-short skill: bridge template, toon.ts Pen API, measured reports (lighting, outlines, depth, grade, motion, characters, textures), audio cues | look-match loop (sandbox per owner → merge → verifier scores); ink/DOF/bloom post values; readability traps list. Its characters are bean heads, not stickmen |
| stickman-3d-skill-pack.zip (user upload) | our earlier pack: kit_scaffold lint, kit_patch_look, motions, story lint, kit_sound, Kaggle runner, 4-ref analysis | tools copied into `tools/`; lessons in `measured/` |
| github.com/vanshs22/stick `reference vids` | 10 Instagram reels | checked: NOT this style (voxel/clay explainer reels). Excluded |
| Drive "Claude Skill" (19GbJMy…) and "plugin" (17BElJg…) | unknown | **not opened**: only truncated IDs were given. Send full links to include them |

## Download notes
- YouTube blocks datacenter IPs. Video streams need cookies + a JS challenge solver (`pip install "yt-dlp[default]"`,
  `--js-runtimes node --remote-components ejs:github`) and even then may return 403 (PO token). Subtitles download fine.
  From a home connection: `yt-dlp --cookies cookies.txt -f "bv*[height<=1280]+ba" <url>`.
- Drive public folders: `gdown --folder <url>` (the Drive connector returns base64 into context, which is costly).
