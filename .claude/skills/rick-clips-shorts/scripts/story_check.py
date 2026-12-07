#!/usr/bin/env python3
"""Check a story-Short script (and its title) against the Ricks Clips study (references/story-shorts.md).

usage: python story_check.py SCRIPT.txt --secs 45 [--title "Why Sailors Carried Storm Oil"]

The script file is the narration only (plain text, UTF-8). Prints PASS / WARN / FAIL lines and an estimated length
at the voice's natural pace (default 3.0 words/s; pass the member's measured pace with --wps, align_words.py prints it).
A voice is never sped up or slowed down, so length is fitted by word count only.
Exit code 1 when a hard rule fails, 2 when the file can't be read.
"""
import argparse
import re
import sys

try:  # Windows consoles: never crash on a non-ASCII character
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WPS = 3.0  # a typical narrator's natural pace (2.5-3.2 w/s); the audio is never sped up to fit


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("script")
    ap.add_argument("--secs", type=float, default=60, help="target length in seconds")
    ap.add_argument("--title", default="")
    ap.add_argument("--wps", type=float, default=WPS, help="the voice's natural words/s (measured on a raw take)")
    a = ap.parse_args()
    wps = a.wps
    try:
        raw = open(a.script, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"ERROR cannot read the script {a.script}: {e} (it must be a plain UTF-8 .txt file)")
        sys.exit(2)
    text = re.sub(r"\s+", " ", raw).strip()
    if len(text.split()) < 10:
        print("ERROR the script has fewer than 10 words: is this the narration text?")
        sys.exit(2)
    low = text.lower()
    words = text.split()
    n = len(words)
    sents = [s for s in re.split(r"(?<=[.?!])\s+", text) if s]
    hard = False
    out = []

    def say(ok, msg, is_hard=False):
        nonlocal hard
        out.append(("PASS " if ok else ("FAIL " if is_hard else "WARN ")) + msg)
        if not ok and is_hard:
            hard = True

    target = a.secs * wps
    say(abs(n - target) <= 0.1 * target, f"{n} words = about {n / wps:.1f} s at the voice's natural {wps} w/s (target {a.secs:.0f} s = {target:.0f} words, ±10%; never speed the audio)", True)
    fw = len(sents[0].split()) if sents else 0
    say(fw <= 20, f"hook is {fw} words (top-10 median 12–13; keep it ≤ 15, max 20)")
    say(not re.match(r"(how do|what is|have you ever|did you know|in this video)", low), "line 1 is not an explainer/question opener", True)
    ys = [len(low[:m.start()].split()) / max(1, n) for m in re.finditer(r"\byou see\b", low)]
    say(bool(ys), "'You see,' present" + (f" at {', '.join(f'{p:.0%}' for p in ys)} of the script" if ys else " (9 of the top 10 use it)"))
    if ys and a.secs <= 45:
        say(min(ys) <= 0.2, "under-45 s: first 'You see,' within the first 20% (fast setup)")
    quotes = re.findall(r"[\"“][^\"”]{3,}[\"”]", text)
    say(len(quotes) >= 1, f"{len(quotes)} quoted line(s) (a mocker's taunt: 8 of the top 10)")
    ticks = re.findall(r"\b(then|weeks later|days later|years later|the next (morning|day|night)|one (night|day|morning)|by (the end|july|june|may|morning|midnight)|at first|within)\b", low)
    say(len(ticks) >= 2, f"{len(ticks)} time ticks (escalation needs 2–3)")
    last = sents[-1].lower() if sents else ""
    say(not re.search(r"\b(so next time|the lesson|remember|moral|always remember|don't forget)\b", last), "last line is not a moral", True)
    say(not last.rstrip().endswith("?") or "would you" in last or "what if" in low[:80], "last line is not a question (unless it's a what-if)")
    long_s = [s for s in sents if len(s.split()) > 24]
    say(not long_s, f"{len(long_s)} sentence(s) over 24 words" + (f": '{long_s[0][:60]}…'" if long_s else ""))
    if a.title:
        t = a.title.strip()
        tw = len(t.split())
        say(3 <= tw <= 7, f"title is {tw} words (3–7)")
        say(not re.search(r"[#\U0001F300-\U0001FAFF]", t), "title has no emoji or hashtags", True)
        say(not re.match(r"(?i)(how .* actually works?|the science behind)", t), "title avoids explainer framing ('How X Actually Works', 'The Science Behind')")
        say(bool(re.match(r"(?i)(the .+ that |this .+ |why |how (one|a|an) |the .+ who |what the |the job |levels of )", t)), "title follows a proven pattern (The X That…, Why…, How One…, The … Who…, What the … Really Meant)")
    print("\n".join(out))
    print("\nDescription: use the title, word for word. No hashtags or tags.")
    sys.exit(1 if hard else 0)


if __name__ == "__main__":
    main()
