# Shot cards: one per beat tag

`studio/tale.py` tags every row and uses the card for the first picture of that row (`CARD`). A row may refuse with `camera_why='...'`.
Numbers: (R) measured on our reference films, (J) our judgement. Lens in mm, sizes as in `auto_direct`.

| tag | sizes (first is used) | lens | move | holds | joins the next by | goes wrong when |
|---|---|---|---|---|---|---|
| establish | WS, HIGH, EWS, MWS | 18-28 (R) | push | 1.4-3 s (R) | glide or match | the person is too small to read |
| scale | HIGH, WS, EWS, MWS | 18-28 (R) | push | 1.4-3 s | glide | nothing near the lens, so no depth |
| action | MS, MWS, WS, TWO, CU | 35-50 (R) | push | 1-2.5 s | on the movement | the hands leave the frame |
| reaction | MCU, CU, MS, TWO | 40-60 (R) | push | 1.3-2 s | hard cut | the same face twice in a row |
| explanation | MS, MWS, TWO, MCU, CU, OTS | 35-60 | push | 2-3 s | glide over the parts | words name a thing not shown |
| prop_focus | CU, ECU, MCU, MS | 50-85 (R) | push | 1-2 s | into the thing | the thing is smaller than a third of the frame |
| payoff | MWS, WS, HIGH, EWS | 24-35 | pull | 2-3 s | to the first picture (loop) | it repeats the answer's pose |

Key information stays at least 1 s (J, after `Vincentwei1021/video-shotcraft`, Apache-2.0).
