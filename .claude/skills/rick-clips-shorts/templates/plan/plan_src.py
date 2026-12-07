"""Word-anchored plan for a vertical story Short: shots, camera beats, accent words and painted tags are anchored to
WORDS of the voice-over, never to typed seconds. Re-run after every voice-over change; the times move with the words.

    python plan/plan_src.py STORY.json TIMINGS.json [OUT.ts]

  STORY.json    the plan source you edit (see story/story.json in this project, or examples/ in the skill):
                {"shots":  [{"id": "S01", "at": [1, "In", 1], "mood": "day", "note": "medium, hero 3/4"}, ...],
                 "beats":  [{"at": [1, "professor", 1], "move": "PUSH"}, ...],     moves: see src/rc/core/rig.ts
                 "accent": [[1, "yellow", 1]],                                      at most one per sentence
                 "tags":   [{"at": [1, "1939", 1], "text": "1939", "note": "painted on the sign"}],
                 "tail": 0.7}                                                       picture after the last word (s)
                "at" = [turn, word, occurrence]. The first shot always starts at 0.
  TIMINGS.json  {"turns": [{"turn": 1, "words": [{"w": "Hello", "t": 0.12, "end": 0.48}, ...]}, ...]}
                (made by scripts/align_words.py from the voice-over)
  OUT.ts        default src/plan.gen.ts; a readable plan.json is written next to STORY.json

Prints the stats the skill asks for (shots, transitions per second, median hold, beats per minute, hard cuts = 0)
and a WARN line for every target missed. Exit code 1 if an anchor word is not in the voice-over.
"""
import json
import re
import statistics
import sys
from pathlib import Path

try:  # Windows consoles: never crash on a non-ASCII character
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

FPS = 30
LEAD = 0.2  # a camera move starts ~6 frames before its word
DUR = {"PUNCH": 0.2, "WHIP": 0.3, "SHAKE": 0.4}
MOVES = {"PUSH", "PULL", "PUNCH", "MACRO", "ORBIT_L", "ORBIT_R", "CRANE_UP", "CRANE_DOWN", "DOLLY_L", "DOLLY_R",
         "TILT_UP", "TILT_DOWN", "WHIP", "SHAKE"}


ANCHORS = []  # every resolved anchor with its context, printed so a wrong occurrence is easy to spot


def die(msg):
    print("ERROR", msg)
    sys.exit(1)


def norm(w):
    """the same normalization as src/rc/core/captions.tsx: lowercase, keep letters, digits, ' and -"""
    return re.sub(r"[^a-z0-9'-]", "", str(w).lower())


def load_words(p):
    try:
        data = json.loads(Path(p).read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"timings file not found: {p}")
    except json.JSONDecodeError as e:
        die(f"{p} is not valid JSON ({e}); make it with scripts/align_words.py")
    words = []
    for tr in data.get("turns", []):
        for w in tr.get("words", []):
            words.append({"turn": tr["turn"], "w": w["w"], "t": float(w["t"]), "end": float(w["end"])})
    if not words:
        die(f"no words in {p}: expected {{\"turns\": [{{\"turn\": 1, \"words\": [...]}}]}}")
    return words


def find(words, at, what):
    if not (isinstance(at, list) and len(at) in (2, 3)):
        die(f"{what}: 'at' must be [turn, word, occurrence], got {at!r}")
    turn, word = at[0], at[1]
    nth = at[2] if len(at) == 3 else 1
    k = 0
    for i, w in enumerate(words):
        if w["turn"] == turn and norm(w["w"]) == norm(word):
            k += 1
            if k == nth:
                ctx = " ".join(x["w"] for x in words[max(0, i - 3):i]) + " [" + w["w"] + "] " +                     " ".join(x["w"] for x in words[i + 1:i + 4])
                ANCHORS.append(f"  {what:<22} {w['t']:6.2f} s  ...{ctx}...")
                return w
    turns = sorted({w["turn"] for w in words})
    die(f"{what}: word {word!r} #{nth} is not in turn {turn} of the voice-over (turns: {turns}). "
        "Anchor it on a word the voice really says (check the timings file).")


def chunk_count(words):
    """the same 1-2 word rule as makeChunks() in src/rc/core/captions.tsx, for the report"""
    letters = lambda s: len(re.sub(r"[^a-z0-9]", "", s.lower()))
    i = n = 0
    while i < len(words):
        w = words[i]["w"]
        nx = words[i + 1]["w"] if i + 1 < len(words) else None
        two = nx is not None and not re.search(r"[.?!,]$", w) and letters(w) <= 4 and letters(nx) <= 5 \
            and letters(w) + letters(nx) <= 9
        i += 2 if two else 1
        n += 1
    return n


