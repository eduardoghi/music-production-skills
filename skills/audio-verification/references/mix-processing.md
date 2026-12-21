# Processing and masking in a mix

Read this when a processor's effect on a part has to be judged, or when a part gets lost in a mix and the question
is which other part covers it and where.

The examples come from one vocal mix over a band and from one instrumental rebuilt against a finished master. Their
values show what the measures can say, not targets.

## Judging a processor at the same level

A processor that raises the level also seems to add what is asked of it, such as presence or warmth. Render the same
chain once more with the processor bypassed (a bypass variant of the project), match the integrated loudness of the
two renders, and compare their band levels after the match. On one vocal, a saturator after the compressor raised the
loudness by 1.2 LU. Matched, three settings moved the 1 to 4 kHz band by −0.4 to +0.05 dB, and one of them added
1.3 dB above 8 kHz, which is brightness rather than presence. It added nothing the EQ wasn't already doing, and it was
left out.

- Compare in the same windows and with active frames chosen the same way, since a gate or long rests weigh on the
  integrated value.
- Judge the processor in context too, by the measure the decision is about (such as the part's presence against the
  rest of the mix, below), with the level of the part matched between versions.
- Several renders of each version are needed when the chain has modulated effects (see Comparing versions in the
  skill).
- Before reading a periodicity in a reference's envelope as an effect (a delay time, a tremolo rate), measure the same
  thing on a dry performance of the same part. The autocorrelation of one guitar stem's 2 to 8 kHz envelope peaked
  near a dotted eighth (0.63 s) in two separators and two choruses, which looked like a delay. A dry rebuild of the
  part, with no delay at all, peaked at the same lag in one chorus (0.20 against the stem's 0.12), so at least part
  of it came from the rhythm. A delay at that time stayed a hypothesis for the listener, not a measured setting.
- A gain that follows each note's envelope, such as a transient shaper or an expander that lowers the decays, adds
  ripple to the decays and low-frequency products from its own modulation. Measure the decay's irregularity (the
  residual of a line fitted to each decay, on notes with room after them) against the reference and against the
  processor off before raising its strength. It may bring no measurable gain.
- A diffuse, darkened wet signal mixed low may not show in a measure built on the high band. Delays cut at 3.5 kHz
  and 11 LU under the dry part left that envelope autocorrelation unchanged, so the measure couldn't confirm or rule
  them out.
- **A cut frees level.** Taking energy out of a part's low band and matching the loudness again raises the part's
  fader, and every other band rises with it. Record the fader change with each version, and read the band levels
  after the match, since that rise is part of what the cut does. When the cut sits before a compressor, it can also
  reduce the compressor's gain reduction, which moves the other bands too. Whether and how much depends on the
  compressor's detector, its side chain and settings, the source and the cut, so it isn't a general behavior. Measure
  it each time.
- **Spectra and subtraction as complementary checks between versions that shift phase.** Subtracting two versions
  sample by sample measures phase differences as well as level differences. A crossover in minimum phase, a multiband
  split or an amp model blended in parallel can leave a residual nearly as loud as the part while its magnitude
  spectrum barely moves. Compare the magnitude of such versions by their band levels at matched loudness, and keep
  subtraction for chains that are identical before the point under test, confirmed by a null test. A magnitude
  spectrum leaves out the timing and phase information that subtraction carries (transient shape, smearing,
  pre-ringing), so check those separately when they matter. Neither measure decides on its own whether a version
  sounds better.

## Finding what covers a part

Render each top-level group of the project alone, with the same render settings. Variants of the saved project with
the other groups muted are enough, and each one should render to its own absolute path (see the render notes of the
REAPER skill). Before using them, check that the groups add up to the full mix. Modulated reverbs and delays limit how
close the sum gets, so compare the residual with the spread between two renders of the full mix. Both were about
−15 dB in one mix.

