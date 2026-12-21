# FabFilter Saturn 2

Observed on version 2.1.3.15 (VST3) in REAPER 7.86 x64, set through `fx.set_param` by the text each parameter shows.
The style families come from FabFilter's online help.

## Host parameters

- The instance reports 1,091 parameters. Most of them are MIDI sources and modulation slots, so look the rest up by
  name.
- `Num Active Bands` sets the number of bands, shown as `1`, `2` and so on.
- Each band has `Band N Style`, `Drive`, `Dynamics`, `Feedback Amount`, `Feedback Frequency`, `Bass`, `Mid`,
  `Treble`, `Presence`, `Mix`, `Level`, `Pan`, `Enabled`, `State`, `Crossover Frequency` and `Crossover Slope`.
- **Defaults.** A new instance has one band with `Warm Tape` at `Drive` 20 %, then `Output Gain` at −1.00 dB and
  `Processing Mode` on `Minimum Phase`.
- **Style order.** Stepping `Band 1 Style` from 0 upward showed the styles in the order Subtle Tube, Clean Tube, Warm
  Tube, Broken Tube, Subtle Tape, Clean Tape, Warm Tape, Old Tape, American Tweed Amp, American Plexi Amp, British Rock
  Amp, British Pop Amp, Smooth Amp, Crunchy Amp, Lead Amp, Screaming Amp, Power Amp, Subtle Saturation, Gentle
  Saturation, Heavy Saturation, Subtle Transformer, Gentle Transformer, Warm Transformer, Smudge, Breakdown, Foldback,
  Rectify and Destroy. Read the text back after each set rather than reusing positions on another version.

## Bands

- **Confirmed by render.** With two bands, `Band 1 Crossover Frequency` at 700 Hz and `Band 1 Level` at −20 dB,
  pink noise came out about 18 dB lower below 250 Hz, 5 dB lower at 700 Hz and unchanged above 2 kHz. So band 1 is
  the lowest band, and its crossover is its upper edge. The slope was the default 24 dB/oct.
- A split in `Minimum Phase` mode turns the phase around the crossover, so subtracting the split version from an
  unsplit one measures that phase change as a large residual even where the magnitude spectrum barely moves. Compare
  such versions by their spectra (`references/mix-processing.md` in the `audio-verification` skill).

## Level and drive

- How much a style changes the sound depends on the level reaching the plugin as well as on `Drive`, so the same
  setting does different things on another source or after another gain stage. Measure each setting on the signal it
  will process, at matched loudness.
- A band's `Mix` below 100 % blends the processed and dry parts, and the total level can drop where the style filters
  or shifts the phase of its part. That was seen with an amp style. Match the loudness again after changing `Mix`.
