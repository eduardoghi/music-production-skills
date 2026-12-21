---
name: reaper
description: Drive REAPER from an agent through this repository's bridge and the mps command line, to build projects, write MIDI with a channel per note, load plugins, save and restore their state, and render in a separate process with checked files. Use when creating, editing or rendering a REAPER project, when a plugin's state must be kept or compared, or when a render needs to be trusted as evidence.
---

# REAPER through the mps bridge

A Lua script inside REAPER answers typed commands sent as files, and the `mps` command line sends them and renders.
It never runs Lua code sent in a request. What each statement rests on, and what was measured, is in
`docs/poc-results.md` and `docs/reaper-investigation.md`. Measured on REAPER 7.86 x64 and Windows 11.

## Setup

The bridge and the command line live in a checkout of this repository. Run `mps` with `uv run --project <checkout>`,
which keeps the current folder, so relative paths in arguments still point where you are.

```text
uv sync --project <checkout>
uv run --project <checkout> mps reaper install    # loads the bridge from Scripts/__startup.lua at every start
uv run --project <checkout> mps reaper start      # starts it in the REAPER already open
uv run --project <checkout> mps reaper call ping
```

`install` writes the checkout's path into `__startup.lua`, so move the checkout and the bridge stops loading.

## Calling commands

```text
mps reaper call <command> --args '{"...": ...}'
mps reaper call <command> --args-file args.json --out result.json
```

Every call prints JSON and exits with a code that says what happened.

| Code | Status | Meaning |
|---|---|---|
| 0 | `ok` | it ran |
| 1 | `error` | it ran and failed, or was refused, with the project unchanged unless the error says otherwise |
| 2 | | bad usage, such as invalid JSON |
| 3 | `not_started` | no bridge answered, or the request was withdrawn before it ran, so it can never run |
| 4 | `uncertain` | the bridge took it but didn't answer in time. Read the state back before repeating it |
| 5 | `expired` | it waited too long and was refused without running |

- Pass `--expect-project <path.rpp>` to any command that changes a project, so it is refused if another tab is in
  front.
- After `project.save` with a new `path`, the tab carries the new name, and a command sent with `--expect-project` and
  the old path is refused (`wrong_project`). When several versions are built in one tab, confirm the active project
  after every save under a new name (`ping` or `project.info`), and set every state a version depends on (mutes, sends,
  faders, effect states) explicitly for that version, rather than relying on the previous one having been undone.
- A later plain save writes to whatever the tab is called. Saving each version under its own name to render it, then
  saving the next changes, writes them over the project just rendered, and versions built from that file inherit them.
  After rendering a copy, save the tab back to the working file. The render record keeps the SHA-256 of the project it
  read, so comparing it with the file shows which projects changed after their render.
- The render settings of a copy travel back with it. Changing them with `render.configure` in a validation copy and
  then saving the tab back to the working file gives the working file the copy's `RENDER_FILE`. Configure renders
  after returning to the working file, or read that line back before rendering it.
- Each changing command is one undo step, and its answer says whether the project changed.
- With several REAPER instances open, pass `--instance`. `mps reaper instances` lists them with their heartbeat. A
  script that calls `mps.reaper.call` directly is pinned to one with the environment variable `MPS_REAPER_INSTANCE`.
- Run one client at a time on an instance. A client that builds projects in tabs assumes the tab it opened stays in
  front, and two clients on one instance made each other's calls fail with `not_found` on tracks the other had just
  added. Before starting a client, check that no earlier one is still running on that instance (its process, or its
  log), including one whose launching command was reported as failed or timed out.
- Use `--args-file` for large arguments such as plugin states, which reach 2 MB.

## Commands

