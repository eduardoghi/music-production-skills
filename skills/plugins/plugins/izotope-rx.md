# iZotope RX 12 (modules and Audio Editor)

Repair and noise reduction. Observed on RX 12 Advanced 12.1.1 (the VST3 modules and the Audio Editor) in REAPER 7.86
x64 on Windows 11, on a voice with added pink noise and 60 Hz hum.

## Modules in REAPER

- Host parameter changes took effect only once the module's window had been opened. Before that, `fx.set_param` left
  the value as it was. With the window open the value changed, but the reply of the set still showed the previous
  one, so pause and read the parameter list again.
- Voice De-noise reduced noise and hum with its defaults.
- Spectral De-noise with no learned profile and `Adaptive learning` off damaged the voice more and removed less noise
  than with `Adaptive learning` on.
- De-hum with its defaults (learning off, `Base frequency` Free) left the signal unchanged.
- RX 12 Spectral Editor, the ARA module, showed "Spectral Editor ARA is not available for this host" in REAPER and
  rendered digital silence.
- `fx.state_get` read the state of every module. Writing it back wasn't tested.

## De-ess

Observed on the RX 12 De-ess VST3 (12.1.1) in REAPER 7.86, set with its window open.

- The host sees `Algorithm` (`Classic De-ess` by default), `Threshold` (−12.00), `Cutoff freq` (2500.00),
  `Spectral shaping` (50.00), `Spectral tilt` (0.00), `Speed` (`Fast`), `Absolute Mode` (Off), `Output ess only`
  (Off) and `Global bypass`, then REAPER's own `Bypass`, `Wet` and `Delta`. The texts carry no units.
- On a lead voice with `Cutoff freq` at 5000, `Threshold` −20 also lowered the whole 8 and 16 kHz octaves markedly
  against `Threshold` −6, not only the sibilant peaks. Measure the octaves above 8 kHz on the render along with
  the 5 to 10 kHz peaks before keeping a setting.

## Audio Editor without the mouse

- Its menu bar is a native Win32 menu, so items run by `WM_COMMAND` with ids read through `GetMenu`, `GetSubMenu` and
  `GetMenuItemID` (send `WM_INITMENUPOPUP` for each submenu first).
- The ids change with the editor's state, as when a file is open, so resolve the item by its menu path right before
  sending it. An id read in another state ran a different module.
- `Modules > Render > <module>` applies the module with its last settings, without opening its panel. The window title
  gains `*` when the file has changed. With default settings, Voice De-noise gave the same result as the plugin.
- `File > Open...` and `File > Save As...` open standard dialogs that took the full path by `WM_SETTEXT` on the file
  name edit. `Save As` kept the source's format.
- Closing a changed file asks `Save Changes` with Yes, No and Cancel.
