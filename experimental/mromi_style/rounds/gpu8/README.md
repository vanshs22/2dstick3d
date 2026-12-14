# GPU round 8 (14 Dec 2026): first real GPU video

Rented one RTX 3060 (Wisconsin, US, $0.09/h) with `vast_round.sh ... gpu8 22_noon_cannon demo`, GL `angle-egl` (the probe in gpu1 found it works: NVIDIA renderer, one still in 18 s).
Result: `22_noon_cannon.mp4`, 720x1280, 5.0 s (150 frames) with the voice, final look tier. Render 129 s with 4 workers (CPU round: about 20 min for 8 s at 540x960).
`contact.jpg`: ten frames. 1.5 s sparks at the touch hole, 2.0 s smoke puff, 2.38 s mid-dissolve, 4.5-4.9 s watchmaker with the glint on the glass.
Spend: about $0.02 for this round, about $0.17 for rounds gpu1 to gpu8.

What went wrong before this worked (all fixed in the scripts)
- gpu1: P=24 workers (the host's 72 cores) hit the container's process limit and the render hung. P is now capped at 4.
- gpu2: the box printed `bundle.log` instead of a chunk log, so the real error was invisible. It now prints and uploads every chunk's errors.
- gpu3: the host never wrote a log (fail-fast destroyed it after 6 min, $0.016); it is in `vast_bad_hosts.txt`.
- gpu4: `RES=720` gave a height of 1280.064 px and every chunk failed (`env.sh` rounded the scale to 4 digits). Fixed and checked locally.
- gpu5: `npm ci` failed on that host. It is now retried 3 times.
- gpu6, gpu7: the video was made but lost. The poller reads the last 300 log lines and the base64 dump pushed `==DONE==` and the file list out of that window. The box now repeats both every 15 s and dumps only files under 300 KB.

Not shown here: any tuning of the grade against the reference sheet. Frames still look warm and orange; the sunlit-saturated target is not met.