| Command | Arguments | Answer |
|---|---|---|
| `ping` | | instance, bridge and REAPER versions, project |
| `project.new_tab` | | opens an empty tab, leaving the tab in use alone |
| `project.open` | `path` | opens it in a new tab, without prompts |
| `project.save` | `path` (optional) | saves, and with `path` the project takes that name |
| `project.close_tab` | `path` | closes the tabs holding that file, refusing one with unsaved changes |
| `project.info` | | tempo, sample rate, markers and regions, and tracks with their items, effects, sends, folder depth, color and channel count |
| `project.set_tempo` | `bpm`, `srate` (optional) | the values read back |
| `project.set_tempo_map` | `markers`, each with `time` and `bpm`, and optionally `num` with `den` (a time signature, which starts a new measure) and `linear` | replaces every tempo and time signature marker, then reads them back with their measure and beat |
| `track.add` | `name`, `index` (optional) | the track with its GUID |
| `track.set` | `track`, and any of `volume_db`, `pan` (-1 to 1), `mute`, `name`, `folder_depth` (REAPER's I_FOLDERDEPTH, 1 opens a folder, -n closes n levels), `main_send` (off for a track that must not reach its parent or the master), `channels` (even, 2 to 128), `color` ([r, g, b] or false) | the track read back, with `volume_db` |
| `track.move` | `track`, `index` (counted before the move) | the track at its new place |
| `send.add` | `track`, `dest`, `volume_db`, `mode` (`post_fader`, `pre_fx` or `post_fx`), `src_channel` (first channel of the stereo pair sent, 0 for 1/2, 2 for 3/4, for the outputs of a multi-output instrument) | the send read back |
| `marker.add` | `name`, `position`, `end` (makes it a region), `color` | the marker or region |
| `item.add_midi` | `track`, `start_qn`, `end_qn` | the item's GUID |
| `item.add_audio` | `track`, `path`, `position` (seconds) | the item's GUID and length, for re-amping a rendered DI through effect chains |
| `midi.write` | `item`, `notes`, `ccs`, `replace` | every note and event read back |
| `midi.read` | `item` | notes and events |
| `fx.add` | `track`, `name`, `position` (optional) | the effect's index, GUID and name |
| `fx.delete` | `track`, `fx` | |
| `fx.params` | `track`, `fx`, `contains` (optional) | index, name, normalized value, displayed text, identifier |
| `fx.set_param` | `track`, `fx`, `param`, `value` | value before and after, and the displayed text |
| `fx.show` | `track`, `fx`, `show` | opens or hides the plugin window |
| `envelope.set` | `track`, `points` (`time`, `value`, `shape`), and `fx` with `param` for an effect parameter | replaces the envelope's points and reads them back. Volume values are in dB, parameter values normalized. `target` `volume_prefx` writes the volume envelope that sits before the effects, for a level that has to change what a reverb or compressor receives. REAPER moves a track's fader level into a post-FX volume envelope when that envelope is first shown and leaves the fader at 0 dB. The bridge puts the fader back, so the fader and the envelope multiply. Read the fader again after creating envelopes with other tools. `points` must be a non-empty array, since the command doesn't clear envelopes. A request is checked in full before anything changes, and an envelope with automation items is refused. If the change fails midway, the error says whether the previous points came back, or whether the envelope was new and was left inactive. For the track volume envelopes (`target` `volume` or `volume_prefx`) the bridge refuses a point outside −150 to +6 dB, its own check in `mps_bridge.lua`, made before anything changes. It was met asking +8 dB on `volume_prefx`. Whether REAPER would hold more there, and the limits of other envelopes, weren't tested. Effect parameters take normalized values from 0 to 1 |
| `fx.state_get` | `track`, `fx` | `chunk` (the whole state, as REAPER's `vst_chunk` gives it), its `length` and the effect (`fx`) |
| `fx.state_set` | `track`, `fx`, `chunk` | whether the state read back identical |
| `fx.restore_fresh` | `track`, `fx`, `chunk`, `name` | writes the state into a new instance of the same binary, then deletes the old one |
| `render.configure` | `format`, `directory`, `pattern`, `start`, `end`, `srate`, `channels`, `tail_ms` and `fx_delay` (optional) | the settings read back and the files a render would write |

Tracks and items are named by GUID. `fx` is the effect's index on the track or its GUID. `name` in `fx.add` takes a
type prefix, such as `VST3:Kontakt 8` or `JS:`. `format` is `wav16`, `wav24` or `wav32f`.

## MIDI

- Notes are `{"start_qn", "end_qn", "chan", "pitch", "vel"}`, with times in quarter notes from the project start,
  `chan` from 0 to 15 (0 is MIDI channel 1) and `vel` from 1 to 127.
- Events are `{"qn", "status", "chan", "msg2", "msg3"}`. Status `0xB0` (176) is a controller, `0xE0` (224) a pitch
  bend with the low 7 bits in `msg2`, and `0xC0` (192) a program change.
- Times are stored in whole ticks, 960 per quarter note. REAPER truncates a fractional tick, so the bridge rounds.
  Expect a time to read back within half a tick.
- A channel per note is what lets an instrument pick a string per channel, as Evolution's Channel-Based Strings does
  (see the `plugins` skill).
- Rounding durations can leave a note ending one or two ticks after the same pitch starts again on its channel. It
  happened on 18 notes of one generated part and on 32 and 48 in raw transcriber output. End each note at the next
  start of the same pitch on the same channel, and make the script fail if an overlap is left.
- A chord generator that lets each chord overlap the next for legato hits the same trap on the notes the two chords
  share. In one pad part every chord ended 20 ms after the next began, the earlier note's note-off ended the new note
  of the same pitch, and a bar that repeated the chord went silent. Join a shared note into one note across the change
  when the part has no deliberate re-attack there, which a measure of the onset strength at the bar lines can tell.
  When the part does re-attack, end the earlier note before the new one starts.
- A pitch-bend curve built by interpolating between breakpoints ramps across every gap between two events on the same
  channel. A note that starts already bent, with no centre point before it, makes the curve slide from the previous
  bend on that channel, however long ago, and every note in between comes out out of tune. Give every bend event a
  centre point just before its first value, and check the written channel for any stretch off centre longer than the
  events meant.
- A keyswitch placed before the render start is lost, so the first note renders without its articulation. Start the
  render before the first keyswitch, or repeat the keyswitch inside the range.
- When the song's first downbeat isn't at 0 (it was at 0.62 s in one project), REAPER's bar grid is offset from the
  music, and MIDI imported at the project start lands that much early. Say the offset next to any exported `.mid`.

## Tempo maps

- Audio items follow beats by default. In one build, a tempo map set after the items stretched them (`PLAYRATE
  1.0059`, pitch kept), and the render no longer matched the source. Set the tempo map before adding audio, then
  render the project and compare it with the source files. With the map first, the render matched the source
  bit for bit except the default fades at the item edges.
- When the first downbeat falls after 0, a short first measure (a 1/4 measure at the tempo that fills the gap) puts
  the music's bar 1 on a measure line without moving the audio. The music's bar N is then measure N+1.
- **Precision.** Two maps built from the same beat grid can still place a note at slightly different times.
  - In one song, a project's map was written with times and tempos rounded to 4 decimals (71.2335 instead of
    71.23352…). The parts had been rendered under the map of a MIDI file, which holds integer microseconds per quarter.
  - The same quarter-note positions drifted apart steadily, to 112 µs (5.4 samples at 48 kHz) after 170 s.
  - Level and band energy stayed the same, but a noise-like part (a shaken tambourine) decorrelated, from 0.59 to 0.06
    along the song, since a shift of one or two samples is enough at those frequencies.
  - The same instrument and MIDI under the MIDI file's map repeated the earlier render sample by sample.
  - When renders of the same MIDI must match sample by sample, build every project from the same map without
    rounding, and keep the map that the approved renders used. Replacing a map after audio items are placed stretches
    them (above).
- **MIDI into a project with another map.** Convert the note times from seconds to quarter notes through the target
  project's own map, rather than through the map the MIDI came with. The map is in the `PT` lines (time in seconds,
  tempo, shape) of the project's `<TEMPOENVEX` block.
  - In one checkpoint, a bass source placed this way stayed within 0.08 ms of its approved render and within 0.09 dB
    of RMS per 4 bars.
  - It still didn't match sample by sample (residual of −14 dB), since each note is rounded to a tick (960 per
    quarter, about 0.9 ms at 71 BPM) and the two maps round differently.

