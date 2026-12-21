# FabFilter Pro-C 3

Observed on version 3.0.2.54 (VST3) in REAPER 7.86 x64, through `fx.params` and `fx.set_param`. Nothing was rendered
with it yet, so this covers the host parameters only. Style descriptions are in FabFilter's online help.

## Host parameters

- The instance reports 240 parameters.
- **Defaults.** `Style` `Clean`, `Threshold` −16.00 dB, `Auto Threshold` Off, `Ratio` `3.50:1`, `Knee` +7.35 dB,
  `Range` +60.00 dB, `Attack` 0.725 ms, `Release` 100.0 ms, `Auto Release` Off, `Lookahead` 0.000 ms, `Character`
  Off, `Wet Gain` 0.00 dB, `Dry Gain` −INF dB, `Auto Gain` On and `Mix` 100.0 %.
- **Parallel compression.** `Dry Gain` starts at −INF dB, so the dry signal is out until it is raised. `Mix` also
  blends the processed and unprocessed signal. Which of the two suits a test better wasn't compared.
- **Auto Gain** starts on. With it on, a change of threshold or ratio can also change the output level, depending on
  the material and how much the compressor works (not measured here). Control Auto Gain explicitly and match the
  loudness by measure before comparing settings.
- **Style order.** Stepping `Style` from 0 upward showed Clean, Versatile, Smooth, Punch, Upward, TTM, Op-El,
  Vari-Mu, Classic, Opto, Vocal, Mastering, Bus and Pumping. Read the text back after each set.
- `Ratio` reads as text like `3.50:1`, so a search on the displayed number has to drop the `:1`.
