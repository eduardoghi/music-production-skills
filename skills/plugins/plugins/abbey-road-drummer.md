# Abbey Road 60s and 70s Drummer (Native Instruments)

Observed in Kontakt 8.14.1 in REAPER 7.86, with the Full versions of the 60s Early and Late kits and the 70s Open and
Tight kits. Loading them is in `plugins/kontakt.md`. The manuals
(`Documentation` in each library) were read for the mixer and the effects. They don't print the default note map.

## Note map

Found by rendering notes 22 to 100 one at a time, 2.5 s apart, and by counting the notes the library's own MIDI grooves
use per file type (files named Toms, Hat Closed, Hat Open, Cym, Snare and so on).
- 36 kick and 38 snare center in all four kits. 41, 43, 45 and 47 are toms, but their pitch order differs between kits,
  so measure them.
- Crashes and rides spread over 49, 52, 55 and 57 (crashes) and 51 (ride), again different per kit.
- The hi-hat has many notes. 42 and 92 to 97 are closed strokes with a hard attack, and 76 to 80 open progressively.
  76, the first open stage, sounds like a loose closed hat.
- Leave a few seconds between notes in such a sweep, since a tom's tail rings into the next note's window.

## The mixer presets process the sound

- Each kit opens with a mixer preset (for example Funk or Soul), shown in the MIXER panel at the top left. The mixer
  page has a convolution reverb, an EQ, a bus compressor, tape saturation and a transient shaper per channel, which
  presets can turn on.
- Each kit's `Snapshots` folder has an `INIT` snapshot. Loaded into an empty Kontakt through the Load dialog, it showed
  MIXER INIT. The mixer page itself didn't appear in that view of the instrument, so INIT was judged by measuring the
  same test notes against the default preset. The default presets changed the pieces markedly (on the 60s Early kit
  the toms rang less than half as long), while the hard, short kicks stayed the same in INIT, so those are the samples.
- To compare the libraries' own sounds, start from INIT.

## The state

- With a kit loaded, the state holds no readable text (no preset or effect names as plain text or UTF-16) and no zlib
  stream. Its encoding wasn't worked out, so settings weren't changed through the state, which doesn't mean they can't
  be. Until then, keep one saved state per configuration.
