# Archetype Cory Wong X (Neural DSP)

Observed in REAPER 7.86 on a sampled clean guitar DI, measured over one bar. The manual wasn't read for this note.

- Every section is a host parameter, about 150 named ones. `Amp Type` and `Cab Type (Unlinked)` take `Funk`, `Clean`
  and `Snob`, with `Snob` as the default and `Amp/Cab Linked` off. The compressor `The 4th Position Comp` starts on.
- The default chain scoops the mids. Measured as shares of the energy from 80 to 4800 Hz, the DI had 27% from 300 to
  600 Hz and 19% from 600 to 1200 Hz, and the default Amp Snob chain (compressor off, Bright on) had 12% and 7%.
  Switching sections off one at a time showed where it happened. The amp alone took those bands to 6% and 7% and put
  45% above 2.4 kHz, and the default cabinet (ribbon microphone) alone kept the lows and cut nearly everything above
  1 kHz. Bright and the EQ section only moved energy between the lows and highs.
- The `Clean` amp with its cabinet was darker still, with 69% below 300 Hz.
- A spectral centroid close to a reference hid that scoop, since lows and highs averaged out. Compare band shares.
- The amp brought the crest factor from about 20 dB on the DI to about 13 dB.
- With the amp and cabinet sections on, a doubled stereo DI (left-right correlation 0.19) came out nearly mono (0.91)
  with the `Clean` amp, so a doubling made before the plugin is lost. Make the width after it.
- With every section off except `Doubler Active`, the output had a left-right correlation near 0, and the attacks of
  the two sides were about 9 ms apart (`Doubler Spread` 6.00 ms, the default).
- REAPER crashed twice (access violation in ntdll) when a new project tab was opened right after a tab holding this
  plugin or Archetype Tim Henson X was closed. Keep a long batch resumable and restart REAPER when the bridge goes
  quiet. The cause wasn't isolated further.

## Parameter names and one clean setting

Observed on the version its state records (`pluginVersion="1.0.1"`, the binary carries no version resource) in
REAPER 7.86.
- The plugin reported 2,233 host parameters. The first 150 or so are its controls, and the rest are MIDI CC slots
  (`MIDI CC 0|0` and on).
- `Amp Type` picks among three amps whose controls carry their own names, `D.I. Funk Console` (Funk),
  `The Clean Machine` (Clean) and `The Amp Snob` (Snob). The cabinet follows the amp when `Amp/Cab Linked` is on.
- Pre-amp sections are `The Postal Service` (an envelope filter), `The 4th Position Comp` (on by default),
  `The Tuber` and `The Big Rig Overdrive`. Post sections are `The 80s Chorus`, `Delay-y-y` and `The Wash` (a reverb
  with a shimmer switch). In the default state the chorus, the delay and the reverb were off, as were the two drives.
- The Clean Machine has `Volume` (32% by default), `Bright`, `Bass`, `Middle`, `Treble`, `Presence` and `Output`, with
  no separate gain. As on a combo without a master volume, `Volume` should be what sets the drive, but its effect wasn't
  measured on its own here.
- The Clean Machine at `Volume` 60% with the linked cabinet (`Ribbon 121` on the left channel, the default) and the
  compressor on came out much darker from 3.2 to 6.4 kHz than a distorted reference guitar at the same loudness, and
  with a stronger pick attack. That belongs to this amp, cabinet and microphone, not to the plugin
  as a whole.
