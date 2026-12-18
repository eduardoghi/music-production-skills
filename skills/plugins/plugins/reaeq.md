# ReaEQ (REAPER)

Observed with the `VST: ReaEQ (Cockos)` that ships with REAPER 7.86 x64 (`reaeq.dll`, whose render records show no
version of its own).

## Setting a gain through the host parameter

The normalized value of a band's gain isn't linear in dB, with 0.5 at 0 dB. To reach a given gain, search the value
(bisection on `fx.set_param`) and read the text the plugin returns after each set, rather than computing it.

## Band types are in the state

The type of a band (shelf, band, low pass and so on) isn't a host parameter. The frequency, gain and width are, and
their names follow the type (`Freq-Low Shelf`, `Gain-High Shelf 4`). To get a type the default bands don't have
without the interface, write it into the state (`fx.state_get`, change the bytes, `fx.state_set`).

The layout, read from states of this version:
- 8 bytes of header, two little-endian 32-bit integers. Every state read held 33 and 5, which match the size of a band
  and the number of bands.
- Then one record of 33 bytes per band, from byte 8. Band 4 starts at byte 107.

| Offset in the band | Size | Holds |
|---|---|---|
| 0 | int32 | type |
| 4 | int32 | 1 when the band is on |
| 8 | double | frequency in Hz |
| 16 | double | gain as a linear factor (1.0 is 0 dB) |
| 24 | double | width in octaves |
| 32 | 1 byte | 1 in every state read, meaning unknown |

- After the bands come 32 bytes of global settings, which weren't decoded.
- Setting a band's frequency through the API changed only its 8 frequency bytes.
- A ReaEQ added with `fx.add` has five bands. They are a low shelf at 100 Hz, bands at 300 Hz and 1 kHz, a high shelf
  at 5 kHz and a high pass at 100 Hz that is switched off, and the parameter names say so (`Freq-Band 2`,
  `Freq-High Pass 5`).

A peaking band written this way (type 8, the gain as a linear factor, the width in octaves converted from Q by the RBJ
formula with the digital correction, `BW = 2/ln2 * asinh(1/(2Q)) * sin(w0)/w0`) reproduced an RBJ peaking biquad
computed outside REAPER to numerical precision, on noise rendered at 48 kHz. Check the match at another sample rate
before relying on it there.

## Type codes

White noise went through band 4 set to each type from 0 to 9, at 2.1 kHz with the other bands at 0 dB, rendered at
48 kHz, and the response is the ratio of the output and input spectra.

| Code | Measured at 0 dB gain | Named in a new ReaEQ |
|---|---|---|
| 0 | flat | low shelf |
| 1 | flat | high shelf |
| 3 | low pass, −3.65 dB at its frequency, −12.9 dB an octave above | |
| 4 | high pass, −3.65 dB at its frequency, −13.5 dB an octave below | high pass |
| 6 | notch, −55 dB at its frequency | |
| 7 | band pass, 0 dB at its frequency, about −3 dB an octave either side | |
| 8 | flat | band |
| 2, 5, 9 | flat | not identified |

Types that only act through their gain read flat at 0 dB, so this test can't tell them apart. Every state written this
way read back identical.

## An automated band gain that didn't match its value

Observed once, in REAPER 7.86 x64 with this ReaEQ inserted by `fx.add` after an amp simulator. Band 2 was left as
type 8 (band), moved to 1.7 kHz with a width of 1.5 octaves, and its `Gain-Band 2` was automated with `envelope.set`.
- **Values written.** The envelope points used the normalized values that `fx.set_param` had shown as the intended
  gains, 0.5 for 0.0 dB, 0.3359 for −3.5 dB, 0.2109 for −7.5 dB and 0.1777 for −9.0 dB.
- **Values applied.** Rendered against the same project with ReaEQ bypassed, a flat envelope at 0.5 raised the third
  of an octave around 1.7 kHz by 6.3 dB (4.9 dB at 1.4 kHz, 5.2 dB at 2 kHz), where 0.0 dB was meant. A passage written
  at 0.1777 (meant −9 dB) came out about 2 dB down once the effect of a simultaneous return level change was taken out.
- **Read back.** `fx.params` at the edit cursor showed the envelope's value in the same scale as `fx.set_param` (−3.0
  dB for 0.3555 in a passage written at 0.3359), so reading back looked right while the render didn't.
- **Cause.** Not confirmed. The envelope may store this plugin's parameter in another scale than the normalized one,
  but that wasn't checked. Other ReaEQ parameters and other envelope writers weren't tested, so this isn't known to hold
  for every ReaEQ automation.
- **What worked.** The same cut automated on FabFilter Pro-Q 4 (VST3, gain normalized as 0.5 + dB / 60) landed within
  0.1 dB of the intended −9.0, −7.5 and −3.5 dB on render.

Check any automated effect parameter by render, against a render with the effect bypassed or with the envelope flat,
before trusting it. Reading the value back doesn't show what the plugin applied.

## A Butterworth low pass

Type 3 with a width of 1.876 octaves at 2.1 kHz gives Q 0.7071 by the RBJ formula that converts octaves to Q. At
48 kHz, the rate of the project, the renders and the scipy design, its response matched a 2nd-order Butterworth within
0.006 dB (0.001 dB mean) from 100 Hz to 12 kHz. The width that gives Q 0.7071 depends on the frequency and the sample
rate, so compute it again for others.

A rendered keyboard part passed through it and the same filter applied outside REAPER differed only by float rounding
(worst sample 9e-16, relative residual −352 dB) once the last 50 ms were left out. Nearly every differing sample sat
in the last 10 ms, the default fade REAPER gave the audio item's end, and with that edge the residual was −68 dB.