## Volume automation

- **Ramps.** How a volume envelope moves between two points depends on its scaling mode (`GetEnvelopeScalingMode`,
  which the bridge uses to convert dB, and `VOLTYPE` in the .rpp) and on the point shape. The envelopes written here
  used fader scaling (`VOLTYPE 1`) and linear points, which don't follow a straight line in dB between distant points.
  For a ramp that had to match a dB-linear curve computed offline, a point every 10 ms along it worked. Renders
  matched those curves to −83 dB of residual, at worst −84 dBFS in a single sample. That spacing was validated in that
  project, not compared with others, so treat it as a working value rather than a requirement.
- **Effect parameter envelopes.** Confirm each one by render, against a render with the effect bypassed or the envelope
  flat. One envelope on a ReaEQ band gain, written with the normalized values `fx.set_param` used, applied 6 to 7 dB
  more than meant while reading the value back looked right (`plugins/reaeq.md`). The same automation on a VST3
  equalizer applied what was written.
- **Section changes.** Ramps linear in dB that end 20 ms before the downbeat let the new section's attack land at its
  new level. An eighth note worked for a percussive part and one beat for a sustained pad.
- **Folders.** A folder track's pre-FX volume envelope (`volume_prefx`) scales the sum of its children, return tracks
  inside the folder included, before the folder's own effects. It leaves an existing post-FX envelope alone, and the
  two multiply. A constant gain before linear effects such as EQ equals the same gain after them. A gain that moves
  doesn't have to, during short ramps and on transients, and it changes what any nonlinear effect (a compressor, a
  saturator) receives. One group with two EQs and ramps of an eighth note matched an offline version with the gain
  applied after the effects to −83 dB. Confirm that equivalence in a render for each case rather than assuming it.
- **Project text.** In the .rpp, `<VOLENV` is the pre-FX volume envelope and `<VOLENV2` the post-FX one. Stripping
  both from a diff shows whether anything else changed, but says nothing about the automation. Compare the envelope
  blocks on their own too, with their points, scaling and shapes, against what was meant to be written.
