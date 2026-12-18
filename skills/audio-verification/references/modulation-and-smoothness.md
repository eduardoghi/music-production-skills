# Modulation and smoothness in a reference part

For questions such as whether a reference guitar has chorus, vibrato, a phaser or tape wobble, or why a rebuild sounds
less smooth, once its spectrum, loudness and width already match. Observed on one generated song, with separated stems
and the platform's own instrumental as references, and a rebuild through sampled guitars and amp models. The measures
below are experimental indicators, and none has been validated as a measure of what a listener hears.

## Following the partials of known notes

Take the notes of a transcription, each with its start, end and pitch. For each note of at least 0.6 s, follow each
harmonic between 250 Hz and 4 kHz that doesn't fall within 80 cents of a harmonic of another note sounding at the
same time. The settings used were these:
- an STFT of 8192 points every 5 ms at 48 kHz, from 80 ms after the attack to 50 ms before the end;
- in each frame, the highest bin within 60 cents of the expected frequency, interpolated on the log magnitude, kept
  only when it stands 8 dB over the median of the bins within 150 cents around it;
- tracks of at least 0.5 s with 70% of their frames found and less than 60 cents between the 5th and 95th
  percentiles, which leaves bends out;
- the left and right channels followed separately.

Four readings come out of the tracks.
- **Pitch.** The deviation in cents, minus its linear trend, gives a modulation spectrum (periodogram with a Hann
  window), summed as RMS cents in the bands 0.25 to 1, 1 to 3, 3 to 8 and 8 to 20 Hz, weighted by track length.
- **Level.** The level in dB, minus a second-degree fit of the note's decay, gives the same spectrum for amplitude.
- **Across harmonics.** The correlation of that level oscillation (band-passed from 0.5 to 10 Hz) between the harmonics
  of one note.
- **Left and right.** The correlation of the pitch deviation (band-passed from 0.3 to 10 Hz) between the channels.

## Reading it

- **Periodic or random.** An effect with one steady LFO, such as a classic chorus, vibrato or tremolo, can show a peak
  at its rate. A reference can oscillate more than the rebuild with no peak at all. The absence of a peak doesn't rule
  out chorus, vibrato or other modulation, since several LFOs, random or very slow ones and effects that change over
  time all spread their energy.
- **Compare with another instrument from the same source.** Similar modulation in several instruments of one mix (a
  bass as unsteady as the guitar) supports a shared processing or a trait of the generator, without proving where it
  comes from.
- **Level patterns.** A level oscillation that moves all harmonics together suggests tremolo. One that moves each
  harmonic at its own time suggests a moving notch (phaser, flanger) or beating between layers. These patterns
  suggest an effect without identifying it.
- **The cepstrum.** A peak of the cepstrum between 0.5 and 15 ms is the usual sign of a short delay added to the signal
  (a double, a chorus, a flanger). On the harmonic guitar parts tested, the peak followed the fundamental periods of
  the notes (3 to 4 ms for 250 to 330 Hz), so there it couldn't tell a comb filter from the pitch. That limitation was
  seen on that material and isn't a general rule.

## Adding pitch modulation to a stereo part

A wow or flutter can be applied as a variable delay, `d(t) = -(ln 2 / 1200) * integral of p(t) dt`, where `p` is the
pitch deviation in cents. A slow drift of a few cents becomes a delay change of a fraction of a millisecond.
- To simulate a tape-like instability shared by a whole stereo part while keeping its image, start with the same
  modulation on both channels.
- Even mostly shared modulation (0.9 correlation between the channels' modulations) collapsed the left-right
  correlation from 1 to 3 kHz, because the delay difference between the sides turns the phase in that band, which
  would sound like a phaser.
- Independent modulations are what other effects want, such as a stereo chorus or a doubler, so choose by the effect.

## Smoothness indicators

Measured on the part alone, with its integrated loudness matched to the reference in each excerpt, on excerpts of
about 13 s. A frame counts as active when its level from 80 Hz to 12 kHz is within 35 dB of the excerpt's loudest
frame.
- **Pick attack.** For each attack of the transcription, the level from 2 to 8 kHz in 5 ms frames, its peak in the
  first 40 ms minus its median from 80 to 250 ms, then the median over the attacks.
- **Jumps of the high band.** The level from 3.2 to 6.4 kHz in 40 ms frames, then the 95th percentile of the positive
  differences between consecutive active frames. Another implementation of the same idea, run on MP3 files with other
  gains, gave different absolute values, so compare values from one implementation only.
- **Brightness.** The level from 3.2 to 6.4 kHz against the level from 80 Hz to 12 kHz, over the active 20 ms frames.
  The spectral centroid didn't separate the candidates.
- **Harmonicity.** The share of the energy from 1 to 6 kHz within 25 cents of the harmonics of the notes sounding,
  per frame. It tells whether a harsher rebuild comes from intermodulation. In the test the smoother reference wasn't
  the more harmonic one, so that wasn't the cause there.

What moved these indicators in that test:
- a reverb return lowered the jumps and darkened the part, since it cut above 5 kHz and sat at the level of the direct
  sound;
- more drive and more presence in the amp model brightened the part and lowered the jumps together
  (`plugins/helix-stadium.md` in the `plugins` skill).

## Ambience and width by section

Tested on a dense, distorted double-tracked guitar part (two takes panned apart, one shared reverb return), section
by section against a separated reference stem.
- **Fill between attacks** (the 10th minus the 90th percentile of the 300 Hz to 4 kHz level in 20 ms frames) moved
  less than 1 dB over 12 dB of return level, sometimes the wrong way. On a part like that it follows the compression
  of the distortion, not the reverb. Choosing the return level from it gave values that jumped between the limits from
  one section to the next.
- **The tail in rests** measures the reverb directly, but that part had one rest of 0.35 s or more in six sections.
- **Side over mid and left-right coherence** (1 to 4 kHz) both moved with the return level and with a gain on the side
  signal, in the same direction, so together they can't tell the two apart. Drive both from one control (more return
  and a wider side together, which suits sections that open up), and match one measure with it.
- A reference can open up steadily over the song, so measure that contour before adjusting sections one by one.
