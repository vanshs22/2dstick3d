#!/usr/bin/env python3
"""Word timings for a voice-over: VOICE (wav/mp3/m4a) -> timings.json for plan/plan_src.py and the captions.

usage: python align_words.py VOICE --out vo/timings.json [--script script.txt] [--model small.en] [--lang en]

Runs faster-whisper (free, local, no key) with word timestamps. With --script, the words come out in the SCRIPT's
spelling, case and punctuation (captions keep them) and only the times come from the audio: each script word is
matched to a heard word; unmatched words get times spread between their matched neighbours, and the report says how
many matched. Never changes the audio (no speed change, no trimming).

Needs the faster-whisper package. Run it with the skill's private Python environment (INSTALL.md step 4):
  Windows:  <skill>/.venv/Scripts/python.exe <skill>/scripts/align_words.py ...
  Mac:      <skill>/.venv/bin/python <skill>/scripts/align_words.py ...
The first run downloads the speech model (small.en, about 0.5 GB) into the user's cache folder.
Output: {"turns": [{"turn": 1, "words": [{"w": "In", "t": 0.0, "end": 0.18}, ...]}], "source": ..., "wps": ...}
Exit codes: 0 ok, 1 a problem (message says what), 2 usage.
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path

try:  # Windows consoles: never crash on a non-ASCII character
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def transcribe(voice, model_name, lang):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("ERROR faster-whisper is not installed in this Python. Use the skill's private environment "
              "(INSTALL.md step 4: .venv), or install it there with the member's OK.")
        sys.exit(1)
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, info = model.transcribe(str(voice), language=lang, word_timestamps=True, vad_filter=False, beam_size=5)
    out = []
    for s in segs:
        for w in s.words or []:
            txt = w.word.strip()
            if txt:
                out.append({"w": txt, "t": float(w.start), "end": float(w.end)})
    return out, float(info.duration)


def snap_to_script(heard, script_text):
    toks = script_text.split()
    a = [norm(t) for t in toks]
    b = [norm(h["w"]) for h in heard]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(toks)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            h = heard[blk.b + k]
            times[blk.a + k] = (h["t"], h["end"])
    matched = sum(1 for x in times if x)
    # spread unmatched script words between the matched neighbours
    i = 0
    while i < len(toks):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(toks) and times[j] is None:
            j += 1
        lo = times[i - 1][1] if i > 0 else (heard[0]["t"] if heard else 0.0)
        hi = times[j][0] if j < len(toks) else (heard[-1]["end"] if heard else lo + 0.3 * (j - i))
        hi = max(hi, lo + 0.05 * (j - i))
        step = (hi - lo) / (j - i)
        for k in range(i, j):
            times[k] = (lo + step * (k - i), lo + step * (k - i + 1))
        i = j
    words = [{"w": tok, "t": round(t, 3), "end": round(e, 3)} for tok, (t, e) in zip(toks, times)]
    return words, matched


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("voice")
    ap.add_argument("--out", required=True)
    ap.add_argument("--script", help="the narration as plain text: words come out in its spelling and punctuation")
    ap.add_argument("--model", default="small.en", help="faster-whisper model (tiny.en, base.en, small.en, medium.en)")
    ap.add_argument("--lang", default="en")
    a = ap.parse_args()
    voice = Path(a.voice)
    if not voice.is_file():
        print(f"ERROR voice file not found: {voice}")
        sys.exit(1)
    if a.script and not Path(a.script).is_file():
        print(f"ERROR script file not found: {a.script}")
        sys.exit(1)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        heard, dur = transcribe(voice, a.model, a.lang)
    except Exception as e:  # unreadable audio, no model download, ...
        print(f"ERROR could not transcribe {voice.name}: {e}")
        sys.exit(1)
    if not heard:
        print("ERROR no speech found in the voice file (is it silent, or music only?)")
        sys.exit(1)
    if a.script:
        words, matched = snap_to_script(heard, Path(a.script).read_text(encoding="utf-8"))
        share = matched / max(1, len(words))
        print(f"script words matched to the audio: {matched}/{len(words)} ({share:.0%})")
        if share < 0.8:
            print("WARN under 80% of the script was heard as written: the recording and the script differ. "
                  "Ask the member which one is right before planning.")
    else:
        words = [{"w": h["w"], "t": round(h["t"], 3), "end": round(h["end"], 3)} for h in heard]
    span = words[-1]["end"] - words[0]["t"]
    wps = len(words) / span if span > 0 else 0
    Path(out).write_text(json.dumps({"turns": [{"turn": 1, "words": words}], "source": voice.name,
                                     "audio_s": round(dur, 3), "wps": round(wps, 2)}, indent=1), encoding="utf-8")
    print(f"{len(words)} words, voice {words[0]['t']:.2f}-{words[-1]['end']:.2f} s of {dur:.2f} s, "
          f"{wps:.2f} words/s -> {out}")
    if words[0]["t"] > 0.3:
        print(f"NOTE the voice starts at {words[0]['t']:.2f} s: run scripts/prep_voice.py on it first, then align again.")


if __name__ == "__main__":
    main()
