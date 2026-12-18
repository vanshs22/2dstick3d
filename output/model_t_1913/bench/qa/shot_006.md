# QA bench_shot_006: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| camera | partly_out | fail | worker: screen x -0.03..-0.03 y -0.22..1.38 |  |

## measured

- camera/shot: ECU lens 97.5 f/1.8 purpose: detail: The first experiment was small: a flywheel magneto, moved down a line.
- image/clip_hi: 0.0% pixels clipped to white
- image/clip_lo: 0.5% pixels crushed to black
- image/flat: luminance std 0.193
- image/empty_region: 36% of the frame is flat / empty
- image/palette: sat 0.66 warm 1.00