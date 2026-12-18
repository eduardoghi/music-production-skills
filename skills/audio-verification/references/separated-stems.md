# Separated stems as targets

Read this when separated stems are used as a target, to judge what a residual stem holds, or to compare a rebuild's
parts with the original's stems.

A separator's stems are a guess about the instrumentation, and a processed instrument can be split across several.
These checks come from one mix with a stereo processed guitar, a residual "other" stem and vocals. Their numbers are
what that mix gave, as examples of what to measure, not thresholds.

## Stems from the source platform against local separations

A generator can export its own stems (a lead vocal and the rest, or one stem per instrument). They may come from a
separate render or a different generation of the song, so check them before treating them as the parts. Run the
same checks on the local separations, and keep the two sets apart in every file name.
1. **Inventory.** Format, sample rate, length and channel count of each stem, against the full mix delivered with
   them.
2. **Alignment.** Find each stem's offset against the mix by correlation, then in windows along the song, since an
   offset can drift (see "Placing the take" in `vocal-takes.md`). Stems exported together share one offset, so
   measure it on their sum.
3. **Gain and sum.** Fit one gain per stem to the mix, then measure the residual of the mix minus the sum. A residual
   near the render-to-render level says the stems add up to the mix. A large one says they come from another render,
   or carry processing the mix doesn't, and their levels can't be read as the mix's.
4. **Leakage.** In each stem, measure the level where its instrument rests, and check whether its attacks fall on
   another stem's attacks more often than chance (see the extra attacks and doubling checks below).
5. **Artifacts.** Listen to and measure the parts each stem should leave empty, and the band above about 8 kHz, where
   separation noise gathered in one set of layers. Compare the same passage in the local separation.
6. **Musical content.** Compare the chroma and the attacks of each stem with the mix in the same windows. A stem that
   loses notes, smears attacks or adds pitches isn't a faithful target for a transcription.
7. **Instruments in the wrong stem.** A part can land in another instrument's stem or be split across several (a pad
   inside the guitar stem, a doubling layer in a "piano" stem, below). Locate it with the attack and chroma tests
   before naming what a stem holds, and calibrate on a rebuild whose parts are known where one exists.
8. **Decision.** Record, per stem and per section, which source serves as the target and why. Neither set is the
   truth, and the choice can differ by section.

## What separated stems showed

- Compare the same stem across separators. Two estimates of the guitar agreed to 8 to 19 dB (SDR between them), while
  the two "other" stems agreed to about 0 dB, which means each separator put something different there. The sum of
  guitar, other and piano agreed better across three separators than the guitar alone (15 to 27 dB against 8 to 19),
  most in the loudest section. Where that happens, the split is arbitrary and the sum is the more reliable target for
  pitch and level, at the cost of including whatever else fell into those stems.
- Mid and side can tell different stories. The "other" stem was louder in side than in mid, with negative left-right
  correlation, and its side carried a harmony that both separators extracted alike (chroma 0.82 to 0.91 between
  them) but that differed from the guitar's at the same moment.
- Test where a residual stem comes from against each other stem, not only the obvious one. For each candidate source,
  correlate the residual's envelope with the source's envelope smoothed by exponential decays of a few T60 values,
  and its chroma with the source's chroma integrated over the past. A reverb or delay tail correlates better as the
  smoothing grows. A part split by the separator correlates at once. In one section the residual followed the
  vocals' harmony and their smoothed envelope, so it was the vocals' reverb or delay, not an instrument. In another
  it followed the guitar's envelope in sync.
- Run the separator on a mix you built, with known parts, before blaming the reference's stems on an effect. A
  guitar with a short stereo reverb and, separately, with a long dark tail added went 97 to 99% into the guitar stem,
  tail included, and the "other" stem stayed 54 dB or more below. Those effects couldn't produce the reference's
  residual, which pointed to a source the model doesn't call guitar.
