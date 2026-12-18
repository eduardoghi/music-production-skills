# RePitch 2 Standard (Synchro Arts)

Pitch, level and timing editing of a vocal. Observed on version 2.0.109 (VST3 with ARA) in REAPER 7.86 x64 on
Windows 11, with pywinauto's UIA backend. How REAPER handles ARA is in the `reaper` skill (ARA plugins).

- Until it is activated, its window shows a license key prompt over the editor. It still analyzed the audio (notes and
  a detected scale showed behind the prompt), but its render was digital silence.
- Activated and with no edits, the render differed slightly from the input, so the plugin resynthesizes even when
  nothing is changed. Compare its output with renders of the same unedited setup, not with the source file.
- The host sees only bypass, wet and delta. Macros, scale, formant shift and note edits live in the window, and the
  analysis is saved inside the project, which grows by megabytes.

## Macros

- The macro selector at the top is a `ComboBox`. Expanding it lists `High Pitch Vocal`, `Low Pitch Vocal`,
  `Normal Pitch Range` and `User` as `MenuItem` elements, and `User` expands to the macros saved by the user.
- The button to the right of the selector opens `Macro Settings` in a separate window of the host process. Its
  sliders (`Center notes` 0 to 100 %, `Drift` −200 to 200 %, `Shift formants` in cents) take values through the
  RangeValue pattern. `Save` opens a standard `Save Preset As..` dialog, whose name edit takes a value through UI
  Automation.
- Its `Pitch range` and `Snap using` selectors didn't open through UI Automation and took a real click. `Snap using`
  offered `No Snapping`, `Selected Scale` and `Measured Scale`, and the selected scale is the one in the side panel
  (`Chromatic` by default).
- A macro acts only on selected notes, and choosing it opens a `Macro processing` confirmation that clears earlier
  edits. With nothing selected, or with that confirmation not answered, the render came out with no edit and the undo
  arrow stayed grey. A real click in the note area, Ctrl+A and a real click on `Continue` applied it.
- After a macro, an `Automatic scale detection` notice offered to apply a detected scale. Leaving it alone kept the
  scale chosen in the side panel.