- **Closing tabs.** After a project full of plugins (FabFilter among them) was opened and saved under a new name,
  `project.close_tab` often refused it as having unsaved changes, even right after the save. The cause wasn't found.
  Write any record of the build before closing the tab, render from the saved file, and close the REAPER instance you
  started when the work is done.
- **Memory.** Those tabs stay loaded with every instrument and effect. After a dozen builds of a large project, one
  instance held 40 to 42 GB of private memory, and with that, some analysis scripts failed to allocate memory. Check
  the instance's memory between large batches of builds, and restart the instance you started once it grows.
- **A separate crash.** In the same session, one render process ended with exit code 0xC00000FD, which is
  `STATUS_STACK_OVERFLOW`, not a lack of memory. Its cause wasn't investigated. The same render succeeded after the
  instance was restarted, but that doesn't show the memory caused it.
- **Opening a heavy project or loading a plugin state.** REAPER stays busy for a few seconds, and the bridge's
  heartbeat looks stalled meanwhile. Wait for it before reading the instance as dead. Writing or loading a large plugin
  state, or adding an instance of a big sampler, can stall it for tens of seconds, and calls fail with "no live REAPER
  instance" while REAPER keeps running. Retry every few seconds for up to a few minutes. After a timeout or any such
  interruption, read the state back (`project.info`, `fx.state_get`) to see whether the previous command ran before
  sending it again. With little free memory, close tabs holding big instruments first.

## Consolidating approved parts

Once parts are approved, a checkpoint project keeps them safe and editable at once.
- The approved renders play, and each part's editable source (instrument, MIDI, automation) sits beside them, muted.
- The renders carry no automation of their own, so nothing is applied twice when the mix adds envelopes later.
- Check the approved tracks against their offline sum with the same gains (one checkpoint matched at −152 dB), and
  each source against its render, within that instrument's spread between renders. Sources that sit under another
  tempo map than the one their renders used can match in level and spectrum but not sample by sample (see Tempo
  maps). Render each source alone as well, since a shared render needs a longer load delay (see Rendering).
- Name the media after what they are and keep a note of where each render came from. When the project is archived,
  these are the files it needs (see the `project-archive` skill).
- A later checkpoint can start from the previous one. `project.open` on it and `project.save` with the new path left
  the earlier file byte for byte the same (SHA-256 before and after), so take that hash in the build script.
- Mute the reference stem that the new part replaces, then list from `project.info` the tracks with items that really
  play (not muted and with no muted folder above them). Compare that list with the parts meant to play, so no original
  part plays together with its rebuild.
- Bake the level into the approved render, so its track stays at 0 dB with no automation, and put the level on the
  source's fader. To confirm an envelope applies once, render the approved parts together, subtract the other parts'
  files and compare what remains with the approved file. It matched at −176 dBFS in one checkpoint.
- **Processing done outside REAPER.** It can be rebuilt editable. Filters go into ReaEQ bands written in the state or
  into a small JSFX, fixed gains go on faders, and gain curves go into volume envelopes with dense points. Test the
  filters on noise against their offline versions before building. What remains between the render and the offline
  mix then comes from how REAPER interpolates the envelopes, so judge it against that, not against a sample-exact
  match.
- **Fades at item edges.** The audio items in these projects carried REAPER's default fades of 10 ms at both ends
  (`FADEIN 1 0.01 ...` and `FADEOUT 1 0.01 ...` in each item), and their MIDI items had none (`FADEIN 1 0 ...`). Read
  those lines before comparing a render with the offline sum of its files. Where an item has a fade, leave out a
  window around that edge, including item ends inside the range (50 ms worked). One checkpoint read −53.7 dB against
  its sum, with a worst sample at −11.5 dBFS, and −152 dB without those windows. Where no fade is known, compare the
  whole range, since a trimmed window can hide a real difference at an edge.

## Editing a saved project as text

Projects are built through the API (see Known limits). The exception is a project the instance can't hold twice. A
project opened in the instance and then rendered in a separate process loads every instrument twice, so with about
3 GB of memory free one checkpoint carrying seven sampler instances was written as text from the previous checkpoint
and only rendered.
- Start from a copy of a saved project and change only the lines meant to change. Diff the result against its source
  and record the lines that changed. In that checkpoint they were the render path and three mute lines, besides the
  tracks added.
- Write numbers as plain decimals. A value computed with numpy and formatted with `repr` went into a fader line as
  `VOLPAN np.float64(1.807...) 0 -1 -1 1`. REAPER 7.86 read that volume as 0, so the track rendered silent, and when
  it saved the project it wrote `VOLPAN 0`. Convert to `float` before formatting, and read the edited lines back. A
  render that `mps render` rejects as silent can be a sign of this, among other causes (a muted track, a missing
  file, a wrong range).
