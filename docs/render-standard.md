# Render standard

Every render that will be measured, compared or kept as evidence follows one standard, so two renders differ only by
what was changed on purpose. Statements are marked **Documented** (the ReaScript reference in the REAPER SDK header,
`reaper_plugin_functions.h`) or **Tested** (REAPER 7.86 x64 on Windows 11, 2026-11-15).

## The standard

| Setting | Value | Why |
|---|---|---|
| Format | WAV, 32-bit float (`wav32f`) | peaks above 0 dBFS survive, and no rounding enters the samples |
| Sample rate | 44.1 kHz, the same as the project | no resampling in the render |
| Channels | 2 | |
| Bounds | explicit start and end (`RENDER_BOUNDSFLAG` 0) | the length doesn't depend on where items end |
| Tail | none unless asked, then `tail_ms` past the end | the length is always end minus start plus the tail |
| Dither and noise shaping | off (`RENDER_DITHER` 0) | they add noise that differs between renders |
| Postprocessing | all off (`RENDER_NORMALIZE` with the flag 4<<16) | normalization, limiting, fades, trimming and padding change levels and length |
| Speed | offline, full speed | the render doesn't depend on the audio device or on real time |
| Load delay | `fx_delay` above 0 whenever a non-Cockos instrument is in the project (5 s was enough in the tests) | samplers rendered silence when the render started before their samples loaded |
| Process | a new REAPER process that renders through `reaper/mps_render.lua`, after the project's tempo is applied, then waits 3 s and quits | rendering at once used 120 BPM, and quitting at once after a render with Kontakt crashed the process |

`render.configure` in the bridge sets all of these and reads them back. Format, sample rate, channels, start and end
are arguments, `tail_ms` and `fx_delay` are optional, and the rest is fixed.

## What `mps render` records

`mps render` reads the saved project before rendering, since the separate render process loads exactly that file. It
writes a record next to the first expected file (`<name>.render.json`), or where `--manifest` says, with

- the project's path and SHA-256
- the render settings found in the project, and how they differ from the standard
- the length the bounds and tail imply, used to check each file when `--seconds` isn't given
- every plugin with the binary found for it and the version that binary declares, and REAPER's version
- the process outcome (exit code, time, any dialog that ended it)
- each file's format, length, peak, RMS, the RMS of its last 100 ms (whether it ends in silence or cuts something
  short) and its SHA-256

A render counts as `ok` only when the process exited with code 0, every file checks out and the settings match the
standard, including a load delay when an instrument plugin is present. `--allow-nonstandard` accepts other settings, and the record still lists the differences.

## Variants and overwrites

A render writes over its target without asking. Measurement variants are often made by copying a saved project's text
and changing a few lines (mutes, bypasses, the render path), which the bridge can't do in one call. Three things went
wrong that way (**Tested**, REAPER 7.86):

- **An inherited render path.** A copy keeps the source's `RENDER_FILE`. Variants rendered from such copies wrote over
  the source version's render, and a project saved under a new name through the bridge still pointed at the render of
  the project it came from until `render.configure` ran again.
- **A relative render path.** With a `RENDER_FILE` written relative to the working folder of the command, the file
  never appeared where `--expect` looked, which was the same relative path from that working folder. Where REAPER
  wrote it wasn't checked. A relative path has no base that both REAPER and the command are sure to share, so it is
  refused.
- **A relative media path.** An item whose `FILE` was relative to the source project's folder couldn't be found from
  a copy saved elsewhere, and the render process stopped at REAPER's missing file dialog.

So `mps render` checks the saved project before starting (`render.preflight`), and refuses with nothing deleted when:

| Check | Refused |
|---|---|
| Render path | `RENDER_FILE` is relative |
| Render path against `--expect` | the project renders to a file that `--expect` doesn't name |
| Media | an item's file exists neither at its path (a relative one taken from the project's folder) nor in the project's folder under the same name |
| Existing target, without `--overwrite` | always |
| Existing target, with `--overwrite` | its render record names another project, or there is no record, unless the file is named in `--replace` |
| Read-only target | always, even when named in `--replace` |

- **Ownership.** It comes from the record written next to the file (`<name>.render.json`), or from the record of this
  render (`--manifest`, or the one next to the first expected file) when that record's checks list the file.
- **Absolute project path.** Records keep the project's absolute path, so the comparison doesn't depend on the working
  folder. A record from before this change may hold a relative path, which is compared from the current working
  folder. When it doesn't match, the overwrite is refused, which errs on the safe side.
- **Relative media.** Media written as relative paths are listed in the record (`relative_media`), so a project that
  only works from its own folder is visible before it is copied.

When writing a variant as text, make every `FILE` path absolute against the source project's folder, give the variant
its own absolute `RENDER_FILE`, and pass that same file to `--expect`. To protect a reference render or a preserved
version, mark it read-only (`attrib +R` on Windows).

## How the settings appear in a saved project

**Tested**, by setting each value through the API, saving, and reading the `.rpp` text. The render dialog showed the
same values.

| Project line | Holds |
|---|---|
| `RENDER_FILE` | the directory and the file name, joined when the name has no wildcards |
| `RENDER_FMT` | an unknown first field, the channels and the sample rate |
| `RENDER_1X` | the speed in the first field. 0 is "Offline render, full speed" in the dialog. Other values weren't mapped |
| `RENDER_RANGE` | the bounds flag, start, end, tail flag and tail in ms |
| `RENDER_STEMS` | `RENDER_SETTINGS` |
| `RENDER_QDELAY` | `RENDER_DELAY`, written only when it is set |
| `RENDER_DITHER`, `RENDER_NORMALIZE` | the API values in the first field |
| `<RENDER_CFG` | the format as base64, on the next line |
| `SAMPLERATE` | the project sample rate in the first field |

