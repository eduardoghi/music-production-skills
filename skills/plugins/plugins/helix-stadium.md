# Helix Stadium Native (Line 6)

Everything here is observed on version 1.4.1.1 (VST3) in REAPER 7.86 on Windows 11. The manual wasn't read for this
note. The state format below is what this version wrote. Check it again on another version before building states.

## Host parameters and interface

- The plugin reports generic host parameters (201 here), not its blocks' controls. `Input Level` changed nothing in
  renders. A block's settings, an amp's drive for instance, live only in the state (below).
- The model list takes real clicks. A click on a category opens its models, and a click on a model puts it in the
  selected slot with its default settings (Arbitrator Fuzz showed Fuzz 5.0 and Level 5.0, stored as 0.5).
- The search box took the focus but ignored typing sent from outside, both as Unicode and as virtual-key input. The
  mouse wheel didn't scroll the model list either. A real drag of the list's scroll bar did.

## The state

**Layout.** The `vst_chunk` starts with a little-endian `uint32` (the total length minus 16), a `uint32` 1, the tag
`CMS6` and a `uint32` (the total length minus 24).

Chunks follow, each with a 24-byte header (a 4-byte tag, a `uint32` version, a `uint64` payload size and 8 reserved
bytes):
- `DHSH`, `LGSH`, `IUSH` and `UCSH`;
- `APSH`, the active preset, as `rpshrobc` followed by the preset in CBOR;
- `BPSH`, a second preset (a new empty one in every state seen).

**Replacing the preset.** Swap the CBOR inside `APSH` and fix three sizes, the `APSH` payload size, the `uint32` at
offset 12 and the one at offset 0. A change of length alone (renaming the preset) rendered normally.

**Numbers.** In this plugin's state the CBOR floats (major type 7, `0xFB`) carry their eight bytes in little-endian
order. The CBOR standard says big-endian, so this is a verified particularity of this plugin's state, not a rule of
CBOR:
- A standard decoder reads the values wrong (0.5 comes out as 2.8e-319). Writing them back unchanged gives the same
  bytes, so a plain round trip looks correct and proves nothing.
- New values written the standard way made the preset render silent (peak at -131 dBFS) although the state read back
  with every block in place. Reading the state back is no proof that the plugin can play it, and only a render is.
- Write new floats byte by byte in little-endian order. Some values whose bytes are swapped read as NaN in a standard
  float, and a standard encoder rewrites them, so don't pass byte-swapped values through one.
- Changing an existing value in place (same length) needs no other change. An amp's drive was set that way.

**Factory presets.** They are files under `ProgramData\Line 6\Helix Stadium Native\res\presets` (`free` and
`premium`), each `rpshnosj` followed by the same preset in JSON, with three differences from the state:
- a slot's `@enabled` is `{"value": ...}` in the file and a bare boolean in the state;
- slots in the file carry `clonecid`, `clonehash` and `version`, and the state's slots don't;
- an effect block's harness in the state has the parameters `CpuMonitor`, `EvtIdx`, `bypass` and `upper`.

Blocks converted for those differences, with their floats in little-endian order, rendered:
- the factory preset Blue Dive whole, in its snapshot with the vibe on;
- a chain of Arbitrator Fuzz, Ubiquitous Vibe and the Brit Plexi;
- states holding a single fuzz block.

**Finding models and parameters.**
- `res\P35ModelUIDefs.json` lists each model's parameter ids, for example Arbitrator Fuzz (`Fuzz`, `Level`) and
  Bighorn Fuzz (`Sustain`, `Tone`, `Level`), with values from 0 to 1.
- `res\meta-data\parameter-meta\<category>\en\*.json` describes each parameter and the gear a model is based on.
- `%APPDATA%\Line 6\Helix Stadium Native\content\ModelMetadataStore.sqlite3` lists every model with its category.
- `StadiumNativeDataStore.sqlite3` in the same folder lists the factory presets and the models each one uses, which
  finds a preset by the blocks in it without opening the plugin.

**Snapshots.** A block's `@enabled` holds a value and a `snapshots` array, and the preset's `params` has
`activesnapshot`. Setting `activesnapshot` and copying the snapshot's values into `value` loaded the preset in that
snapshot.