- A copy keeps its source's render format, which sits in the `<RENDER_CFG` block as base64. On 7.86,
  `ZXZhdxgAAQ==` was WAV at 24 bits and `ZXZhdyAAAQ==` WAV at 32-bit float, which are examples from that version,
  not a format to write by hand. A project copied from a model saved at 24 bits rendered PCM_24, and `mps render`
  failed its check, which expects float. Set the format with `render.configure` before saving the model, and check
  the format of the rendered file (the manifest of `mps render` reports it).
- Keep every existing GUID. Objects added or copied need new ones, at least the track's `<TRACK {...}` line and its
  `TRACKID`, and each item's `IGUID` and `GUID`. A copy that keeps its source's GUIDs leaves two objects with one
  identity, which commands that name tracks and items by GUID can't tell apart.
- Nested objects carry identifiers of their own when present, such as `FXID` on each effect of a chain and `EGUID` on
  envelopes, both found in these projects. The tracks copied here had no effects or envelopes, so how REAPER treats a
  repeated `FXID` or `EGUID` wasn't tested. Giving them new values too is the cautious choice, also untested, and
  copying a track without them avoids the question.
- `MUTESOLO` holds the mute in its first field (1 is muted). `ISBUS` holds the folder state, with `1 1` opening a
  folder, `2 -1` closing one level after that track and `0 0` for a plain track.
- MIDI sits in each item's `<SOURCE MIDI` block, where `HASDATA 1 960 QN` gives the ticks per quarter note. Each event
  is a line `E <ticks since the previous event> <status> <data1> <data2>`, with the tick count in decimal and the
  three message bytes in two-digit hex. In `E 480 90 3c 64`, 480 ticks after the previous event, a note-on on channel
  1 plays note 60 at velocity 100. The block ended with an all-notes-off (`E <ticks> b0 7b 00`) at the item's end.
  Before writing new notes, regenerate the block's existing events with the same writer and compare them line by
  line. One writer reproduced 2,175 events exactly, with note-offs placed before note-ons at the same tick.
- Variants change `RENDER_FILE` and `RENDER_RANGE`, with the traps in `docs/render-standard.md` (Variants and
  overwrites).
- Confirm the result with a render, against the offline sum of the parts the project should play (see Fades at item
  edges above) and with the list of tracks that really play.

### Lines the bridge doesn't write

Observed in REAPER 7.86 (x64) on Windows. Write these lines into the saved file, then open it and save it again under
another name in REAPER and read the lines back, as with any text edit.
- **Hardware outputs.** `send.add` needs a destination track, so the bridge can't send a track to the audio device's
  outputs. In a track's chunk the send is a line such as `HWOUT 0 0 1 0 0 0 0 -1:U -1`, written after its `MAINSEND`
  line. Following ReaTeam's State Chunk Definitions (`github.com/ReaTeam/Doc`), the fields are the output index (0 for
  the first stereo pair, outputs 1 and 2), the send mode (0 is post-fader), volume, pan, mute, phase, the source
  channel, the pan law (`-1:U`, the default) and the automation mode. That line came back unchanged after REAPER opened
  and saved the file.
  - Guides and references that should be heard but never rendered can sit in a folder whose `main_send` is off and
    whose only output is that hardware send. With the guides playing, a render of the master came out identical to the
    instrumental alone.
  - That null test shows the guides stay out of the master render. It doesn't show that they reach the headphones,
    which depends on the user's audio device and on which physical outputs feed the headphones. Check by ear on the
    user's setup, and change the output index when the headphones sit on another pair.
- **Recording.** Tracks the bridge had added carried `REC 0 0 1 0 0 0 0 0` (not armed, mono input 1, input monitoring
  on, recording the input). REAPER monitors an input only while its track is armed. The record folder is the project
  line `RECORD_PATH "<folder>" ""`, relative to the project. The project's `<RECORD_CFG` held `ZXZhdxgAAQ==`, which
  is what the render configuration holds for 24-bit WAV. These values are what the tested configuration showed, not
  defaults REAPER guarantees, so read them back from each saved file.

## Plugin state

Some plugin settings aren't host parameters, such as a Kontakt instrument or a setting deep in a library's menus.
Set them once, store the whole state, and later projects take it back instead of repeating the clicks.

```text
mps state save --track <guid> --fx 0 states/                                  # <sha256>.b64 and <sha256>.json
mps state restore --track <guid> --fx 0 states/<sha256>.b64 --fresh "VST3i:Kontakt 8"
mps wav variation --reference orig_1.wav orig_2.wav orig_3.wav --candidate restored.wav
```

- `save` waits for the plugin to settle and records its binary version and the text of every parameter.
- `restore` refuses a file whose hash changed, writes the state (into a new instance with `--fresh`, through
  `fx.restore_fresh`, which deletes the old one only after the new one took the state), waits again and lists every
  parameter whose text differs from the record.