- To find what a mix holds beyond the parts already rebuilt, run the same separator with the same settings on the
  rebuild and compare each leftover stem bar by bar, as its level against the mix it came from. The rebuild's stems
  show how much the separator leaks from the known parts, and what the original's stems hold above that is evidence
  of a missing layer. That avoids reading the residual between the mix and the rebuild as a stem, which would carry
  every difference in phase, tone and playing. On one song the "other" stem sat 12 to 40 dB under the mix while the
  rebuild's sat 58 to 79 dB lower than that, and the "vocals" stem was empty in both.
- When extra attacks in a stem suggest a missing part, count the same test the other way too, the rebuild's attacks
  with no match in the original. That count is a reference for the detector's disagreement, not an exact measure of
  its error, since it can hold real differences in playing too. Repeat old evidence against the current rebuild,
  since it may have been measured against an earlier version. A rhythm part once read as a 16th-note stream missing
  from the transcription left 182 extra attacks in the original's guitar stem against 157 the other way, and on the
  offbeats fewer than the rebuild's (95 against 109). Two other separators and the mix gave the same balance, and the
  16th-note autocorrelation was near zero in both. The approved guitar already covered what the old transcription
  had missed.
- Before reading a quiet layer's stem level as missing content, calibrate how the separator treats your own version
  of it. Separate the layer alone, the rebuild without it, and the rebuild with it at a few gains (offline sums of the
  same renders), and project each stem onto the layer's signal. A pad alone went whole into "other" in three
  separators. Mixed with the guitar, one separator put nearly all of it in the guitar stem (−74 dB reached "other"),
  and another kept −7 to −36 dB of it in "other" depending on the section. The response wasn't linear either, since
  +6 dB of pad raised "other" by 7 to 18 dB. Stem differences of 14 to 31 dB came down to a pad 2 to 11 dB too quiet
  once calibrated. Compare the layer with the original's stem directly as well, and treat the two results as the
  ends of a range rather than a gain.
- Drum tuning shows up in a chroma. A pitch class 13 to 18 % stronger in the original's mix sat entirely in its drum
  stem. Compare chroma above about 200 Hz, or per stem, before taking such a difference for missing notes. It first
  looked like a kick an octave above the rebuild's, but the kick peaks (48, 73 and 116 Hz in the original against 51,
  83 and 126 Hz) put both kicks in the same register, with the original's E2 and E3 being harmonics of its kick. The
  difference was the kick's resonance and harmonic balance, and a +3 dB bell at 75 Hz moved that band by 0.1 dB, since
  EQ can't add a resonance the sample doesn't have.
- Extra attacks in a stem can come from another part. The original's hi-hat played more sixteenths than the rebuild's
  drums, and that excess leaked into its guitar stem as attacks that matched no guitar note.
- SpectraLayers' Unmix Components split one guitar stem into three layers (Tonal, Noise and Transient), though the
  manual for version 13 describes two, and their sum reproduced the stem at −138.8 dB. Swapping a rebuilt part in for
  one layer locates a mismatch. Our guitar in place of Tonal dropped the envelope correlation from 0.99 to 0.31, and
  adding the original's Noise and Transient to it didn't repair it, so the fault was in the main part and not in a
  texture. Tonal plus Transient below 8 kHz worked as the target for fitting the guitar chain, since the pick's highs
  live in Transient and separation noise dominates above 8 kHz. Pitched content in Noise is not proof of another
  instrument. A second muted guitar built on it was refuted once the approved guitar went through the same separators.
  Mixes that include the original's layers are for diagnosis only.
- To tell a doubling from an independent layer, check whether its attacks fall on the known part's notes more often
  than chance, and where its energy sits relative to each note (same pitch, an octave up). Run the same test on the
  known part's own stem, since a part's harmonics put energy an octave up too. A "piano" stem had 73 to 79% of its
  attacks on guitar notes (22 to 27% by chance) and its energy an octave above them, while both guitar stems had
  similar energy at the pitch and an octave up, so it was a layer doubling the line an octave higher.
