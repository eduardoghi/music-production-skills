---
name: plugins
description: Notes on specific instruments and effects, covering what their controls do, the defaults that cause trouble, how their state can be saved and restored, and the parameter names a host sees. Use before adding or adjusting one of the listed plugins, or when a sound problem may come from a plugin's settings.
---

# Plugin notes

A plugin listed in a bundle, a license or an inventory may not be installed. Check the host's plugin list or the plugin
folders before planning with it. One bundle's list named three synths that weren't installed in any format.

Read only the file of the plugin in use:

| Plugin | File | Worth knowing first |
|---|---|---|
| Vintage Chorus (FL Studio) | `plugins/vintage-chorus.md` | Adds hiss by default |
| Fruity Delay 3 (FL Studio) | `plugins/fruity-delay-3.md` | Starts at 100% wet with long repeats |
| LuxeVerb (FL Studio) | `plugins/luxeverb.md` | Starts at 0 dB wet, which covers the attack |
| Fruity Blood Overdrive (FL Studio) | `plugins/fruity-blood-overdrive.md` | Louder than it looks, lower Post gain to compensate |
| Fruity Reeverb 2 (FL Studio) | `plugins/fruity-reeverb-2.md` | Match room size and decay |
| Ample Guitar SC | `plugins/ample-guitar-sc.md` | Keyswitches are notes in the same piano roll |
| Ample Guitar LP | `plugins/ample-guitar-lp.md` | Pitch bend ignores the MIDI channel, so bending one string of a chord takes a separate instance, and MIDI Guitar Mode is a global preference file |
| Omnisphere 3 | `plugins/omnisphere.md` | Patches change the octave, and a factory patch can be written into the state without the interface |
| ValhallaVintageVerb | `plugins/valhalla-vintageverb.md` | Starts at 100% mix, and its saved state restores exactly |
| EZdrummer 3 | `plugins/ezdrummer-3.md` | Kits and pieces can be set in its state text, each piece code fits one position, and the shaken percussion plays late |
| Addictive Drums 2 | `plugins/addictive-drums-2.md` | Its state is key and value text, piece numbers are pack, type and index (list them from the KIT page), and in the tested setup CC4 didn't change the hi-hat's length while a pedal note closed it |
| Abbey Road 60s and 70s Drummer | `plugins/abbey-road-drummer.md` | The default mixer presets process the sound, so compare kits from their INIT snapshot |
| EZbass | `plugins/ezbass.md` | sounds an octave under the note written, keyswitch map, slides at a fixed speed, overlaps play legato, pitch bend of ±2 semitones, the model switches through its state, FL can load an old VST2 build |
| Evolution (Orange Tree) | `plugins/evolution.md` | Behaviors differ by library. On Indie Rock, overlapping notes a tone apart on one MIDI channel become legato. Strawberry 1.3.5 with strings per channel muted notes their string can't reach, and its same-string overlaps weren't clearly legato |
| Kontakt 8 | `plugins/kontakt.md` | Its state bytes change on every read, so compare states by render, and its menu rows move once an instrument is loaded |
| EXHALE (Output) | `plugins/exhale.md` | Presets load as snapshots through Kontakt's Load dialog, and only its Notes presets sustain a pitch |
| Guitar Rig 7 | `plugins/guitar-rig-7.md` | Exposes its components only after a preset loads, which takes a real double click |
| Helix Stadium Native | `plugins/helix-stadium.md` | Its state stores the preset as CBOR with little-endian floats, and new values written the standard way play silent. The cabinet and the microphone can be changed in the state, the microphone as an index into a list |
| Archetype Cory Wong X | `plugins/archetype-cory-wong-x.md` | Its default amp and cabinet scoop the mids while the centroid looks right, and its Clean amp with the linked cabinet was very dark |
| TAL-Chorus-LX | `plugins/tal-chorus-lx.md` | Its mix shows on a 0 to 10 scale, and with both choruses on the two sides modulate in opposite directions |
| Archetype Tim Henson X | `plugins/archetype-tim-henson-x.md` | Its state is XML behind a 16-byte header, and only same-length edits were tested |
| PRISM (Aurally Sound) | `plugins/prism.md` | Every window shows one shared ARA document, so pick the track first, and UI Automation reaches its selectors and Save MIDI without the mouse |
| ReaSynth (REAPER) | `plugins/reasynth.md` | Every control reaches the host, and some units aren't what the text suggests |
| ReaEQ (REAPER) | `plugins/reaeq.md` | The band type lives only in the state, whose layout and type codes are measured |
| ReaComp (REAPER) | `plugins/reacomp.md` | Its parameter texts carry no units, and two entries are named `Wet` |
| ReaDelay (REAPER) | `plugins/readelay.md` | Its taps start with a musical length of 2.00 and `Dry` at 0 dB, and its parameter texts carry no units |
| JS effects (REAPER) | `plugins/reaper-js.md` | `utility/volume` starts at +6 dB and clips at 0 dBFS, and its range is ±150 dB |
| Melodyne 5 Studio | `plugins/melodyne.md` | The standalone's menus take `WM_COMMAND`, its MIDI export puts the tempo map in a second file, and on 5.4.2 with ARA the host's `Pitch` didn't change the render and the window took only real mouse input |
| SpectraLayers (Steinberg) | `plugins/spectralayers.md` | Unmix Components gave three layers whose sum is the stem, though the manual describes two, and version 13.0.30 runs its modules and export through UI Automation, where the export dialog may target the source file |
| Auto-Tune Pro (Antares) | `plugins/auto-tune-pro.md` | Version 11.0.0 with ARA in REAPER rendered uncorrected on the left channel only, and without ARA every host parameter acted as named |
| iZotope RX 12 | `plugins/izotope-rx.md` | On 12.1.1 the modules took host parameter changes only with their window open, and the editor's menu runs modules by `WM_COMMAND` with ids that change with its state |
| VocAlign 7 Pro (Synchro Arts) | `plugins/vocalign.md` | On 7.0.4 roles and capture are reached only through its window, which UI Automation drives with the help of REAPER's select-all-items action, and Pitch 0 % made the dub follow the guide's pitch |
| RePitch 2 Standard (Synchro Arts) | `plugins/repitch.md` | Version 2.0.109 renders silence until activated, resynthesizes even with no edits, and its macros act only on selected notes after a confirmation |
| Revoice Pro 5 (Synchro Arts) | `plugins/revoice-pro.md` | On 5.1.32 the Link captures by a posted click, the menus take `WM_COMMAND`, and two processes on one output track export as a sum |
| FabFilter Pro-L 2 | `plugins/pro-l-2.md` | Output Level lowers the whole signal as well as capping it, and a −1 dBTP master overshot as MP3 |
| FabFilter Saturn 2 | `plugins/saturn-2.md` | Band 1 is the lowest band and its crossover is its upper edge, and a new instance starts with Warm Tape at 20 % and −1 dB output |
| FabFilter Pro-MB | `plugins/pro-mb.md` | Bands start unused, the sign of Range sets the direction, and lookahead starts on, which the manual gives as 20 ms of latency |
| FabFilter Pro-C 3 | `plugins/pro-c-3.md` | Auto Gain starts on and Dry Gain at −INF, so match levels and raise the dry signal on purpose |
| FabFilter Pro-Q 4 | `plugins/pro-q-4.md` | A 12 dB/oct Low Cut at Q 0.71 is −6 dB at its frequency and still cuts three octaves above |