- `variation` judges renders of the restored state against the variation between repeated renders of the original.
- JS effects give no `vst_chunk`, so `fx.state_get` fails on them ("plugin gives no vst_chunk"), as seen with
  `JS:utility/volume` and `JS:loser/StereoField`. Those two have no `@serialize` section, so their parameters are
  their whole state, and recording the parameter text keeps it. A JS effect with `@serialize` can store more than its
  sliders, which that text doesn't capture. Read the text after every set too, since a value computed for the wrong
  range can be far off (`plugins/reaper-js.md`).
- In REAPER 7.86 x64, `fx.state_get` on ReaComp failed with "plugin gives no vst_chunk", where ReaEQ in the same
  chain gave its state. Its settings are all host parameters, so copying every parameter's normalized value with
  `fx.set_param` and comparing the displayed text reproduced it. Confirm such a copy by render.
- Right after `project.open`, `fx.state_get` on a ReaEQ of the opened project failed with the same message, and a few
  seconds later it returned the state. Wait after opening a project before reading its effects' states, and retry
  before concluding that a plugin has none.
- Some states can be built without the plugin's interface, by editing the stored block. The `plugins` skill has the
  verified cases (Omnisphere, Helix Stadium Native, Archetype Tim Henson X, ReaEQ). Confirm each built state by
  reading it back and by a render, since a plugin may accept a state it can't play.

A matching hash only says the file didn't change, matching parameter text is a partial check (some plugins report it
late or not at all), and only the render comparison shows the sound came back. How a state restores is a property of
each plugin and isn't assumed for another one. The `plugins` skill records what was tested per plugin, and
`docs/state-checks.md` has the measurements. Use `--fresh` by default, since it doesn't depend on what the running
instance held.

Pro-Q 4 (FabFilter 4.x) keeps the name of its track inside its state. After a project was reopened, the name came
back with a suffix such as `GUITARS (13)`, so `fx.state_set` reported the state as not identical, and the .rpp text
differed in the base64 lines, though nothing audible changed. A dry guitar through two Pro-Q 4 instances rendered at
-76 dB from its offline version, the same as before the reopen. Confirm such a state by rendering, and leave the
base64 lines out when diffing project text.

## Rendering

Renders follow the standard in `docs/render-standard.md` (32-bit float WAV, 44.1 kHz, stereo, explicit bounds, no
dither or postprocessing, offline at full speed, a load delay for instruments).

1. `render.configure` with `format` `wav32f`, `srate` 44100, `channels` 2, the bounds, `fx_delay` 5 when the project
   has an instrument plugin (samplers rendered silence without it) and, when a sound must ring out, `tail_ms`. It
   fixes dither and postprocessing off, and returns the settings and the `targets`.
2. `project.save`, since the render reads the saved file.
3. Render in a separate process, which leaves the open REAPER alone:

```text
mps render project.rpp --expect out.wav --samplerate 44100 --channels 2 --subtype FLOAT
```

- The render process opens the project with `reaper/mps_render.lua`, which waits for the project's tempo to apply,
  renders, waits 3 s (`--settle`) and quits normally. Quitting at once, as `-renderproject` does (`--mode
  renderproject`), crashed every process that had Kontakt loaded. The record's `process_check` confirms the render
  used the saved tempo. It starts with `MPS_ROLE=render`, so the bridge doesn't start in it.
- The render process shares `reaper.ini` with the REAPER you work in and rewrites it when it quits. `mps render` puts
  back `lastproject` and the open project tabs afterwards and drops the render's temporary project from the recent
  list and from `faultyproject`, since a deleted last project or tab stopped the next normal start of REAPER at an
  error dialog (`docs/render-standard.md`). A REAPER you end by killing it doesn't write the file at all, so whatever
  the last render left is what the next start reads. Quit the instance you started with REAPER's Quit action
  (`WM_COMMAND` 40004 to its main window) rather than killing it.
- A dialog in the render process, such as a missing plugin, ends it in seconds with the dialog's text, instead of
  waiting for the timeout. A plugin window left open when the project was saved reopens in the render process and
  counts as such a dialog, so close the windows (`fx.show` with `show` false) before saving a project for rendering. The progress window doesn't count, and the `fx_delay` prompt is answered with the
  project's own delay. Neither does the plugin folder check a REAPER process runs at start ("Scanning VST plugins..."),
  which stayed up long enough to be seen when memory was short. Its window may stay up at most 300 s in a row before
  the render is ended as hung. The delay countdown ("Render will begin in:") was once listed before its title was set,
  so without a title it is recognized by that text together with its "Render now" and "Cancel" buttons. Any other
  untitled dialog still ends the render.
- Quitting an instance with `WM_COMMAND` 40004 while projects have unsaved changes opens a "REAPER Query" dialog
  ("Save all projects before closing?"). Answer it, then read `reaper.ini`, since the instance writes every open tab
  there (34 tabs after a day of scripted builds), and a REAPER started later with "open last project tabs" reopens
  them all.