- Compare width section by section and band by band, with the left-right correlation and the level lost in mono,
  before copying a stem's width. A pad stem had its side 6 to 11 dB over its mid below 300 Hz in some sections and
  not in others. A mid and side chain that copied that width everywhere lost 8.3 dB in mono where the plain patch
  lost 3.1, so the widening fits as automation per section in the mix rather than a fixed chain.
- A stem's name doesn't identify the instrument of a layer that doubles another part. Calibrate it by mixing known
  sources into the rebuild and separating again. Real piano and electric piano patches playing with a guitar, at the
  level of the original's "piano" stem, went 73 to 100% into the guitar stem, and even 20 dB louder the piano stem
  stayed 40 dB or more under the mix. The original's piano stem held something none of them reproduced, so the stem
  showed content the rebuild was missing, not that an independent instrument existed or which one.
- A stem can lose part of an instrument's harmonics to other stems. Before EQ, saturation or other effects chase the
  whole spectral difference to a stem, compare with the mix and with other separators. A bass stem stayed darker
  than every rebuild, and that remainder was left alone rather than taken as the instrument's tone, without proof
  either way.
- To get a known part for such a test, export each part alone from the same project with the others muted and add
  them offline. Subtracting an earlier render fails when the instrument isn't sample-identical between renders, as
  with round robin samples or modulated effects.
- **Before using stems for width.** Check that their sum rebuilds the mix (point 3 above) before judging width with
  them. In one song the stems of one separator didn't add up to the mix. What was left over (the mix minus every stem)
  had a side 3.6 to 6.9 dB above the side of a wide pad stem, and anti-correlated with it (-0.43 to -0.64). So most
  of that stem's side was separation artifact that the real mix cancels.
  - Two measures on different signals then disagreed. Summing the stems without the vocals, the pad widened the image
    (side over mid from -14.6 to -8.2 dB). In the mix, taking the pad stem out widened the image instead.
  - Neither measured the pad's real width, and a stem sum without the vocals came out wider than the real mix (side
    over mid +0.5 against -5.1 dB from 300 Hz to 4 kHz).
  - Take the width target from the mix, and give a rebuilt layer the width of its own patch instead of a stem's
    negative left-right correlation.
- **Coherence between two stems doesn't prove two sources.** Mask-based separators hand each time-frequency bin to one
  stem, so a pad split between two stems shows almost no waveform coherence between them. Use other separators as
  judges instead.
  - Fit the other separator's stem with each candidate source, one gain per third-octave band in 2 s blocks, alone and
    together, and compare how much of its energy each fit explains.
  - In one song, adding a wide harmonic layer to the guitar stem barely helped explain two other separators' guitar
    stems (0.601 to 0.606 in one chorus). The layer alone explained about half of their piano and "other" stems in
    another chorus, so they treated it as another instrument too.
  - In this fit, a least-squares fit of one complex gain per band and block with a single candidate, the share
    explained in each band and block equals the magnitude-squared coherence between the candidate and the judge's
    stem, estimated over that band's bins and that block's frames. The overall share is those coherences averaged
    with each block's energy as the weight. Fits with several candidates together, real gains or other windows don't
    share that equivalence. That coherence falls toward zero when another source dominates the judge's stem.
  - For a verse layer 25 dB under the guitar, the judges couldn't decide. That shows the test losing sensitivity for
    weak layers, not a level below which it never works, and a low share there says nothing about whether the layer
    exists.
  - Correlating the fine level fluctuations of one partial in two stems of the same separator didn't decide either.
    The medians were 0.03 to 0.18 in every section, including a chorus believed to hold one instrument, since the
    separator adds its own modulation to each stem.
