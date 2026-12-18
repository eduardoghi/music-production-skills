# Revoice Pro 5 (Synchro Arts)

Timing and pitch transfer from a guide to a dub (APT), and generated doubles (Doubler). Observed on version 5.1.32 on
Windows 11, the standalone program with the `Revoice Pro Link` VST3 (ARA) in REAPER 7.86 x64. How REAPER handles ARA
is in the `reaper` skill (ARA plugins).

## Getting the audio in

- With `Revoice Pro Link` on a track, its window asks to start the program while Revoice Pro isn't running. Started
  separately, the program opened a document named after the REAPER project.
- In `Capture Only` mode, the Link window's `Capture Audio` button sends the selected item's audio. That button is a
  native child window, and a posted `WM_LBUTTONDOWN` and `WM_LBUTTONUP` pressed it. UI Automation didn't see the
  Link's controls. Select the items in REAPER first (action 40182).

## Driving the program

- The menu bar is native, so its items run by `WM_COMMAND` to the main window, with ids read from `GetMenu`. Some
  items end in a space (`Tracks > Match: Use Selected Track as Guide `).

| Menu item | ID |
| --- | --- |
| Tracks > Match: Use Selected Track as Guide | 32901 |
| Tracks > Match: Use Selected Tracks as Dubs | 32902 |
| Tracks > Doubler: Use Selected Track as Input | 32903 |
| File > Export Audio... | 32779 |
| Window > Script | 32802 |

- Read the ids again on another build instead of trusting this table.
- A track is selected by a click on the empty part of its header, and the track commands act on the selected track.
  The header and the buttons of the `New Process` window are native child windows that took posted clicks. Posting
  to a control is safer than sending, since a control that opens a popup menu blocks a `SendMessage` until the menu
  closes.
- `New Process` shows the process (`Match Timing / Pitch / Level` for APT, or `Doubler`), the range, a `Presets`
  menu, the guide and dub tracks and the output. `Create New Process` adds an output track named `<dub> [OUT]`.
- The `Presets` button opens a popup menu (`Recent`, `Factory`, `User`, `Shared`), and choosing from it wasn't done
  without the mouse.

## What the processes did

- APT with the default preset followed the guide's timing, kept the dub an octave below the guide, and also copied
  the guide's level contour, which raised the dub's overall level.
- The Doubler made a copy of the dub slightly late, with small changes of timing and pitch.
- With `Output` on `Automatic`, a second process went to the output track of the first one. Exporting that track then
  wrote the sum of both regions, so give each process its own output track or subtract the known one.

## Exporting

- `Export Audio...` opens a standard save dialog with a list of tracks that have check boxes, which pywinauto's
  `ListViewWrapper.check` ticks, and nothing is exported until one is ticked. The track name is added to the file
  name, and the file starts at the range's start, not at zero.

## The Script window

- `Window > Script` runs Lua 5.4 with Revoice functions (`SelectScriptDocument`, `GetTrackCount`, `CreateProcess`,
  `SetProcessValue`, `ExportRegion` and others) that have no public documentation. Writing the script edit with
  `WM_SETTEXT` and posting a click to `Run` works, and the output edit reads back.
- Calls with missing or wrong arguments closed the program, and the script saw an empty document rather than the one
  linked to REAPER. It wasn't used for processing.