- **Before changing tabs or restarting your instance.** Copy `reaper.ini` first, then save every tab with changes. A
  script that stops midway can leave its tab changed. Save that tab under a new name, so the file it came from stays as
  last saved and the partial state is kept, then close it. Trim the tab list (`projecttabs` and `projecttab<n>` in the
  `[reaper]` section) only on a copy you keep, with that REAPER closed. One instance listed 16 tabs before a restart,
  each reloading its instruments. After the restart the bridge answers under a new instance id (`mps reaper
  instances`), so update `MPS_REAPER_INSTANCE` and any note that records it.
- A render writes over its target without asking, and a project saved under a new name or copied into a variant keeps
  its source's render path. So before starting, `mps render` refuses a relative `RENDER_FILE`, a file the project
  renders to that `--expect` doesn't name, and media it can't find. `--overwrite` replaces only files whose render
  record names this same project. Any other existing file has to be named with `--replace`, and a read-only file is
  never replaced, which is how to protect a reference. Writing variants as text has its own traps
  (`docs/render-standard.md`, Variants and overwrites).
- Each expected file is checked for presence, format, channels, signal, being newer than the render, and the length
  the saved bounds and tail imply (or `--seconds`).
- `ok` is true only when the files check out, the process exited with code 0 and the saved settings match the
  standard (`--allow-nonstandard` accepts others). A render whose process ended with another code reports
  `files_ok` and `abnormal_exit: true` apart, and isn't a normal success even with complete files.
- The record (`out.render.json` next to the file, or `--manifest`) keeps the project hash, the saved settings, the
  plugins with their binary versions, REAPER's version, the outcome and each file's facts and hash.
- Repeated renders of the same project can differ, from round robin samples or modulation (ValhallaVintageVerb with
  its default modulation never rendered the same twice). Before reading a difference between two versions as a
  change, render each a few times and judge them with `mps wav variation`, or turn the modulation off while comparing.
- **The level of a return on its own.** Render the project with the main send of the track that feeds the return
  turned off, so only the return reaches the master. Subtracting a dry render from a wet one misreads it, because two
  renders of a sampled instrument differ. Subtracting renders is reliable only when the signal they share is identical
  and aligned in both, which a null test of that shared part can confirm first.
- **A return that matches its dry renders.** To adjust a return section by section after rendering, render each dry
  part alone first, then add each dry file with `item.add_audio` on a track whose main send is off, send it to the
  return at the original level and mode, mute the instrument tracks and render the return alone. The return then
  holds exactly the notes of the dry files, which a third render of the instruments wouldn't, because of round robin,
  and the dry parts plus that return match a render of everything in one pass.
- **A plugin installed but not yet scanned.** Every render process starts a new REAPER, which scans plugins it
  doesn't know. A plugin that stops answering during that scan (REAPER shows "VST Plug-in Scan", "This VST plug-in is
  not responding") makes `mps render` end every render, on every project. Treating that dialog as progress would hide
  a hang, so don't. Let the plugin finish its first run (its own scan or activation) in a REAPER the person controls,
  or have it removed, before rendering. A REAPER that was already running doesn't see plugins installed after it
  started, so restart it (the bridge comes back under a new instance id) to load them.
- **Load delay with several instruments.** In one project with six EZdrummer 3 instances, `fx_delay` 10 wasn't
  enough.
  - The last instance stayed silent for the first 60 s of the song.
  - Other instances started with some samples missing, which left up to −0.4 dB less energy at 2 to 4 kHz.
  - With 40 s, each part matched its single-instance render within 0.01 dB of loudness per section.
  - 40 s is what that project and machine needed, not a general value. Check a render of several instruments against
    single-instance renders of the same parts, the start of the song first, before trusting it.

## ARA plugins

Observed in REAPER 7.86 x64 on Windows 11 with the VST3 builds of Melodyne 5.4.2, SpectraLayers Pro 13.0.30, Auto-Tune
Pro 11.0.0, RePitch 2.0.109, VocAlign 7.0.4, Revoice Pro Link 5.1.32 and RX 12.1.1. What each of them did with ARA is
in its note in the `plugins` skill, and none of it is assumed for other versions or other ARA plugins.

- **Turning on.** `fx.add` of one of these plugins on a track with audio items turned ARA on, and REAPER placed the
  plugin first on the track even when another position was asked. A JSFX already first didn't prevent it. REAPER's own
  message says ARA is only allowed as the first effect of a track or take, and not on both.
- **In the saved project.** ARA shows in four places, the ARA archive id at the end of the plugin's `<VST` line, an
  `ARAMOD` line in each item, `<ARA` and `<ARASRC` blocks after the tracks, and an `ARA_POOLED_EDITS` line. The
  `<ARA` blocks hold the plugin's analysis and edits, and can reach megabytes.
