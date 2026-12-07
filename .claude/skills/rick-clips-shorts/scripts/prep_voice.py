#!/usr/bin/env python3
"""Prepare a voice-over for a Short: trim the silence before the first word and after the last word, convert to a
48 kHz mono WAV. Nothing else: the voice is NEVER sped up, slowed down or cut inside (its own pace and pauses stay).

usage: python prep_voice.py INPUT OUTPUT.wav [--keep 0.05]

INPUT: wav, mp3, m4a, flac, ogg or a video file with the voice. OUTPUT: a .wav (folders are created).
Needs ffmpeg on PATH. Exit codes: 0 ok, 1 a problem (message says what), 2 usage.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

try:  # Windows consoles: never crash on a non-ASCII character
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(p)],
                       capture_output=True, text=True)
    try:
        return float(json.loads(r.stdout)["format"]["duration"])
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--keep", type=float, default=0.05, help="seconds of silence kept at each end")
    a = ap.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("ERROR ffmpeg is not installed or not on PATH (INSTALL.md step 2)")
        sys.exit(1)
    src, out = Path(a.input), Path(a.output)
    if not src.is_file():
        print(f"ERROR voice file not found: {src}")
        sys.exit(1)
    if out.suffix.lower() != ".wav":
        print("ERROR the output must be a .wav file")
        sys.exit(1)
    d0 = dur(src)
    if not d0:
        print(f"ERROR ffmpeg cannot read {src.name} (is it an audio file?)")
        sys.exit(1)
    out.parent.mkdir(parents=True, exist_ok=True)
    k = max(0.0, a.keep)
    trim = (f"silenceremove=start_periods=1:start_threshold=-45dB:start_silence={k},"
            f"areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence={k},areverse")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-vn", "-af", trim,
                        "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(out)], capture_output=True, text=True)
    if r.returncode != 0 or not out.is_file():
        print("ERROR ffmpeg failed:", r.stderr.strip()[-400:])
        sys.exit(1)
    d1 = dur(out) or 0
    if d1 < 0.5:
        print(f"ERROR almost nothing left after trimming ({d1:.2f} s): is the recording very quiet or silent?")
        sys.exit(1)
    print(f"{src.name}: {d0:.2f} s -> {out} {d1:.2f} s (trimmed {d0 - d1:.2f} s of silence at the ends, pace unchanged)")


if __name__ == "__main__":
    main()