The speed has no documented API key (Documented, by its absence from the `GetSetProjectInfo` list). New projects
started at offline full speed, and a project with any other value is reported as off the standard.

## Exit code 0xC000000D

**Tested** with `poc/p11_exit_matrix.py` (data kept outside the repository). Each case is one track, four notes and
4 s rendered twice in a new process with `-renderproject`, then the same project opened in a new process and closed
with its window's close message, without rendering.

| Case | `-renderproject`, twice | Opened and closed |
|---|---|---|
| empty project, Tone Generator (JS), ReaSynth, Tone Generator with ValhallaVintageVerb | 0 | 0 |
| Kontakt 8 with no instrument | 0xC000000D | 0 |
| Kontakt 8 with Evolution Indie Rock | 0xC000000D | 0 |
| Ample Guitar SC (VST3), EZbass (VST3 and VST2), Omnisphere | 0 | 0 |

The same Kontakt project rendered from a script in a new process and then quit through REAPER's Quit action also
ended with 0xC000000D, so the failure isn't specific to `-renderproject`. It happens when the process quits right
after a render with Kontakt loaded.

| Kontakt project, rendered from a script | Exit code | File |
|---|---|---|
| quit at once | 0xC000000D | identical to the `-renderproject` render |
| all plugins removed, 3 s wait, then quit | 0 | identical |
| 3 s wait, then quit, three times with Evolution and twice empty | 0 every time | two of the three identical, one different (not kept, likely round robin) |

Windows recorded the crashes as `BEX64` in `ntdll.dll` at the same offset, which only says the process was ended by a
failure check, not which module caused it. It didn't record every crash, so the Application log can't confirm a run.

So `mps render` renders from a script and waits 3 s before quitting (`--settle`), and any other exit code than 0 is
still reported as an abnormal exit. `--mode renderproject` keeps the old way for comparison.

## Rendering from a script

**Tested.** Two more things went wrong in the first version of the script, and both are now handled.

- When a script given on the command line starts, the project's tempo isn't applied yet. A 90 BPM project read 120
  BPM at that moment and 90 a second later, and a render started at once played the MIDI at 120 BPM, with notes every
  0.5 s instead of every 0.667 s. The earlier tests in this file used 120 BPM projects, which hid it. The script now
  waits until the project is the current one and a second has passed, and records the tempo and the length of the
  first quarter note it renders with. `mps render` fails a render whose quarter note doesn't match the saved tempo
  (REAPER reports the tempo itself rounded to three decimals). Rendered this way, the 90 BPM project was identical to
  its `-renderproject` render.
- Loading a project with Kontakt and a load delay marked it as changed, so Quit asked whether to save, and the render
  process was ended at that dialog after writing the file. The script now opens an empty project without the prompt
  before quitting, which drops the change in memory and leaves the file as it was.
- A render process shares `reaper.ini` with the REAPER the user works in, and writes it when it quits. It recorded its
  deleted empty project as `lastproject`, as its only open tab (`projecttab1` with `projecttabs=1`), in the recent
  list and once as `faultyproject`, so the next REAPER started normally, with "open last project on startup" or "open
  last project tabs", stopped at an error dialog that couldn't open the file. The REAPER in use overwrites those keys
  when it quits normally, so the dialog came back after that REAPER was ended by killing it, which writes nothing, and
  the render process was the last to write. `mps render` now reads `lastproject` and the open tabs before starting the
  process and, once the process has ended, however it ended, puts `lastproject` back, puts the tabs back when the
  render left a temporary project among them (keeping none that is temporary), and drops the recent entries and the
  `faultyproject` that name one. The record's `reaper_ini` says what was put back.
- Each REAPER process checks its plugin folders when it starts. The check usually ends before its window shows, but on
  one machine with about 2.5 GB of memory free its window, "Scanning VST plugins...", stayed up long enough for the
  dialog watch to end several renders before they began. No plugin file had changed, so it wasn't a real rescan.
  `mps render` now counts that window as progress. A scan whose window stays up more than 300 s in a row
  (`SCAN_LIMIT`) still ends the render, with its own error, and the overall timeout applies as well.

## Waiting for samples to load

**Documented.** `RENDER_SETTINGS` flag 16<<16 delays the start of a render by `RENDER_DELAY` seconds, "to allow FX to
initialize and load samples". `render.configure` sets both when `fx_delay` is above 0.

**Tested.**

- With `-renderproject` the process shows a countdown titled "Render Queue Delay" before rendering. With 1 s, the
  process took about 1 s longer and the file had the expected length.
- Rendering from a script, the same dialog instead asks for the delay with an empty field and OK. Left empty and
  confirmed, the process took about 28 s longer than with the field filled in. `mps render` fills in the project's own delay before confirming.
- After that answer the countdown follows ("Render will begin in:", with "Render now" and "Cancel"), titled "Render
  Queue Delay". Once, with a sustained Omnisphere patch rendering at 48 kHz, it was listed right after it was created,
  with an empty title, and the render was ended as if by an error. `mps render` now also takes an untitled dialog as
  the countdown when it has that text and both buttons (`COUNTDOWN_LABEL` and `COUNTDOWN_BUTTONS`), and only then. The
  overall timeout still applies.
- Without a delay, Ample Guitar SC and EZbass (VST3 and VST2) rendered pure silence, in both runs. With 5 s they
  sounded. Kontakt with Evolution rendered the same notes without a delay, but the rule applies to every non-Cockos
  instrument, since a sampler that loads late could also drop only the first notes, which no silence check catches.
- The delay didn't change Kontakt's exit code.