- **Turning off.** The per-plugin "Disable ARA" sits in the compatibility settings of the FX browser and the global
  switch in the preferences, both reachable only through the interface.
- **Removing ARA by hand, always in a copy.** Save or copy the project under a new name, delete those four kinds of
  lines in the copy only, and change its render file so it can't overwrite the original's. The original keeps its ARA
  edits. The copy loaded the plugin without ARA, but Auto-Tune didn't take back the state it saved under ARA, so open
  the copy, set the parameters again, save it, then render it.
- **Rendering in the running instance.** Action 42230 (render with the most recent settings and close the dialog),
  sent as `WM_COMMAND` to the main window, rendered the open project inside the instance. It uses that project's
  render settings, so set them with `render.configure` in a copy first. For the plugins above it gave the same result
  as `mps render`, also after their window had been open while they analyzed. With a render delay set, a
  `Render Queue Delay` dialog came up first, and its `OK` started the render.
- **Closing.** Two instances that had loaded RePitch, VocAlign and Melodyne didn't exit after action 40004 and stayed
  on an empty JUCE window, while one with only VocAlign and Revoice Pro Link exited normally. Save every project
  before closing, and when the instance hangs that way, end only that instance's process by its id. Its projects were
  intact afterwards.

## Plugin windows

Use the interface only when no API, MIDI, preset or saved state reaches the setting. `mps.windows` finds dialogs,
captures windows and sends clicks, file names and keys without moving the mouse. Some controls only answer real mouse
input, which moves the user's pointer, so ask before using it. In REAPER that was Kontakt's own menu. Evolution's SETUP
list ignored posted clicks and the wheel on its scroll bar, but a drag posted as mouse messages (button down, moves
with the button held, button up) scrolled it and moved its sliders (`plugins/evolution.md`), so try a posted drag
before asking for real input. Before each real click, check that the target window exists and is visible, that the point
lies inside it and that its screen position belongs to that window, and that the window is in front. A point outside
the window lands on whatever is under it, such as the taskbar.

Some programs export MIDI only by dragging a handle out of their window. In the EZbass standalone a real left-button
drag from that handle to a folder window in Explorer wrote the file there (`plugins/ezbass.md` in the plugins skill).
That is one validated case, not proof that other plugins built on the same framework accept it. It moves the pointer
like any real input, so ask first, then check that the file exists and holds the expected notes.

A standard save dialog can show the name written into its edit and still save under another. Writing the edit with
`WM_SETTEXT` alone was ignored in several programs (`plugins/prism.md`, `plugins/spectralayers.md`, and the
`fl-studio-scripting` skill's dialog table, each with what worked there). Read the name back before saving, and read
the text of any overwrite confirmation (UI Automation reaches it) before answering. A confirmation that names the
source file means the new name wasn't taken, so answer No.

Deferred scripts kept running while a plugin or REAPER showed a modal dialog, so the bridge still answers then.

## Known limits

- No host API loads a Kontakt `.nki` or snapshot. Load it once through Kontakt's Load dialog (`plugins/kontakt.md` in
  the `plugins` skill) and keep the state.
- The scripting API has no ARA access. ARA edits are made in the plugin's own window, which UI Automation reaches for
  some plugins (`plugins/prism.md` and `plugins/vocalign.md` in the `plugins` skill). Otherwise they are made by a
  person, and their results come back as exported files or renders.
- Projects are built through the API. Writing `.rpp` text from a template was measured and not adopted as the default
  (`docs/reaper-investigation.md`). Editing a saved project's text is the exception for memory (see Editing a saved
  project as text). Reading a saved project, as `mps render` does for its record, is fine.
- **Hardware outputs and recording settings.** The bridge has no command for a send to the audio device's outputs, a
  track's record input, arm or monitoring, or the record folder (see Lines the bridge doesn't write).
- **Sidechain routing.** `send.add` picks the source channels but not the destination's. Every send arrives on the
  destination's channels 1 and 2, so the bridge can't feed a compressor's sidechain input on 3 and 4. A destination
  channel argument is a future improvement for the bridge.
  - Meanwhile, in one song a drum-triggered dip on the bass was made as a gain curve. A compressor model keyed by the
    approved drum render was run outside REAPER, and its gain was written as a post-FX volume envelope with a point
    every 10 ms (13,000 to 16,000 points in one `envelope.set`, read back in full).
  - Its render followed the intended curve within 0.02 dB (median over 10 ms windows) and matched the unprocessed
    render times the curve at −59 dB.
  - Such a curve is an alternative to a real sidechain, not a replacement. It doesn't react when the drums, the part
    or the chain change, so compute it again after any such change, or move to a real sidechain at the mix.
