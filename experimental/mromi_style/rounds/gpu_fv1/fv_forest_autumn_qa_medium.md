# QA forest_autumn_medium: FAIL (1 fail, 0 warn)

| stage | gate | status | why | fix |
|---|---|---|---|---|
| image | clip_lo | fail | 38.9% pixels crushed to black | raise ambient / fill; large black areas lose the subject |

## measured

- camera/shot: MWS lens 35.0 f/5.6 purpose: walking beat with understory and trunks around
- image/clip_hi: 0.0% pixels clipped to white
- image/flat: luminance std 0.135
- image/empty_region: 19% of the frame is flat / empty
- image/palette: sat 0.68 warm 0.94