Each file says where its facts come from. "Manual" means the maker's documentation, in our own words. "Observed"
means a measurement on one machine, in FL Studio 26.1.4 or 26.1.7 or in REAPER 7.86, as each file states. A behavior
seen in one host or one plugin isn't assumed for another until it is tested there. The values are what one guitar
track used, so they are starting points to measure and not targets.

## Working with a plugin

1. List the real parameters first, because names differ from the labels on screen. `Size` on the panel is
   `Reverb size` in the API. Several parameters can share a name, as the `On/Off` of every module in a Kontakt
   instrument, so address them by index or position.

   In REAPER, through the `reaper` skill's bridge:

   ```text
   mps reaper call fx.params --args-file args.json        # {"track": "<guid>", "fx": 0, "contains": "reverb"}
   ```

   In FL Studio, through the legacy bridge:

   ```text
   fl_plugin_params(track=10, slot=3, contains="reverb")
   ```

   The FL list leaves out slots a VST didn't assign, such as `Param 12`, and the `MIDI CC #` and aftertouch entries FL
   adds. `hidden` counts them, and `named_only=False` shows them.

2. Set one and read its displayed text back, since the value goes from 0 to 1 and the scale differs per parameter.
   In REAPER that is `fx.set_param` with the index. In FL it is `fl_plugin_set` by exact name, with the `position`
   that `fl_plugin_params` lists when the name repeats.

   ```text
   fl_plugin_set(name="On/Off", position=63, value=1, channel=6)
   ```

3. Change one thing, render and measure with the `audio-verification` skill. Parameter changes stay out of FL's undo
   history, so keep the `before` value of each answer.

Check a new plugin's defaults before using it. A default that sounds fine alone can add noise or fill the mix later.

## Saving and restoring a plugin's state

A host can save a plugin's whole state as an opaque block (REAPER's `vst_chunk`) and write it back. Whether the
plugin takes it back, and how to check, differs per plugin, so each note records what was tested. Three checks mean
different things:

- integrity, the SHA-256 of the stored block, which only proves the file didn't change
- configuration, the displayed values of the exposed parameters after the restore, which some plugins report late or
  not at all
- sound, a render compared with renders of the original state, against the variation between repeated renders of
  that same state

## Adding a plugin here

Create one file with its source marked, keep only what isn't obvious from the panel, and add it to the table above.
Paraphrase the manuals.
