# INSTALL (steps for the AI assistant)

The member typed something like "Install the rick-clips-shorts skill from this folder". Do the steps in order. Before
each step say in one plain line what it does. Ask before installing any software, before overwriting anything, and
before anything that costs money (nothing here does). If a step fails, say what failed in one line and offer 2-3 ways
on (section "If something fails" at the end). Never print keys or passwords (none are needed).

Names used below:
- `PACK` = the unzipped folder (it holds `START_HERE.md` and the folder `rick-clips-shorts/`).
- `SKILL_DIR` = `~/.claude/skills/rick-clips-shorts` (Windows: `%USERPROFILE%\.claude\skills\rick-clips-shorts`).
- `PY` = `SKILL_DIR/.venv/Scripts/python.exe` on Windows, `SKILL_DIR/.venv/bin/python` on Mac/Linux.
- `WORKSPACE` = the member's Shorts folder (step 3). `STUDIO` = `WORKSPACE/studio`.
Quote every path in commands (folders often contain spaces).

## 1. Copy the skill
- If `SKILL_DIR` already exists, ask: "(a) replace it with this version (your Shorts folder is not touched), (b) keep
  the old one and stop." Only on (a) remove the old `SKILL_DIR` (keep its `workspace.txt` content to reuse in step 3).
- Copy `PACK/rick-clips-shorts/` (everything in it) to `SKILL_DIR`. Windows PowerShell:
  `Copy-Item -Recurse -Force "<PACK>\rick-clips-shorts" "$env:USERPROFILE\.claude\skills\rick-clips-shorts"`;
  Mac/Linux: `mkdir -p ~/.claude/skills && cp -R "<PACK>/rick-clips-shorts" ~/.claude/skills/`.
- Check `SKILL_DIR/SKILL.md` exists.

## 2. Check the tools (install only with the member's OK)
Run each and read the version:
- `node -v` → v18 or newer (v20 or v22 LTS is best). `npm -v` must work too.
- Python 3.10 to 3.13: Windows `py -3 --version` (or `python --version`), Mac `python3 --version`. Python 3.14 is too
  new for the speech package; if only 3.14 is present, ask to add 3.12 beside it.
- `ffmpeg -version` and `ffprobe -version`.
If one is missing or too old, ask: "X is missing. (a) I install it now, (b) you install it yourself, (c) stop."
- Windows (winget is built into Windows 10/11): `winget install -e --id OpenJS.NodeJS.LTS`,
  `winget install -e --id Python.Python.3.12`, `winget install -e --id Gyan.FFmpeg`.
- Mac: Homebrew (`brew -v`; if missing, ask the member to install it from brew.sh themselves), then
  `brew install node python@3.12 ffmpeg`.
- After installing, the new commands are often only found in a NEW terminal: if `node`/`ffmpeg` are still "not found",
  ask the member to close and reopen Claude Code on the same folder and say "continue the rick-clips-shorts install".

## 3. Choose the Shorts folder (WORKSPACE)
- Ask: "Where should your Shorts live? (a) `<home>/RickClipsShorts` (recommended), (b) another folder (tell me)."
- Check free disk space there: the install needs about 3 GB (Remotion + its browser ~0.6 GB, Python packages ~0.8 GB,
  the speech model ~0.5 GB); each Short needs ~0.5-1 GB while you work on it. Under 5 GB free: tell the member and ask.
