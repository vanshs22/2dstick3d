# rea-video forensics of the three references (real run)

Tool: rea-video decompose (offline, Apache-2.0). Verdict per shot is a confidence-scored guess, not proof.

## Train, 54.2 s
33 shots. Verdicts: ai_video 32, cg_3d 1

| shot | time | verdict | motion |
|---|---|---|---|
| 001 | 00:00.000-00:00.800 | ai_video 39% | dynamic |
| 002 | 00:00.800-00:01.533 | ai_video 39% | dynamic |
| 003 | 00:01.533-00:02.400 | ai_video 52% | dynamic |
| 004 | 00:02.400-00:03.800 | ai_video 46% | dynamic |
| 005 | 00:03.800-00:05.167 | ai_video 52% | dynamic |
| 006 | 00:05.167-00:07.300 | ai_video 53% | dynamic |
| 007 | 00:07.300-00:09.533 | ai_video 41% | dynamic |
| 008 | 00:09.533-00:11.900 | ai_video 40% | dynamic |
| 009 | 00:11.900-00:14.567 | ai_video 53% | dynamic |
| 010 | 00:14.567-00:16.533 | ai_video 44% | dynamic |
| 011 | 00:16.533-00:18.433 | ai_video 42% | dynamic |
| 012 | 00:18.433-00:20.000 | ai_video 41% | dynamic |
| 013 | 00:20.000-00:22.367 | ai_video 53% | dynamic |
| 014 | 00:22.367-00:23.800 | ai_video 47% | dynamic |
| 015 | 00:23.800-00:24.833 | ai_video 59% | dynamic |
| 016 | 00:24.833-00:26.300 | ai_video 63% | dynamic |
| 017 | 00:26.300-00:27.667 | ai_video 41% | dynamic |
| 018 | 00:27.667-00:29.000 | ai_video 46% | dynamic |
| 019 | 00:29.000-00:30.867 | ai_video 60% | dynamic |
| 020 | 00:30.867-00:32.567 | ai_video 43% | dynamic |
| 021 | 00:32.567-00:34.167 | ai_video 38% | dynamic |
| 022 | 00:34.167-00:35.767 | ai_video 51% | dynamic |
| 023 | 00:35.767-00:36.933 | cg_3d 47% | dynamic |
| 024 | 00:36.933-00:38.633 | ai_video 61% | dynamic |
| 025 | 00:38.633-00:39.733 | ai_video 49% | dynamic |
| 026 | 00:39.733-00:41.133 | ai_video 50% | dynamic |
| 027 | 00:41.133-00:43.133 | ai_video 41% | dynamic |
| 028 | 00:43.133-00:44.667 | ai_video 59% | dynamic |
| 029 | 00:44.667-00:46.133 | ai_video 51% | dynamic |
| 030 | 00:46.133-00:47.767 | ai_video 50% | dynamic |
| 031 | 00:47.767-00:50.333 | ai_video 59% | dynamic |
| 032 | 00:50.333-00:51.933 | ai_video 44% | dynamic |
| 033 | 00:51.933-00:54.100 | ai_video 64% | dynamic |

## Car on tracks, 84.0 s
25 shots. Verdicts: ai_video 15, cg_3d 9, still_motion 1

| shot | time | verdict | motion |
|---|---|---|---|
| 001 | 00:00.000-00:19.900 | ai_video 60% | dynamic |
| 002 | 00:19.900-00:22.033 | ai_video 66% | dynamic |
| 003 | 00:22.033-00:23.933 | cg_3d 70% | dynamic |
| 004 | 00:23.933-00:26.333 | cg_3d 46% | dynamic |
| 005 | 00:26.333-00:27.967 | ai_video 65% | dynamic |
| 006 | 00:27.967-00:37.200 | ai_video 43% | dynamic |
| 007 | 00:37.200-00:41.167 | ai_video 60% | dynamic |
| 008 | 00:41.167-00:42.300 | ai_video 60% | dynamic |
| 009 | 00:42.300-00:44.433 | ai_video 58% | dynamic |
| 010 | 00:44.433-00:50.600 | ai_video 57% | dynamic |
| 011 | 00:50.600-00:57.100 | ai_video 55% | dynamic |
| 012 | 00:57.100-01:00.333 | ai_video 69% | dynamic |
| 013 | 01:00.333-01:01.267 | ai_video 46% | dynamic |
| 014 | 01:01.267-01:03.567 | ai_video 45% | dynamic |
| 015 | 01:03.567-01:04.433 | cg_3d 35% | dynamic |
| 016 | 01:04.433-01:06.367 | ai_video 54% | dynamic |
| 017 | 01:06.367-01:12.300 | ai_video 44% | dynamic |
| 018 | 01:12.300-01:15.967 | ai_video 44% | dynamic |
| 019 | 01:15.967-01:17.067 | cg_3d 62% | dynamic |
| 020 | 01:17.067-01:18.467 | cg_3d 54% | dynamic |
| 021 | 01:18.467-01:19.667 | cg_3d 62% | dynamic |
| 022 | 01:19.667-01:21.467 | cg_3d 57% | dynamic |
| 023 | 01:21.467-01:22.400 | cg_3d 62% | dynamic |
| 024 | 01:22.400-01:23.067 | cg_3d 57% | dynamic |
| 025 | 01:23.067-01:23.933 | still_motion 76% | planar |

## Scientist, 40.1 s
7 shots. Verdicts: ai_video 5, cg_3d 2

| shot | time | verdict | motion |
|---|---|---|---|
| 001 | 00:00.000-00:07.433 | ai_video 54% | dynamic |
| 002 | 00:07.433-00:14.733 | ai_video 41% | dynamic |
| 003 | 00:14.733-00:20.633 | ai_video 47% | dynamic |
| 004 | 00:20.633-00:23.700 | cg_3d 45% | dynamic |
| 005 | 00:23.700-00:28.633 | ai_video 41% | dynamic |
| 006 | 00:28.633-00:35.900 | cg_3d 49% | dynamic |
| 007 | 00:35.900-00:40.000 | ai_video 52% | dynamic |

## What I learn from it
1. Almost every shot is judged ai_video (train 32 of 33, car 15 of 25 plus 9 cg_3d, scientist 5 of 7). The references are most likely AI-generated video with a 3D-render look, not Blender renders. So the target is a look, not a mesh budget: soft key light, deep atmospheric haze, shallow depth of field, rich saturated palette, high-detail props, motion blur.
2. cg_3d verdicts cluster in the car clip's last third (shots 19-24) and two scientist shots: those are the cleaner, flatter, more toy-like 3D stretches. Use them as the target for what our Blender/three.js can honestly match.
3. Pacing: train median shot 1.6 s (33 shots); car has long holds (19.9 s, 9.2 s, 6.5 s) between fast bursts; scientist holds 3-7 s. Our shot plan should mix a few long holds with fast insert runs.
4. Every shot is flagged dynamic (camera or subject always moving), except one planar still_motion at the car clip's end. No static locked-off shots: keep camera drift on all shots.
5. The train clip carries a single animated sticker, 20.1-23.7 s, lower right. Captions are not burned in (text list empty), so subtitles are a separate layer.
6. Consequence for the Blender and kit builds: exact geometry realism has diminishing returns; depth haze, lighting, DOF, blur, and prop detail carry the look. Next work follows that order.

Limit: verdict confidence is 35-76 percent, so treat counts as a lean, not a fact. VLM/OCR extras were not installed.