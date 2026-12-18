# Auto-Tune Pro (Antares)

Pitch correction. Observed on version 11.0.0 (VST3) in REAPER 7.86 x64 on Windows 11, on a mono harmonic test tone
with known pitch deviations. How REAPER handles ARA is in the `reaper` skill (ARA plugins).

## With ARA in REAPER

- Added with `fx.add`, it came up with ARA on and in Graph mode.
- With ARA, renders came out unchanged on the left channel and silent on the right, in Auto mode and in Graph mode
  with no edits, whatever the retune speed or scale. That held for a separate render process and for a render inside
  the instance after its window had been open. Graph mode with edits wasn't tested.

## Without ARA

In a copy of the project without the ARA lines, with the parameters set again there, the output was stereo and every
setting below acted as named.

- `Correction Mode` Auto, `Scale` Chromatic, `Retune Speed` 0 put steady notes on the semitone. A note with a ±30 cent
  vibrato centered 25 cents sharp lost most of the vibrato but jumped to the next semitone where it passed 50 cents.
- A higher `Retune Speed` left part of the deviation at the start of each note.
- `Scale` and `Key` move notes to the nearest note of that scale (a C sung 40 cents flat went to B in D major).
- `Flex-Tune` left larger deviations partly uncorrected and still corrected a small one.
- Graph mode with no edits passed the signal unchanged.

## Parameters and state

- The host sees 185 parameters, among them `Correction Mode`, `Scale`, `Key`, `Retune Speed`, `Humanize`,
  `Flex-Tune`, `Natural Vibrato`, `Formant Correction` and the Harmony Player (`HP ...`). Unused slots read `n/a`.
- `Key` offers both `D` and `Db`, so match the whole displayed text when searching values, not its start.
- The state (`vst_chunk`) holds an XML `SessionChunkData` that records whether it was bound to ARA when saved.