- **A layer the separator split off the guitar.** Calibrate on a section where an independent layer is known, then
  compare. In one song's ending, three stems of one separator rose and followed the guitar's last phrase.
  - Other separators' guitar stems explained 0.36 and 0.37 of them there, against 0.03 and 0.09 for the known layer
    in a chorus. Their "other" and piano stems explained 0.03 to 0.07, and one separator left those two empty.
  - The stems followed the guitar's envelope (correlation 0.68, against −0.61 for the known layer) and were as narrow
    as the guitar (left-right correlation 0.96, side 16 dB under the mid), where the known layer was wide.
  - So it was guitar split across stems, and no layer was rebuilt there. The excerpt kept playing as part of the
    original guitar until the guitar was rebuilt.
- **The same instrument in another section.** To ask whether a layer is an instrument already rebuilt elsewhere,
  compare how the separator colors it. Take the band difference between the stems and the rebuilt instrument in the
  section where it was approved, and the same difference against that instrument playing the new section's notes.
  - A verse layer differed from the chorus bed's coloring by 2.95 dB from 254 Hz to 2 kHz, close to the spread
    between the choruses themselves (1.5 to 1.7 dB), and was 6.6 dB darker above 2.5 kHz.
  - That supports the same instrument, or a close relative, with less treble. Spectral similarity between sections
    doesn't prove the identity, so the layer went to listening as a candidate with controls, and the listener
    approved it.
- **Vocal bleed becomes notes.** Every transcription of a guitar stem (sixteen of them) put in a line that the lead
  vocal sang. Same contour, same timing, the same harmonics in the vocal stem's spectrogram, and a slide that matched
  the voice's.
  - A line that follows the vocal melody is suspect, but don't drop it on that alone, since an instrument can double
    the voice.
  - Before removing it, look for more evidence in the vocal stem's spectrogram at that moment, in the harmony around
    it, and in whether other separators keep it in the instrument's stem.
- **Dips after drum hits.** A mask-based separator gives part of the frames around a hit to the drums, so other stems
  dip after each kick or snare. On guitar stems the dip was several times deeper than in the mix itself. Measure a
  pumping effect in the original mix, after hits isolated from other kicks and snares, before rebuilding it as
  compression.
- **A platform stem can carry its own noise.** A drum stem from the generator held a steady wash in the high mids that
  followed no instrument, and no separation of the mix showed it. Measures of sustain or ambience against that stem
  read the wash as room. Before chasing such a difference with processing, compare the same measures on both mixes
  separated by the same separator. The same separator doesn't make its artifacts equal on different material, so treat
  that comparison as evidence and check the difference in the mix where it can be heard.
- **Choose the separation by the question.** For one song's vocals, the separators differed in what they kept.
  - A vocals-only model removed the reverb and the breaths, so it suited pitch and articulation and not reverb or
    breaths.
  - The platform's vocal stem kept the reverb.
  - A karaoke model narrowed the backing vocals compared with the platform's stem.
  - A general separator let bass and kick into its vocal stem.
  Check what each kept on the material at hand before using it. Where they disagree on the width of a part, take the
  width from the mix or decide by ear.
- **Agreement between separators doesn't validate a level change.** Where a voice overlaps an instrument, separators
  tend to fail the same way, taking part of the instrument while the voice sings and giving it back after, so several
  of them can show the same dip that the mix doesn't have. The platform's own stems are a separation too. Test the
  same separator on material without the voice, where one exists, keeping in mind that its artifacts there need not
  match those on the mix, and look for the change in the mix itself (in bands where the voice is weak, or with the
  voice of a separator specialized in vocals subtracted). Treat a change that coincides with vocal entries and lasts
  about a phrase as unconfirmed until the mix supports it.
- **A separator can lose a part in dense passages.** One separator's guitar fell far below the others' in the loudest
  choruses. Check each separator's agreement per passage, and use one that drops out like this only to break ties.
- **Instrument notes in a backing-vocal stem.** A backing-vocal stem can carry sustained instrument notes, such as a
  pad's top notes. Before transcribing a harmony from such a stem, compare its envelope at that pitch with the
  instrument stems, and check that a separation trained only on vocals has the note too.
