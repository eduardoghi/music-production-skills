# ReaDelay (REAPER)

Observed with the `VST: ReaDelay (Cockos)` that ships with REAPER 7.86 x64. The manual wasn't read for this note.

## Host parameters

A default instance has one tap. Its parameters carry the tap number in their names.

| Name | Default text |
|---|---|
| `Wet` | -6.0 |
| `Dry` | +0.0 |
| `1: Enabled` | ON |
| `1: Length (time)` | 0.0 |
| `1: Length (musical)` | 2.00 |
| `1: Feedback` | -inf |
| `1: Lowpass` | 20000 |
| `1: Hipass` | 0 |
| `1: Resolution` | 24 |
| `1: Stereo width` | 1.00 |
| `1: Volume` | +0.0 |
| `1: Pan` | 0.000 |

- The texts carry no units. `Wet`, `Dry`, `1: Feedback` and `1: Volume` read as dB, `1: Length (time)` as ms and the
  filters as Hz.
- REAPER's own `Bypass`, `Wet` and `Delta` follow, so two entries are named `Wet`. In the version tested, the first
  match was the plugin's own `Wet`. Prefer the index checked on the installed version, and confirm the result on a
  render.
- `Dry` reached `-inf` with the normalized value 0. A search on the displayed text can't reach `-inf`.

## A single echo on a send

With `1: Length (musical)` at 0, `1: Length (time)` at 100, `Dry` at `-inf`, `Wet` at 0 dB and the feedback left at
its default, the return held one echo, which a render placed 100 ms after the dry voice. How the time and musical
lengths combine when both are set wasn't tested, so set the one not in use to 0 and confirm the delay on a render.
