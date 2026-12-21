# VocAlign 7 Pro (Synchro Arts)

Aligns the timing (and optionally the pitch) of a dub to a guide. Observed on version 7.0.4 (VST3 with ARA) in REAPER
7.86 x64 on Windows 11, with pywinauto's UIA backend. How REAPER handles ARA is in the `reaper` skill (ARA plugins).

## Before it does anything

- Until it is activated, its window shows a license key prompt and its ARA render is digital silence. Check that the
  window opens without that prompt before trusting a render.
- The host sees only bypass, wet and delta. Track roles, capture and the alignment settings are reached only through
  the window, and the captured data is saved inside the project.
- A track with no role renders its input unchanged.

## Aligning without the mouse

- Put one instance on the guide track and one on the dub track. Every instance window lists all tracks that have one.
- In UI Automation each track row has an `Edit` with the track name, a `Capture` button with the Invoke pattern, the
  `S` and `M` buttons, and a role selector that is a `ComboBox` with the ExpandCollapse and Value patterns.
- Expanding a role selector opens a popup window titled `VocAlign` whose entries are `MenuItem` elements. They were
  `No assignment` and `Set as Guide`, plus `Dub track (<guide track>)` once a guide was set. Invoking an entry sets
  it, and the selector's Value reads it back. The popup closed between separate scripts, so expand and invoke in the
  same run.
- `Capture` needs the clips selected in REAPER. Selecting every item with REAPER's action 40182, sent as `WM_COMMAND` to
  the main window, and then invoking `Capture` on the guide row and on the dub row captured both.
- After the capture the dub row shows `Time`, `Pitch`, `Transpose` and `Formant`, with `Original` and `Output` lanes.
  The defaults were Time 0 ms and Pitch 2.0 %.
- Sometimes expanding a role selector opened no popup, and sometimes invoking an entry raised a COM error although the
  entry was set. Bring the plugin window to the front before expanding, hide and show it with `fx.show` when no popup
  appears, and trust the selector's Value rather than the result of the invoke.
- After several calls the UI Automation tree shrank to the window's frame and host buttons. Hiding and showing the
  plugin window with `fx.show` brought the controls back.

## Pitch matching

- The dub row's `Pitch` is the pitch Max Difference of the side panel, the deviation from the guide that is allowed
  (Loose to Tight). In UI Automation it is a `Slider` after the text `Pitch`, with the RangeValue pattern from 0 to 15.
- The side panel's pitch page has a `Match pitch` switch, which was off by default. With it off, Pitch at 2 % and at
  15 % left the dub's notes at the same pitch.
- Setting Pitch to 0 % through RangeValue made the dub's pitch follow the guide's contour, with the octave between them
  kept (the target mode read `Nearest Octave`). Whether that write also turned `Match pitch` on wasn't checked, so read
  the switch before rendering.
- The side panel works on the selected track. Selecting it in the panel's track list took a real click, since posted
  mouse messages and UI Automation focus didn't select it.
- With the guide track muted, `mps render` of the project gave the aligned dub. Measure the result as described in
  `references/vocal-takes.md` of the audio-verification skill (Placing the take), since the output is time-stretched.

## When the dub sings something else

Observed in one session on 7.0.4 with Pitch 15 % and Time 0 ms, on a dub that sang one line with its own rhythm and
melody against the guide. These are results from that recording, not limits of the plugin.
- The median offset against the guide fell from 68 to 19 ms over the part, while in that line the output was
  shifted by up to 810 ms against the unprocessed dub, compressed up to about four times in places, and held one
  waveform cycle repeated exactly for up to about 1 s.
- The pitch also changed there although Pitch was at its loosest. Elsewhere it moved by about 10 cents.
- Leave lines that don't follow the guide out of the alignment, or check each one against the unprocessed dub
  (`references/vocal-takes.md` in the `audio-verification` skill, Artifacts of alignment and tuning tools).