Then, for each phrase of the part, take its active frames (50 ms frames within 25 dB of the phrase's loudest) and
the part's level minus each group's level, band by band:

- The group that sits highest in the bands that carry the part's words (for a voice, roughly 600 Hz to 5 kHz) is the
  first place to make room. In that mix the guitars sat 13 to 20 dB above the voice from 600 Hz to 1.2 kHz in most
  phrases, the drums mattered only from 2.5 to 5 kHz in the chorus, and the bass and keys barely competed.
- A gap of 10 or 20 dB isn't closed by a few dB of EQ on the group. Measure the part's own presence (below) after each
  change instead of trying to close the gap.
- The same per-band levels across the takes of one part show which take is darker or brighter than the others. Part
  of that difference is the vowel sung, so correct by take rather than phrase by phrase, and only partly.

## Making room only under the part

A static cut on the covering group changes it everywhere, including where the part rests. An EQ band on the group
automated to dip only within the part's windows (a little before each phrase to a little after, with ramps of about
150 ms) leaves the group untouched elsewhere. In that mix, dips of 2 to 3.5 dB at 2.5 kHz and 1 to 1.5 dB at 1 kHz on
the guitars, and 2 dB at 4 kHz on the drums in the chorus only, cost the instrumental about 0.5 LU in those sections
and nothing elsewhere.

To see the effect, measure the part with its returns against everything else from 1 to 4 kHz, as the median over the
phrase's active frames, before and after. Echoes of a delay that enter at the end of a phrase raise that measure there,
so note where returns overlap the phrase.

## Following a reference's level contour

Copying the loudness difference between a separated stem and the rebuild bar by bar makes steps. The changes land on
the bar lines, where the reference often moves gradually across them, and short ramps make them sound like a fader
being moved.
- Follow short-term loudness instead (windows of about a second with a short hop), as the median of several
  separations, weighted by the agreement of the ones that are reliable in that passage.
- Smooth the curve without delay and limit its slope.
- Check it against the momentary loudness of each source at every point a listener flags.

## Mixing against a finished master

When the reference is a released master, part of what separates it from a mix is its mastering.
- Compare at one gain that matches the integrated loudness, and set aside what the master did. The reference had a
  crest factor 2 to 6 dB lower per section, a PLR of 13.5 against 18.8 dB, different peaks and LRA, and probably a sub
  cut, all from its mastering. The mix didn't imitate them, and they were measured again after limiting.
- Measure the sum term of kick and bass before claiming they cancel. A low cut on the bass was once discarded because
  "the subs partly cancel". The measured term was +0.7 dB on average from 20 to 40 Hz, so they added, and bar by bar it
  went from −2.6 to +2.3 dB depending on whether the bass note fell in phase with the kick. A term that changes sign
  with the note can't be fixed with one delay.
- EQ can't create energy the source doesn't have. A boost at 75 Hz didn't restore a kick resonance the sample lacked,
  and a deficit from 600 Hz to 1.2 kHz came from notes transcribed an octave low. On a guitar that needed more upper
  harmonics, a cut at 400 Hz before the saturator worked, so the saturator generated them, while a bright shelf alone
  overshot above 2.4 kHz and an EQ on the mids alone made it darker.
- A narrow resonance, such as a kick's sub, spreads into a third-octave band, and a cut fitted to that band removes
  only part of it. Look at a fine spectrum (resolution under a hertz) before choosing the filter. To find what should
  go mono, compare side minus mid per third octave with the reference and narrow the image only in the bands where it
  is wider.
- A part much brighter than its reference stem in isolation may leave the mix's treble unchanged when other parts
  dominate that band. A cut on it then only takes presence from the neighbouring band. Judge such a cut on the mix's
  bands as well as on the part.
- A reference whose brightness changes by section may need production that changes by section. The reference's level
  above 4.8 kHz moved from −40 to −23 dB between sections, while each fixed chain stayed between −30 and −35 dB.
  Switching chains per section, with 0.25 s crossfades starting 30 ms before the downbeat, and feeding reverb and delay
  after the switch so their tails carry across, followed that contour.
- Measure width in windows tied to the notes, in the direct sound (0 to 60 ms after each attack), the reflections (60
  to 250 ms) and the tails, along with the tail's level against the direct sound. This showed a guitar narrower than
  the reference in its direct sound itself, by 2.6 dB in the climax, rather than short of reverb. To find what sounds
  in a pause, measure each return inside it. One tape delay return was the source, so only that return was automated.

## Limits

- Every number depends on the bands, the frame length, how active frames are picked and the gain matching. Report
  them with the result.
- These measures say where the part competes, not whether it sounds clear. Clarity and taste are for listening.
