# ReaComp (REAPER)

Observed with the `VST: ReaComp (Cockos)` that ships with REAPER 7.86 x64. The manual wasn't read for this note.

## Host parameters

| Name | Default text |
|---|---|
| `Threshold` | +0.0 |
| `Ratio` | 4.00 |
| `Attack` | 3.0 |
| `Release` | 100 |
| `Pre-comp` | 0.00 |
| `Lowpass` | 20000 |
| `Hipass` | 0 |
| `Dry` | -inf |
| `Wet` | +0.0 |
| `RMS size` | 5.0 |
| `Knee` | 0.0 |
| `Auto Make Up Gain` | 0 |
| `Auto Release` | 0 |

- The texts carry no units. Read `Threshold`, `Dry`, `Wet` and `Knee` as dB and `Attack`, `Release`, `Pre-comp` and
  `RMS size` as ms.
- The list also has `resvd`, `SignIn`, `AudIn`, `Filter Preview` and a few legacy and metering entries, then REAPER's
  own `Bypass`, `Wet` and `Delta`. Two entries are named `Wet`, the plugin's in dB and REAPER's mix, shown as 100. Pick
  the parameter by index or by its first match, not by name alone.
- The normalized values aren't linear in the shown units. To reach a value, search it with `fx.set_param` and read the
  text back, as for ReaEQ.
