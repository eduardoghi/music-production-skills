# Archetype Tim Henson X (Neural DSP)

Observed in REAPER 7.86 with the VST3, on a sampled clean guitar part. The manual wasn't read for this note, and its
plugin version wasn't recorded.

## The stored state

The state REAPER reads (`fx.state_get`) is 16 bytes of header and then XML text.
- Read as little-endian 32-bit numbers, the header held the length of the block minus 16, then 1, then the ASCII
  bytes `VC2!`, then the length of the XML in bytes. In a 5,635-byte state those were 5,619, 1, `VC2!` and 5,550.
- The 69 bytes after the XML end the block. They are 9 zero bytes, then a section that starts and ends with the text
  `JUCEPrivateData` and holds a `Bypass` entry, then 7 zero bytes. They weren't decoded further.
- The XML keeps the settings as attributes. `selectedAmp` picks the amp (0 acoustic, 1 rhythm, 2 lead), and each amp
  has its own attributes, such as `leadGain`, `rhythmGain`, `rhythmBass`, `rhythmTreble`, `rhythmPresence` and
  `rhythmChannel`. The compressor's amount is `compCompression`.

## Editing it

Only edits that keep the length were tested, replacing one attribute value with another of the same number of
characters (`selectedAmp="2"` with `selectedAmp="1"`, `rhythmGain="0.5"` with `rhythmGain="0.3"`). With six such
edits, `fx.state_set` read the state back identical and the renders changed as intended (below). An edit that changes
the length would at least have to update both lengths in the header, which wasn't tried.

The edits were made in the state so a chain could be built while the REAPER instance was short of memory. Whether the
host parameters reach the same settings wasn't checked.

## What the settings did

On one clean fingerpicked passage, with an EQ left flat after the plugin:
- The rhythm amp with gain 0.3 and its tone controls at 0.5 put the spectral centroid at 1,274 Hz, where the
  reference was near 480 Hz.
- Bass at 0.8, treble and presence at 0.2 and `compCompression` at 0.8, in one render, brought it to 557 Hz, and the
  crest factor from 9.3 to 8.9 dB. The tone and the compressor changed together, so their shares weren't separated.
- On a distorted passage with the lead amp, lowering `leadGain` from 0.2 to 0.1 raised the centroid from 1,454 to
  1,590 Hz and the crest factor from 9.5 to 10.3 dB. Less gain didn't make it darker.

REAPER crashed when a new tab was opened right after closing a tab holding this plugin (see
`archetype-cory-wong-x.md`).
