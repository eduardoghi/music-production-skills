# Ample Guitar LP

Sampled electric guitar, from the same maker and engine as Ample Guitar SC (`ample-guitar-sc.md`, which has the
keyswitch map and the raw-signal settings). Everything here is from version 4.1.0 (VST3) in REAPER 7.86, observed
by render unless it says "Manual". The manuals are `Main Panel Manual-AGLP.pdf` and `Settings and CPC Manual.pdf`.

## Pitch bend doesn't follow the MIDI channel

The test held C3, A3 and F#4 on strings 5, 3 and 2 (no open-string pitches) and sent a full bend only on the channel
of the A3. Bend range 2 bent a note 194 to 198 cents.

- `Poly Bender Tog` off bent only the lowest sounding note, the C3, whatever channel the bend came on. That matches
  the manual ("only the lowest note is bent").
- `Poly Bender Tog` on bent all three notes together.
- `S-Bend Mode` (whose tooltip says "advanced bend method") changed neither result.
- MIDI Guitar Mode (below) changed neither result. It moves notes to strings but doesn't keep bends apart.
- The tooltip in the binary says the Poly Bender is also what lets an open string bend.

So one instance can't bend one string while another holds. What worked was one instance for the notes that don't
bend, with no bend events at all, plus one instance per string that bends, holding only that string's notes that sound
while its bend is off centre, with that string's bends and `Poly Bender Tog` on. The instances sat in a folder whose
parent track held only the amp chain, so the chain got their sum (REAPER's folders, in the `reaper` skill). The folder
fed the amp the same level as one instance, and each bent string followed its bend while the others held, where a
single instance had left the bent note flat.

## MIDI Guitar Mode is a global preference

- MIDI Guitar Mode, MIDI Channels and Invert (Settings, MIDI) aren't host parameters and aren't in the plugin state.
  The binary names `midiGuitarMode`, `midiGuitarChannel`, `midiOut` and `midiExportMode` next to the keys of the
  preferences file `Documents\Ample Sound\AGLP\Configs\AGLP_info.xml`.
- Adding `<VALUE name="midiGuitarMode" val="true"/>` to that file turned the mode on for the instances of a render
  run in a new process. The same A3 on different channels then sounded on different strings (darker on the thicker
  ones), where without the mode it sounded the same on every channel. With only that key, channel 1 was the highest
  string. The format of `midiGuitarChannel` wasn't found.
- Being global, the setting changes every project that uses this guitar, including renders of older candidates whose
  notes all sit on channel 1. In the mode those notes were played as if on the highest string, and lower pitches came
  out wrong. Keep a copy of the file and put it back after the test.
- Neither loading nor closing instances rewrote the file in these tests.

## Legato slide

The Legato Slide keyswitch is `E0` (MIDI 28). A low velocity keeps the position (Manual).

- A slide of 2 semitones down (G4 to F4) reached the destination within 58 ms of the destination note. Velocity 30 and
  120 gave the same arrival.
- A slide of 5 semitones down (G4 to D4) after a low-velocity `E0` played no destination note. The start note ended
  and nothing else sounded.
- Poly legato (Manual: start notes on several strings slide by the same interval) with A3 and E4 sliding to G3 moved
  only the A3. The E4 kept its pitch, with `Open Str First` off.

## Sample libraries

- The state is XML (`<AEG_STATE>`) after a 16-byte header, with every parameter as
  `<Parameter Name=… Value=… Index=…>`. `<DBName Value="AGLPBg"/>` names the sample set, and `<Tune-Path>` ends in the
  same suffix. The sets are `AGLPBg` (bridge pickup, the default), `AGLPNk` (neck), `AGLPBt` (both) and `AGLPFg`
  (fingerstyle), and the factory presets mark them `Lib="Bridge"`, `"Neck"`, `"Neck+Bridge"` and `"Finger"`. Which
  sets are installed shows in the library folder, one group of `<set>-<n>.ascf` files each.
- Replacing `AGLPBg` with `AGLPFg` in both places, an edit of the same length, and loading the state into a new
  instance switched the set. The state read back said `AGLPFg`, and the render changed.
- Against Bridge, the Finger set is darker, with a similar attack, a slower decay and the same timing.
- Because it sustains longer, a whole part on Finger came out louder than on Bridge with the same MIDI. Lower the
  input of any amp after it to keep the same drive.

## Timing

With the default `M-Start Time` of 35 ms, lone notes reached within 3 to 20 dB of their peak 13.5 to 14.5 ms after
the note-on (Bridge, no amp). An Evolution guitar in Kontakt (Strawberry) took 5.5 to 6.3 ms on the same notes, so
the Ample sounds about 8 ms later than it. Measure such offsets on lone notes (the `audio-verification` skill,
Comparing versions).

## Parameters

The host sees 2306 named parameters in 4.1.0 (the amp, effect and MIDI CC blocks are most of them). Not every
setting from the Settings panel is one of them, and some settings live only in the state, such as
`Vel Sensitivity`, `Cycle Mode Switch` and `Max Voices`.

| Name in the API | What it does |
|---|---|
| `Bend Range` | 1 to 12 semitones, normalized as (n − 1) / 11, default 2 |
| `Poly Bender Tog` | Off bends only the lowest note, on bends every note and open strings |
| `S-Bend Mode` | Tooltip says advanced bend method; no effect seen on held notes |
| `M-Start Time` | Global sample start time, default 35 ms (Manual: how much of the pick onset each sample skips) |
