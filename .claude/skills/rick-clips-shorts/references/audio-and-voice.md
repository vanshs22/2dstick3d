# Audio and voice-over

## Voice-over: the member's own recording, or a TTS with the member's own key
- **Ask which one** before any voice work: (a) the member records the script (any phone or mic; a quiet room; WAV or
  MP3), or (b) a text-to-speech service the member already pays for, with the member's OWN key (ElevenLabs, OpenAI,
  Google, Azure or another). This skill ships no voice and no key. Never use a paid service without the member's OK,
  and say what a full build will cost first (samples of one line before the full read).
- **Never change the speed of a voice.** Every voice plays at its original pace with its natural pauses: no TTS speed
  setting other than the default, no `atempo`, rubberband or pause-cutting that speeds up the read. Only loudness and
  trimming the silence before the first and after the last word (`scripts/prep_voice.py`). If the Short runs long,
  cut words from the script; never squeeze the audio.
- **Words-to-length:** measure the member's pace once (`align_words.py` prints words/s; most narrators read 2.5-3.2
  words/s) and fit the script by word count: 45 s at 3.0 words/s = 135 words.
- **Voices:** one narrator voice per series, chosen once and kept. Never clone a real person's voice without their
  consent.
- **Script for TTS:** write numbers as words ("nineteen thirty-nine" if the service misreads digits), keep the script
  file as the source of truth, never change the script text silently; ask.
- **Pronunciation:** names and product words get misread. Respell them only in the text sent to the TTS, keep the script
  spelling, and let `align_words.py --script` map the timings back to the script spelling (it reports how many words
  matched).
- **Tail artifacts:** some TTS models add a cut-off burst at the end; listen to the last second, trim it if present.
- **Keys:** the member keeps the key in their own environment variable or a file outside the Remotion project (Remotion
  loads the project's `.env` into the render browser). Never print, copy or echo a key, and never ask for it in chat:
  ask the member to set it themselves and tell you the variable's name.

## Word timings (free, local)
`scripts/align_words.py VOICE --script script.txt --out vo/timings.json` runs faster-whisper on the CPU (no key, no
upload). The first run downloads the speech model (~0.5 GB). If under 80% of the script words match, the recording and
the script differ: ask the member which is right.

## Music: the member's own licensed files, or none
- Ask: (a) a track the member holds a license for (a library subscription, a track they bought, their own music), or
  (b) no music. Never download music from the web for the member.
- One continuous bed per Short, steady pulse, little energy in the 300-3000 Hz voice band. `scripts/finish.py --music`
  sets it **16 LU under the voice** (about 12 LU under in the gaps), ducks it while the voice talks and fades it out at
  the end. An inaudible bed is a common mistake: if the member says "add music" after hearing it, lower `--music-under`
  to 12-14.
- Check the license of every track; even a licensed library track can draw an automated content claim. If a library
  draws claims on the channel, stop using it.
- Match the bed's mood to the story (a serious story wants a serious bed, not generic chill).

## SFX: the member's own files, synthesized ones, or none
- Story SFX only, on the exact word (6-8 per 20 s): a door, a pop, an impact, a click on a number, a thud, ticking.
  No whoosh on every camera move, and no whooshes in the first ~10 s.
- **Heard but never loud.** At its cue an effect should add about **+0.5 to +2.5 dB** over the voice: level each one so
  its loudest 100 ms sits about 1 dB under the speech level. Effects only +0-3 dB over the voice read as "buried";
  +4-6 dB read as "too loud". Big hits (a burst, a cheer) go in the gaps between words.
- `scripts/finish.py --sfx FILE@SECONDS[@DB]` places an effect with its peak DB (default -8) relative to the voice
  peak; adjust per effect after listening (-6 for small clicks that vanish, -10 for long sustained sounds).
- Synthesized SFX are fine (deterministic, short fades at both ends, 48 kHz). Paid-library files only if the member
  holds the license.
- Verify when nobody can listen: compare the master and the voice RMS over 350 ms from each cue (review-checklist.md
  section 3).

## Master
`scripts/finish.py` makes ONE upload file: two-pass `loudnorm` to **-14 LUFS integrated, -1 dBTP**, AAC 48 kHz, the
picture's length. The picture ends ~0.7-1.0 s after the last word.
