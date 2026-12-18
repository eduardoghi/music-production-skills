# Addictive Drums 2

Observed on version 2.9.0 (VST3, "18 out") in REAPER 7.86 on Windows 11.
The manual wasn't read. Everything below was tested by render unless it says otherwise.

## The state

- `fx.state_get` returns a block whose first little-endian uint32 is the block length minus 16, then the uint32 1,
  then `COTT` and a list of `key\0value\0` text pairs, then two `JUCEPrivateData` entries. A state with changed values
  loads when that first field is set to the new length.
- The useful keys:
  - `Sampler_<SLOT>_KitPieceSelection`, the piece in each slot, with slots KICK, SNAR, HHAT, TOM1 to TOM4, CYM1 to CYM6,
    RID1, RID2 and FLX1 to FLX3;
  - `MidiFilterMap_MAP_KeyMap_NNN`, the articulation each MIDI note plays (note NNN, value an articulation number);
  - `FX_<channel>/Level` and `FX_<channel>/Pan_Width` for the channels KICK, SNAR, HHAT, TOM1 to TOM4, FLX1 to FLX3,
    OH, Room, Bus and Master;
  - per piece `Sampler_<SLOT>_OH_Level`, `_Room_Level`, `_OH_Width` and `_Room_Width`.
- The state echoes whatever is written, even a piece number that doesn't exist, so reading it back doesn't confirm a
  change. Judge by render.

## Piece numbers

- A piece number is PPTTNN, made of the pack, the piece type and an index. The types seen were 01 kick, 02 snare,
  03 hi-hat, 04 to 08 toms, 09 cymbals and 10 rides. Pack and type numbers aren't contiguous, so don't guess them.
- A number that doesn't exist silences its slot, and some silenced the whole kit in the render.
- List the installed pieces from the plugin. On the KIT page, a click on a slot shows up and down arrows beside it.
  Step with the down arrow and read the slot's number from the state after each step, until it comes back to the
  first. That lists every installed piece of the slot's type, and every piece listed that way rendered.
- The piece names show under the slots on the KIT page, so after writing numbers into the state, a capture of that
  page names them. Writing the state sends the plugin back to the EXPLORE page, so open KIT again before the capture.
- A tom piece of any tom type loads in any tom slot.

## The interface

- The window ignored posted clicks, and UI Automation showed only one empty custom element. The KIT page arrows and
  the page tabs needed real clicks (with the person's permission, as for any real input).
- A new instance first shows a "Welcome" dialog offering a tour. Answering No opened an "Exit" dialog and the main menu.

## Note map

- The GM map shipped in `Documents\Addictive Drums 2\External MIDI Files\GM\GM.AD2Map` is plain text with the same
  `MAP_KeyMap_NNN` keys. Copying its values into the state's `MidiFilterMap_MAP_KeyMap_NNN` makes the kit answer GM
  notes (36 kick, 38 snare, 42 closed hi-hat, 46 open, 41 to 48 toms, 49 crash, 51 ride).
- Any note can be pointed at any articulation the same way.

## Hi-hat openness

Measured on one hi-hat (30303, a 15" Sabian HH), with the GM key map written into the state and each articulation
reached by pointing a note at it, at velocity 70.
- CC4 is named as the pedal controller in the map (`MAP_CCHihat_PedalControllerNumber = 4`). Under those conditions,
  CC4 at 0, 64 or 127, sent 0.3 s before the hits, changed none of the articulations 8 to 24, and each played with a
  fixed length. Other ways of using the pedal controller weren't tried (the interface's own hi-hat settings, other
  controller numbers, a key map that names CC-driven articulations, CC sent while a note rings), so this doesn't show
  that AD2 can't open the hat by controller.
- Articulations 10 to 14 fell 20 dB in about 90 to 150 ms, 15 in about 500 ms and 16 in about 900 ms, with nothing
  between 150 and 375 ms.
- The pedal note closes an open hat. With the open hit (46) followed by the pedal note (44, velocity 30), the hat fell
  20 dB about 90 ms after the pedal note, so a hat can last a chosen time by placing the pedal note. The 90 ms is for
  that hi-hat and velocity.

## Microphones

- Setting `FX_OH/Level` and `FX_Room/Level` to 0 leaves only the close microphones, and setting the close channels'
  `FX_<piece>/Level` to 0 leaves only overheads and room. Rendered apart, the two parts can be mixed afterwards at any
  ratio. In the default kit only the overhead channel had an effect on (its EQ), and no compressor or tape was on.
- Cymbals have no close microphone, so a close-only pass of cymbals renders silent. A render check that refuses silence
  has to allow it for that pass.

## Things that didn't work through the state

- Per-piece amplitude envelopes (`Sampler_TOMx_AmpEnv_Enable`, `_SustainHold`, `_Release`, `_Decay`, `_SustainLevel`,
  with `_CurrentEnvEnable` and `_CurrentEnvSelection AmpEnv`) changed nothing, the toms rendering the same sample for
  sample. They may need the interface, which wasn't tried.

## Velocity response

Seen on two of its snares, not on other pieces or packs. The level followed the velocity closely, and the lowest
velocities stayed clearly audible. Against a reference whose soft notes were barely there, that made soft notes too
loud and hard hits too peaky. `references/transcription.md` of the `audio-verification` skill (Comparing rebuilt kits
against the original) describes how to measure and correct it.
