# TAL-Chorus-LX (TAL-Togu Audio Line)

Observed as VST3 in REAPER 7.86 on Windows. The binary carries no version resource and the version wasn't recorded
otherwise. The manual wasn't read for this note.

## Host parameters

`Volume`, `Dry / Wet`, `Stereo`, `Chorus 1`, `Chorus 2` and `Compatible with version <= 1.3.1`, then REAPER's own
`Bypass`, `Wet` and `Delta`.
- `Volume` and `Dry / Wet` show their text on a 0 to 10 scale, 5.00 by default, so the default mix is half and half.
- `Stereo` showed 10.00 by default.
- `Chorus 1` starts on and `Chorus 2` off, each a switch shown as 1.0000000 or 0.0000000.

## What it did on one part

With both choruses on and the default mix and width, on a stereo distorted guitar part (measured on the partials of
its sustained notes, as in `references/modulation-and-smoothness.md` in the `audio-verification` skill), the pitch of
the left and right channels moved in opposite directions, as a stereo chorus with opposite phases on each side does.
The level of the partials oscillated more, and the image became much wider (far lower correlation between left and
right from 1 to 3 kHz).

Its modulation is periodic. In a modulation spectrum that kind of chorus can show a peak at the rate of its LFO, which
a random, tape-like wobble doesn't.