- Create `WORKSPACE`, `WORKSPACE/finals`, and an empty `WORKSPACE/stories-log.md` with the line
  `# Stories made or offered (date | title | the true trick)` (don't overwrite an existing one).
- Write the absolute path of `WORKSPACE` (one line) into `SKILL_DIR/workspace.txt`.

## 4. The skill's private Python environment (word timing + QA tools)
- Windows: `py -3.12 -m venv "<SKILL_DIR>\.venv"` (or the 3.10-3.13 version found in step 2; `python -m venv` if `py`
  is missing). Mac/Linux: `python3 -m venv "<SKILL_DIR>/.venv"`.
- `PY -m pip install --upgrade pip` then `PY -m pip install -r "<SKILL_DIR>/requirements.txt"` (5-10 minutes; free, no
  account). Check: `PY -c "import faster_whisper, cv2, numpy; print('ok')"`.
- Download the speech model once (~0.5 GB, free):
  `PY -c "from faster_whisper import WhisperModel; WhisperModel('small.en', device='cpu', compute_type='int8'); print('model ok')"`.

## 5. The studio (Remotion project)
- If `STUDIO` already exists, ask before touching it: "(a) keep it (skip this step), (b) make a fresh one next to it
  (`studio-new`)". Never delete a studio: it holds the member's Shorts.
- Copy everything in `SKILL_DIR/templates/` into `STUDIO` (Windows: `Copy-Item -Recurse "<SKILL_DIR>\templates\*"
  "<STUDIO>"`; Mac: `cp -R "<SKILL_DIR>/templates/." "<STUDIO>/"`).
- In `STUDIO`: `npm ci --no-audit --no-fund` (1-3 minutes). Then `npx tsc --noEmit` must print nothing.

## 6. Test pictures (look at them)
From `STUDIO` (the first render also downloads Remotion's own browser, ~130 MB):
- `PY "<SKILL_DIR>/scripts/gpu_lock.py" -- npx remotion still src/index.ts Story out/test-story.jpg --frame=30 --scale=0.5 --gl=angle --timeout=240000`
- `PY "<SKILL_DIR>/scripts/gpu_lock.py" -- npx remotion still src/index.ts Demo out/test-demo.jpg --scale=0.5 --gl=angle --timeout=240000`
Open both images and look: `test-story.jpg` = a flat cartoon professor in front of a blue school bus with a red
"1939" sign and the caption "In 1939,"; `test-demo.jpg` = a 3D cartoon man on a brick street with the caption
"is drawn". A black, white or empty picture = a failed test (see "If something fails").

## 7. Test the word timing (with the computer's built-in voice, for testing only)
- Put the example into the studio: copy `SKILL_DIR/examples/school-bus/` to `STUDIO/shorts/school-bus/`, and create
  the empty folder `STUDIO/shorts/school-bus/vo/` (the voice files go there).
- Make a test voice from the example script with the system voice (no internet, no key; for this test only, never
  for an upload):
  - Windows PowerShell: `Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer;
    $s.SetOutputToWaveFile("<STUDIO>\shorts\school-bus\vo\test_voice_raw.wav"); $s.Speak((Get-Content
    "<STUDIO>\shorts\school-bus\script.txt" -Raw)); $s.Dispose()`
  - Mac: `say -o "<STUDIO>/shorts/school-bus/vo/test_voice_raw.aiff" -f "<STUDIO>/shorts/school-bus/script.txt"`
- `PY "<SKILL_DIR>/scripts/prep_voice.py" "<the raw file>" "<STUDIO>/shorts/school-bus/vo/test_voice.wav"`
- `PY "<SKILL_DIR>/scripts/align_words.py" "<STUDIO>/shorts/school-bus/vo/test_voice.wav" --script "<STUDIO>/shorts/school-bus/script.txt" --out "<STUDIO>/shorts/school-bus/vo/test_timings.json"`
  It must print "script words matched to the audio: 44/44" (or close) and a words/s figure.
- If the system voice can't be used (no speech engine), skip this test and say so; the first real voice tests it.

## 8. The demo Short (ask first: it takes 10-30 minutes)
Ask: "Shall I render the 18-second demo Short now to prove everything works? (a) yes, (b) later." On (a), from
`STUDIO`:
- `PY plan/plan_src.py shorts/school-bus/story.json shorts/school-bus/vo/test_timings.json src/plan.gen.ts`
  (with the shipped `timings.json` instead if step 7 was skipped). Then `npx tsc --noEmit`.
- `PY "<SKILL_DIR>/scripts/gpu_lock.py" -- npx remotion render src/index.ts StorySub shorts/school-bus/renders/sub.mp4 --gl=angle --timeout=240000 --concurrency=2 --scale=0.5`
- `PY "<SKILL_DIR>/scripts/finish.py" --sub shorts/school-bus/renders/sub.mp4 --voice shorts/school-bus/vo/test_voice.wav --out "<WORKSPACE>/finals/demo - school bus.mp4"`
  (leave out `--voice` if step 7 was skipped: the demo is then silent).
- Make a contact sheet and look at it: `ffmpeg -y -i "<the final>" -vf "fps=2,scale=135:-1,tile=9x4:padding=2" -frames:v 1 "<STUDIO>/shorts/school-bus/renders/sheet.jpg"`.
  Expected: a professor by a blue bus with "1939", a wide street of colored buses, a close-up with a yellow card, a kid
  looking sideways, cheering kids with the buses turned yellow; captions on every word.
- If the timings came from the test voice, put the shipped example plan back so the starter matches its docs:
  `PY plan/plan_src.py shorts/school-bus/story.json shorts/school-bus/timings.json src/plan.gen.ts`.

## 9. Tell the member (short)
What was installed and where (`SKILL_DIR`, `WORKSPACE`, `STUDIO`, the demo file if made), what the test pictures
showed, and how to start: "Make a Rick Clips style Short about <topic>" (START_HERE.md section 4).

## Doctor (when the member says "run the doctor" or something is broken)
Re-run the checks of steps 2, 4 (the import line), 5 (`npx tsc --noEmit` in `STUDIO`) and 6 (one still). Report each
as OK / FAILED with the fix you propose; fix only with the member's OK.

## If something fails
- **npm/pip/download fails with an SSL or certificate error:** a company network or antivirus is intercepting HTTPS.
  Ask the member to try another network, or to ask their IT for the certificate file; never turn off certificate
  checks yourself.
- **pip fails building numpy / ctranslate2:** the Python is too new or too old: make the `.venv` with Python 3.12.
- **A still renders black, white or empty / "WebGL" errors:** close other GPU-heavy apps (games, other renders), update
  the graphics driver, retry with `--concurrency=1`. Still failing: try `--gl=swangle` (slower, software).
- **"Timeout" during a render:** retry once with `--timeout=480000 --concurrency=1`.
- **Out of memory:** `--concurrency=1`, close browsers, render at `--scale=0.5`.
- **`npx` or `ffmpeg` "not found" right after installing:** reopen Claude Code (step 2).
- **Remotion asks about a license:** Remotion is free for individuals and companies of up to 3 people
  (remotion.dev/license); bigger companies need a company license. Tell the member; don't accept anything for them.
