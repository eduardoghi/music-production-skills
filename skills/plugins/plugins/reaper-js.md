# JS effects in REAPER

"Source" means the effect's own file, in the `Effects` folder of REAPER's resource path, read in REAPER 7.86 x64.
"Observed" means through the bridge in the same version.

## Both effects below

- Observed. They gave no `vst_chunk`, so `fx.state_get` failed on them.
- Source. Neither file has a `@serialize` section, so their sliders are their whole state, and the parameters'
  displayed text records it (the `reaper` skill, Plugin state). A JS effect with `@serialize` can keep more than its
  sliders, so check its file before relying on the parameters alone.
- Source. Each slider is declared as `sliderN:default<min,max,step>Name`. Read that line before computing a value.
  Observed. On `utility/volume` the normalized value the host sets mapped onto that range linearly (below).

## An effect of your own

Observed. A JSFX file written into a subfolder of `Effects` loaded through `fx.add` as `JS:<subfolder>/<file>.jsfx`,
and its sliders were set by searching on the displayed text. A project that uses it opens with the effect missing on
a machine without that file, so keep a copy of the file with the project.

## utility/volume

Source. The file describes itself as "Volume Adjustment (deprecated legacy version, not sample accurate)".
- `Adjustment (dB)` goes from −150 to +150 dB and starts at **+6 dB**, so the effect adds 6 dB as soon as it is
  inserted.
- `Max Volume (dB)` starts at 0 dB, and every output sample is clamped to it. With the default, anything the gain
  pushes past 0 dBFS is hard clipped.

Observed. A value computed for a −150 to +18 dB range, meant as +2 dB, read as about +120 dB on this one, in front of
an amp simulator. With the clamp, the amp would have received a signal clipped at 0 dBFS. After setting it, read the
displayed text that `fx.set_param` returns and compare it with the intended dB before feeding an amplifier or
starting a render. Setting it by searching on the displayed text avoids the arithmetic altogether.

REAPER also ships `utility/volume_pan_sample_accurate_auto` ("Volume/Pan Adjustment"), which wasn't tested.

## loser/StereoField

Source. `Width (%)` goes from 0 to 200, with 100 leaving the image as it is. At 0% both outputs become (L+R)/2 when
`Rotate` and `Center` are at 0, an exact mono sum.

Observed. In a chain where a short reverb followed it, the output still had a side 30 dB under the mid, which only the
reverb could add. Place it after anything that widens when the result must be mono.