def main(story_p, timings_p, out_p):
    out = Path(out_p)
    if not out.parent.is_dir():
        die(f"{out.parent} does not exist: run this from the project folder or pass the output path")
    try:
        spec = json.loads(Path(story_p).read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"story plan not found: {story_p}")
    except json.JSONDecodeError as e:
        die(f"{story_p} is not valid JSON ({e})")
    words = load_words(timings_p)
    if words[0]["t"] > 0.3:
        print(f"WARN the voice starts at {words[0]['t']:.2f} s; trim the head silence so it starts on frame 0")
    total = words[-1]["end"] + float(spec.get("tail", 0.7))

    shots = []
    for i, s in enumerate(spec.get("shots", [])):
        t0 = 0.0 if i == 0 else find(words, s["at"], f"shot {s.get('id', i + 1)}")["t"]
        shots.append({"id": s.get("id", f"S{i + 1:02d}"), "t": round(t0, 3), "mood": s.get("mood", "day"),
                      "note": s.get("note", "")})
    if not shots:
        die("the story plan has no shots")
    for a, b in zip(shots, shots[1:]):
        if b["t"] <= a["t"]:
            die(f"shot {b['id']} starts before or with {a['id']}: anchors must be in story order")
    for a, b in zip(shots, shots[1:] + [{"t": total}]):
        a["end"] = round(b["t"], 3)

    beats = []
    for b in spec.get("beats", []):
        mv = str(b.get("move", "")).upper()
        if mv not in MOVES:
            die(f"beat {b}: unknown move {mv!r} (one of {sorted(MOVES)})")
        w = find(words, b["at"], f"beat {mv}")
        t = max(0.0, w["t"] - float(b.get("lead", LEAD)))
        sh = max(i for i, s in enumerate(shots) if s["t"] <= w["t"])
        beats.append({"t": round(t, 3), "move": mv, "dur": float(b.get("dur", DUR.get(mv, 0.63))), "word": w["w"],
                      "shot": shots[sh]["id"], **({"prm": b["prm"]} if "prm" in b else {})})
    beats.sort(key=lambda x: x["t"])

    accent = sorted({norm(find(words, a, "accent")["w"]) for a in spec.get("accent", [])})
    tags = [{"text": tg["text"], "t": round(find(words, tg["at"], f"tag {tg.get('text')}")["t"], 3),
             "note": tg.get("note", "")} for tg in spec.get("tags", [])]

    print("anchors (check each one is the moment you meant; common words hit the wrong occurrence):")
    print(chr(10).join(ANCHORS))
    # ---- the report: the numbers the skill asks for
    holds = [s["end"] - s["t"] for s in shots]
    trans = len(shots) - 1
    moving = [b for b in beats if b["move"] != "SHAKE"]
    bpm = len(moving) / (total / 60)
    print(f"{total:.2f} s, {len(shots)} shots ({trans} glides, 0 hard cuts), {len(moving)} camera beats, "
          f"{chunk_count(words)} caption chunks, {len(accent)} accent words, {len(tags)} tags")
    print(f"transitions/s {trans / total:.2f} (target 0.2-0.3)  median hold {statistics.median(holds):.2f} s "
          f"(target >= 2)  first 6 s transitions {sum(1 for s in shots[1:] if s['t'] < 6)} (target <= 2)  "
          f"beats/min {bpm:.0f}")
    for s in shots:
        if s["end"] - s["t"] < 1.5:
            print(f"WARN shot {s['id']} holds only {s['end'] - s['t']:.2f} s (hold shots 2-5 s; show the phrase by acting)")
        if s["end"] - s["t"] > 6:
            print(f"WARN shot {s['id']} holds {s['end'] - s['t']:.2f} s: add a glide or acting inside it")
    if total > 8 and not 0.15 <= trans / total <= 0.35:
        print("WARN transitions per second outside 0.15-0.35: about one new shot every 3-5 s")
    if len(accent) > max(1, total / 4):
        print("WARN too many accent words: about one per sentence")
    if len(tags) > max(1, total / 15 + 1):
        print("WARN too many tags: about one per 15 s, key facts only")
    for a, b in zip(moving, moving[1:]):
        if b["t"] < a["t"] + a["dur"] - 0.05:
            print(f"WARN beat {b['move']} on {b['word']!r} starts before {a['move']} on {a['word']!r} ends")

    rows = [[w["w"], round(w["t"], 3), round(w["end"], 3)] for w in words]
    out.write_text(
        "// generated by plan/plan_src.py from the story plan + the voice-over timings; do not edit by hand\n"
        f"export const FPS = {FPS};\nexport const DURATION = {round(total * FPS)};\n"
        f"export const SHOTS = {json.dumps(shots)};\n"
        f"export const BEATS = {json.dumps(beats)};\n"
        "/** [text, onset s, end s] for makeChunks() in src/rc/core/captions.tsx */\n"
        f"export const WORDS: [string, number, number][] = {json.dumps(rows)};\n"
        f"export const ACCENT_WORDS: string[] = {json.dumps(accent)};\n"
        f"export const TAGS = {json.dumps(tags)};\n", encoding="utf-8")
    plan = Path(story_p).parent / "plan.json"
    plan.write_text(json.dumps({"fps": FPS, "duration_s": round(total, 3), "shots": shots, "beats": beats,
                                "accent_words": accent, "tags": tags}, indent=1), encoding="utf-8")
    print("wrote", out, "and", plan)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "src/plan.gen.ts")
