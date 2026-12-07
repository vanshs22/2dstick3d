#!/usr/bin/env python3
"""Finish a Short into ONE upload file: motion-blur average, voice + optional music + optional SFX, -14 LUFS master.

usage:
  python finish.py --sub out/story_sub.mp4 --out "FOLDER/My Short.mp4" [--voice vo/voice.wav]
                   [--music bed.mp3 [--music-under 16]] [--sfx pop.wav@3.2 [--sfx whoosh.wav@7.9@-12]] [--sub-n 4]
  python finish.py --video out/story.mp4 --out ...        (a 30 fps render without motion blur)

--sub     the render of the *Sub composition (SUB x fps). Every SUB frames are averaged into one 30 fps frame
          (a 180-degree shutter), which is the motion blur.
--voice   the prepared voice (scripts/prep_voice.py). Played as it is: never sped up or slowed down.
--music   a music file the member holds a license for. Looped or cut to the video, faded out at the end, set
          --music-under LU (default 16) under the voice and lowered while the voice talks.
--sfx     FILE@SECONDS[@DB]: a sound effect at a time; its peak sits DB (default -8) relative to the voice peak.
Output: H.264 + AAC 48 kHz, two-pass loudness -14 LUFS / -1 dBTP, length = the video. Without any audio input the
file gets a silent track. Needs ffmpeg + ffprobe on PATH. Exit codes: 0 ok, 1 a problem, 2 usage.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:  # Windows consoles: never crash on a non-ASCII character
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

FF = ["ffmpeg", "-hide_banner", "-nostdin", "-y", "-loglevel", "error"]
THREADS = ["-threads", "4"]


def die(msg):
    print("ERROR", msg)
    sys.exit(1)


def run(cmd, what):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        die(f"{what} failed: {r.stderr.strip()[-600:]}")
    return r


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,r_frame_rate",
                        "-of", "json", str(p)], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        return float(j["format"]["duration"]), j.get("streams", [])
    except Exception:
        die(f"ffprobe cannot read {p}")


def stats(p):
    """integrated loudness (LUFS) and true peak (dBTP) of an audio file"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(p), "-af", "ebur128=peak=true", "-f", "null",
                        "-"], capture_output=True, text=True)
    s = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:[ \t]+(-?[\d.]+) LUFS", s)
    pk = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", s)
    return (float(i.group(1)) if i else -70.0), (float(pk.group(1)) if pk and pk.group(1) != "-inf" else -70.0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--sub")
    g.add_argument("--video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--music-under", type=float, default=16.0)
    ap.add_argument("--sfx", action="append", default=[])
    ap.add_argument("--sub-n", type=int, default=4)
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        die("ffmpeg is not installed or not on PATH (INSTALL.md step 2)")
    src = Path(a.sub or a.video)
    if not src.is_file():
        die(f"video not found: {src}")
    for f in [a.voice, a.music] + [s.split("@")[0] for s in a.sfx]:
        if f and not Path(f).is_file():
            die(f"audio file not found: {f}")
    out = Path(a.out)
    if out.suffix.lower() != ".mp4":
        die("--out must end in .mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="rc_finish_"))

    # 1) picture: average SUB sub-frames per output frame (motion blur), or re-encode a plain render
    pic = tmp / "pic.mp4"
    if a.sub:
        n = a.sub_n
        w = " ".join(["1"] * n)
        vf = f"tmix=frames={n}:weights='{w}',select='eq(mod(n\\,{n})\\,{n - 1})',setpts=N/{a.fps}/TB"
    else:
        vf = "null"
    run(FF + ["-i", str(src), "-an", "-vf", vf, "-r", str(a.fps), "-c:v", "libx264", "-preset", "medium", "-crf", "16",
              "-pix_fmt", "yuv420p", *THREADS, str(pic)], "the picture pass")
    vdur, _ = probe(pic)

    # 2) audio: voice as it is + music bed + SFX, then two-pass loudnorm to -14 LUFS / -1 dBTP
    inputs, chains, mix = [], [], []
    v_lufs, v_peak = (stats(a.voice) if a.voice else (-23.0, -6.0))
    if a.voice:
        inputs += ["-i", a.voice]
        chains.append(f"[{len(inputs) // 2 - 1}:a]aresample=48000,aformat=channel_layouts=stereo,apad[v]")
        mix.append("[v]")
    if a.music:
        m_lufs, _ = stats(a.music)
        gain = (v_lufs - a.music_under) - m_lufs
        idx = len(inputs) // 2
        inputs += ["-stream_loop", "-1", "-i", a.music]
        fade = max(0.0, vdur - 1.5)
        m = (f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{vdur:.3f},volume={gain:.2f}dB,"
             f"afade=t=out:st={fade:.3f}:d=1.5")
        if a.voice:  # duck ~4 dB while the voice talks
            chains[-1] = chains[-1].replace("[v]", "[vv]")
            chains.append("[vv]asplit=2[v][vk]")
            chains.append(m + "[mraw]")
            chains.append("[mraw][vk]sidechaincompress=threshold=0.03:ratio=3:attack=20:release=350:makeup=1[m]")
        else:
            chains.append(m + "[m]")
        mix.append("[m]")
    for k, s in enumerate(a.sfx):
        parts = s.split("@")
        if len(parts) < 2:
            die(f"--sfx {s}: use FILE@SECONDS or FILE@SECONDS@DB")
        f, at = parts[0], float(parts[1])
        rel = float(parts[2]) if len(parts) > 2 else -8.0
        _, s_peak = stats(f)
        gain = (v_peak + rel) - s_peak
        idx = len(inputs) // 2
        inputs += ["-i", f]
        ms = int(at * 1000)
        chains.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain:.2f}dB,"
                      f"adelay={ms}|{ms}[s{k}]")
        mix.append(f"[s{k}]")
    raw = tmp / "mix.wav"
    if mix:
        fc = ";".join(chains + [f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,"
                                f"atrim=0:{vdur:.3f}[mix]"])
        run(FF + inputs + ["-filter_complex", fc, "-map", "[mix]", "-ar", "48000", "-c:a", "pcm_s16le", str(raw)],
            "the audio mix")
        # gain to about -14 LUFS, a gentle peak limiter at -2 dBFS (speech peaks would block a linear loudnorm),
        # then a two-pass LINEAR loudnorm for the last fraction of a dB (no pumping, true peak <= -1 dBTP)
        i1, _ = stats(raw)
        pre = f"volume={-14.0 - i1:.2f}dB,alimiter=limit=0.794:attack=5:release=80:level=false"

        def measure(chain):
            r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(raw), "-af",
                                chain + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                               capture_output=True, text=True)
            return json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
        j = measure(pre)
        ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
              f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:"
              "linear=true")
        aud = ["-i", str(raw)]
        af = ["-af", pre + "," + ln + ",aresample=48000"]
    else:
        aud = ["-f", "lavfi", "-t", f"{vdur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        af = []
    run(FF + ["-i", str(pic)] + aud + ["-map", "0:v", "-map", "1:a", *af, "-c:v", "copy", "-c:a", "aac", "-b:a",
                                       "192k", "-ar", "48000", "-t", f"{vdur:.3f}", "-movflags", "+faststart",
                                       str(out)], "the final mux")
    shutil.rmtree(tmp, ignore_errors=True)
    d, _ = probe(out)
    if mix:
        i, pk = stats(out)
        print(f"{out}  {d:.2f} s  {i:.1f} LUFS  true peak {pk:.1f} dBTP  (target -14 LUFS +-0.5, true peak <= -1)")
    else:
        print(f"{out}  {d:.2f} s  (silent track: no voice, music or SFX given)")


if __name__ == "__main__":
    main()
