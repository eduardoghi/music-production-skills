# SpectraLayers (Steinberg)

Observed with SpectraLayers used by a person on one guitar stem, with the results exported as files. REAPER's
scripting API has no ARA access (see Known limits in the `reaper` skill), so an agent works with what is exported or
drives the standalone (below).

- **Unmix Components.** The manual for version 13 describes two layers, tonal and noise. The processing produced
  three, Tonal, Noise and Transient, as 32-bit float stereo WAVs aligned with the input. Their sum reproduced the stem
  at −138.8 dB, so the split loses nothing and the layers can be used as targets.
- **What each layer held.** The pick's highs were in Transient, and separation noise dominated all layers above
  8 kHz. Tonal plus Transient below 8 kHz worked as the target for a guitar chain.
- **Pitched content in Noise.** A dense rhythm centred on one pitch showed up in Noise and not in Tonal. It looked like
  a quiet saturated guitar, but a second guitar built on it was refuted once the approved guitar went through the same
  separators. Treat it as a hypothesis to test, not as a part.

How to use the layers to locate a mismatch is in `references/separated-stems.md` of the audio-verification skill.

## Version 13.0.30 without the mouse

Observed on SpectraLayers Pro 13.0.30.460 on Windows 11, with pywinauto's UIA backend.

- **As an ARA effect in REAPER 7.86**, with no edits, it rendered its input unchanged.
- **Opening a file.** `SpectraLayers.exe -edit <file>` with the program already open handed the file to the running
  instance, which opened it in a tab, and the new process exited.
- **UI Automation.** The Qt interface is in the tree. The menu bar items expand into `MenuItem` entries, and the
  `Modules` menu lists every module (`Voice DeNoise...`, `Unmix Components...` and the rest). Invoking one opens its
  panel, whose `Apply <module>` button takes Invoke and whose fields are `Edit` elements. Selecting a module in the
  Modules list didn't open its panel.
- **Modules.** DeNoise asks for a noise profile first ("Register a noise profile first"), while Voice DeNoise
  processed with its defaults.
- **Exporting.** `File > Export Mixdown...` opens a standard Windows save dialog that ignored a path written with
  `WM_SETTEXT` and asked to replace the source file. Answer No. Typing the name with `WM_CHAR` into the name edit
  worked, and the file went to the folder the dialog showed. A Qt window for the sample format (24 bit int, no
  dither by default) follows. Its OK isn't in the UI Automation tree, and Enter posted to the window accepted it.
- **Closing.** Closing a changed project asks whether to update the source file ("Update <file> Files ?"). Answer No
  to keep the source as it was.
