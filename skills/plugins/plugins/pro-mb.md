# FabFilter Pro-MB

Observed on version 1.3.3.29 (VST3) in REAPER 7.86 x64, set through `fx.set_param` by the text each parameter shows.
Points marked "Manual" come from FabFilter's online help and weren't measured here.

## Host parameters

- The instance reports 291 parameters. Each band has `Band N State`, `Low Crossover`, `High Crossover`, `Low Slope`,
  `High Slope`, `Dynamics Mode`, `Threshold`, `Range`, `Ratio`, `Attack`, `Release`, `Knee`, `Lookahead`, `Level`,
  `Pan`, side chain settings, `Stereo Link` and `Solo/Mute State`.
- **Defaults.** Every band starts as `Unused`, with `Compression`, `Threshold` −18.00 dB, `Range` 0.00 dB, `Ratio`
  `4.00:1`, `Attack` and `Release` at 20 %, `Knee` 24.00 dB, `Lookahead` 1.000 ms, crossovers at 30 Hz and 30 kHz,
  and slopes of 24 dB/oct. Globally, `Processing Mode` is `Dynamic Phase` and `Lookahead Enabled` is `On`.
- `Band N State` took `Enabled` by text, and the band then acted between its two crossovers.
- `Ratio` reads as text like `4.00:1`, so a search on the displayed number has to drop the `:1`.

## Behavior

- Manual. The sign of `Range` sets the direction. In `Compression`, a negative range compresses downward and a
  positive one upward, and the range caps the gain change.
- Manual. `Dynamic Phase` only introduces phase changes when a band actually changes gain. Without gain processing
  the phase response is flat, and the mode itself adds no latency or pre-ringing. `Linear Phase` adds latency and can
  pre-ring, and `Minimum Phase` adds no latency but leaves static phase changes at the crossovers.
- Manual. Lookahead, enabled globally, adds 20 ms of latency, plus more for `Linear Phase` and for oversampling. With
  lookahead off, no oversampling and `Dynamic Phase` or `Minimum Phase`, the plugin runs without latency.
- A band that cuts before a compressor can also change how much that compressor works, depending on its detector,
  side chain and settings. Judge it at matched loudness with the whole chain (A cut frees level, in
  `references/mix-processing.md` of the `audio-verification` skill).
