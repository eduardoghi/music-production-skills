# Vocal takes against a guide

Read this when a sung take has to be placed against a guide vocal and the song's timeline, identified, checked for
pitch and notes, tuned without changing the performance, or cleaned of plosives.

These come from one take sung along with a generated guide, an octave below it and with no processing, as examples
of what to check.

## The manual assembly as the baseline

- Keep a version of the take placed by hand, each phrase moved whole, with no time stretching and no tuning. Every
  later version is compared with it, and a processed version replaces it only when it sounds better, not because an
  alignment or tuning figure improved.
- When the singer's phrasing differs from the guide, keep the singer's rhythm, melody, dynamics and articulation unless
  there is a musical reason to change them. The guide is a reference for placing the take, not a target to copy.
- Prefer local corrections that can be undone, on the notes or phrases that need them, to a tool run over the whole
  part.

## Placing the take

- **Put the guide on the project's timeline first.** A guide's own accompaniment can run against the project's
  timeline even when the arrangement is the same. Correlate the spectral flux of the guide's accompaniment with the
  project's reference over the whole song, then refine on the waveform below 200 Hz. One set of stems ran 0.444 s
  ahead of the project. Stems exported together share their timeline.
- **Measure the offset where the phrases are.** Correlate in windows along the song before trusting one value. One set
  of stems held within 17 ms of its offset over the whole song, and another, from a different generation of the same
  song, drifted by about 55 ms from start to end. Phrases near the end needed windows measured there. Interpolate
  between window centers, and measure new windows instead of extrapolating past the last one.
- **Align by pitch class, not by level.** A take in another octave and timbre doesn't match the guide's envelope
  well. One level envelope gave phrase offsets that disagreed by up to 500 ms. Track f0 on both (torchcrepe worked),
  turn each voiced frame into a 12-class pitch vector, which ignores the octave, and correlate the two sequences at
  every lag. The peak stood clear of the next candidate (0.32 against 0.21) and agreed with the level envelope's best
  lag within 20 ms.
- **Align a whole recording by its notes.** A correlation over a whole take landed far from the right place because
  a long melisma skewed it, and aligning by the note onsets fixed it.
- **Check an alignment tool's output with a measure that survives time stretching.** A tool that stretches time and
  nudges pitch, as VocAlign does (`plugins/vocalign.md` in the plugins skill), changes the waveform, so a direct
  waveform correlation against the guide can come out weak or point to a wrong lag even where the timing matches.
  Compare features that don't depend on the waveform's shape. A log level envelope band-limited to the voice
  (200 Hz to 5 kHz), correlated in windows of about 1.5 s, worked for a dub of the same voice. Onsets or the pitch-class
  method above are alternatives. Check the chosen measure first on a dub with a known offset, and trust it only if it
  recovers that offset.
- **Spot a recorder's gate.** A phone or recording app can gate the take, leaving digital silence between phrases and
  cutting the ends. One word fell from −45 to −80 dBFS in about 0.15 s, against about 0.7 s for a natural decay. A cut
  end can't be restored, so ask for a new take.
- **Correct phrases only when methods agree.** Melody repeats in a song, so a short phrase can lock onto the wrong
  place. In the take, the long phrases sat within −80 to +70 ms of the guide, while some short ones gave 400 to
  600 ms by one method and much less by another. Shift a phrase only when its offset holds across methods. Otherwise
  keep the global offset and leave the phrase to listening.

## Which line a take sings

When a take could hold more than one line (lines that share a melody, a file that may be a duplicate, a take that
starts mid-phrase), check the words before the melody. Compare file hashes first, since two names can hold the same
recording.

- **Transcribe both.** A local recognizer (faster-whisper with a medium English model worked) on the take and on the
  guide over the same region gives words with start times. The guide's voiced runs can merge two lines, so cut the
  guide's lines by its words, not by its pauses alone.
- **Start from the words, then refine.** The median of the differences between the start times of the words both
  share gave a starting offset. Leave out the first word of a file, whose start the recognizer often misplaces. Then
  refine with the pitch-class alignment above in a narrow window. When the automatic alignment ends at the edge of its
  search, or disagrees with the words, compare the onsets of the long notes with the guide's.
- **Choose an anchor and say so.** A singer can stretch the start of a phrase and land its long note where the guide
  does. Anchoring on the long or stressed note and anchoring on the start can differ by a few hundred milliseconds.
  Pick one, report the other, and leave the choice to listening.
- **Limits.** On a low sung voice the recognizer swapped short words ("it" for "you") and words that sound alike. A
  different transcription isn't evidence of different lyrics, and the singer's word settles it. Giving the expected
  lyrics as a prompt and comparing the confidence of each word separates a doubtful word from a clear one, but the
  confidence doesn't measure how clear the word sounds to a listener. On sounds without speech, recognizers can
  produce whole phrases that were never there.

## Pitch and notes

- **Tuning.** Measure tuning against the nearest semitone, on the middle 60 % of each note, so the scoops at the ends
  don't count. The take had a median deviation of 16 cents, and only 5 notes of 250 ms or more were over 25 cents.
- **Signs of pitch correction.** On a pitch curve taken from a separation without instruments, and on notes long
  enough to have a middle, look at how much the pitch moves inside each note, how much of the note sits within a few
  cents of its median, how long the glides between joined notes last and whether notes start below or above and slide
  in. Notes that stay nearly flat with very short glides point to strong correction. Notes that move and slide point
  to a natural voice or light correction. These are signs, not proof of a process, since a singer can be very steady
  and a correction can be set to keep the glides.
- **A second take or a copy.** Compare the median pitch of the lead and of the double note by note. Small differences
  that change from note to note are a sign of a second sung take, and no difference at all a sign of a copy. Neither
  proves how the double was made. If the backing separation carries some of the lead, the difference shrinks toward
  zero, so check that first. The timing between the two wasn't resolved by correlating their envelopes, which often
  peaked at the edge of the search window.
- **Notes that differ from the guide.** With the octave removed, a note that sits on a semitone but far from the
  guide's note is a different note, not bad tuning. Check which note the harmony supports with the accompaniment's
  chroma at that moment. Of nine notes that differed from the guide, four had the guide's pitch class clearly stronger
  in the accompaniment (1.00 against 0.30, for example). Those are questions for a new take, and tuning shouldn't
  move them.

## Comparing versions of a take

Check these two things before reading small differences between processed versions as an effect of the processing.

- **How much the measure moves on its own.** Track the same file twice with the same settings. A neural pitch tracker
  on a GPU returned different frame curves on two runs of one file, and the per-note summary of an untouched take moved
  by a few cents between runs. Differences between versions within that spread don't separate them.
- **Which frames a note's figure comes from.** When notes are found by mapping the take onto the guide (DTW, for
  example), a short note's window can fall on different frames in each version, such as the top of a slide in one and
  the next note in the other, and its deviation jumps although the audio there didn't change. Compare the two pitch
  curves frame by frame over that note before blaming the processing.

## The reverb of a reference vocal

A stem that keeps the vocal's reverb shows it after each phrase. Measure the level a short time after the phrase ends
against the phrase, and the slope of the fall over the next half second or so. Use only phrases followed by a pause
long enough to hold the tail, and read the result as an estimate when few phrases qualify, since an instrument or the
next phrase can fill the tail.

## A reference vocal as a mixing target

Measures of a reference vocal guide the mix of another voice only as far as the two are alike. These points come from
a lead sung an octave below the reference, mixed in REAPER 7.86.

- **Register, formants and harmonics.** In another register the fundamental and the lower harmonics fall in other
  octave bands, while the formants follow the vowel and the singer's vocal tract more than the pitch. So the
  reference's octave profile and its low cut don't carry over as they are. Set the low cut from the lowest note this
  singer sings (see the plosives section below). Read each band against where this voice's harmonics and formants sit,
  and against what the arrangement puts in that band, since the reference's EQ also answered its own arrangement. A
  presence gap that only a very large boost would close is a choice for listening, because the boost would change the
  voice's character.
- **Where the phrase ends.** Measure a tail from where the voice really stops, not from the end of the line in the
  guide. Take the last frame within a fixed distance of the phrase's loud frames, and keep that distance above the
  noise floor of the recording between words, or the search finds the noise.
- **Level with the reverb return.** When the voice is matched to the accompaniment by loudness, measure the voice
  together with its reverb return. The send adds loudness, so after changing it, measure again and correct the voice's
  fader.
- **A modulated reverb.** Its tail changes from one render to the next (see the ValhallaVintageVerb note in the plugins
  skill), so take the tolerance on the tail level from the spread between repeated renders.
- **Dynamics with the reverb in.** A crest factor or another dynamics figure measured on the voice with its reverb
  mixes the compressor with the reverb filling the gaps between words and with the EQ changing the peaks. A difference
  from the dry voice can't be credited to the compressor alone. To judge the compressor, measure a render of the voice
  without the send. The dry take's own figure depends on the noise between words too.

## Comparing ambience variants at equal loudness

Observed while comparing reverb and delay returns on one lead voice in REAPER 7.86, each variant with the same chain
before the fader and its returns on post-fader sends.
- **The direct voice moves.** Matching the total loudness of the voice and its returns lowers the voice's fader by a
  different amount in each variant. Record that offset with each variant, since a variant with a louder return also
  has a quieter direct voice. That offset isn't the loudness of the returns on their own, because the direct sound and
  the returns overlap and add as signals, not as separate loudness figures.
- **The returns against the direct voice.** Where the path before the fader is deterministic, subtract the variant
  without returns, scaled by the fader offset, from each variant, and measure what is left against the scaled direct
  voice. Confirm first with a null test that two renders of the dry path are identical. A modulated reverb stays in
  the residual, which is what is measured. The subtraction holds only when the two renders line up to the sample
  (same start, latency compensated the same way), the direct path is the same in both, and nothing nonlinear is shared
  after the sum (a bus or master compressor, a limiter or a saturator), since that would mix the returns into the
  direct part.
- **A delay's time.** Correlate that residual with the direct voice at several lags. For a simple delay with a single
  tap, the lag of the peak confirms the time that was set. Several taps, feedback or a periodic source (a sustained
  note, a repeated rhythm) can give several peaks or an ambiguous one.
- **Left and right.** The correlation between the channels shows how much a return decorrelates the sides. It
  depends on the window it is measured over and on what is playing in it (phrases, pauses, tails), so compare variants
  over the same windows. It isn't a measure of the width a listener hears, so read it as a sign of the difference
  between variants.
- **Level variants of one mix.** To compare a part at several levels with its ambience, multiply one render of the
  part together with its returns by each gain offline and add it to the fixed accompaniment. Every level then keeps
  the same balance between the direct sound and the returns, and they all share one render of a modulated reverb.
  - This stands in for moving the fader only when every path that should follow the gain does follow it in
    proportion (post-fader sends, no pre-fader send left out) and nothing whose behavior depends on level comes after
    the point of adjustment, on the part's track, on the returns or on the master (a compressor, a limiter, a
    saturator, a gate or a level-keyed effect).
  - Write the same gain into the editable project's fader as a plain number (see Editing a saved project as text in
    the `reaper` skill), then confirm by render that the project matches the offline version. With a modulated
    reverb, judge that match against the spread between repeated renders of the project, not against a null.

## Tuning without changing the performance

- **How.** Shift whole notes, not frames. Praat's PSOLA through parselmouth (`To Manipulation`, multiply the pitch
  tier over each note with ramps of about 40 ms, `Get resynthesis (overlap-add)`) keeps the formants. Because the
  whole contour of the note moves by one factor, the vibrato, the entry and the exit stay as sung.
- **Where.** Take only the corrected notes from the resynthesis, with short crossfades where the factor is still 1,
  and keep the rest of the take sample for sample.
- **Measured on 5 notes corrected by 75 % of their deviation.** They went from −40 to +46 cents to −16 to +2 cents.
  The vibrato changed by at most 3 cents and the level by at most 0.2 dB. The resynthesis left a small coloration in
  those notes, up to −1.6 dB between 800 Hz and 6 kHz, which is worth reporting.
- **Check the two versions.** Run them through the same chain and compare them outside the corrected notes. With the
  same compressor and de-esser, the two differed by −86 to −90 dBFS there.
- **Compose processed regions safely.** When a take is corrected region by region (one phrase or recorded clip at a
  time) and the regions overlap, writing each result straight into the output lets a later region overwrite what an
  earlier one already corrected. In one assembly that switched abruptly from corrected to uncorrected audio inside a
  note and left a large step in the waveform. Process each region into its own buffer and check the result for sample
  steps against the input.
  - Where two processed versions cover the same stretch of the same recording, join them with a crossfade over the
    overlap.
  - Where two different phrases overlap in the music (the end of one clip under the start of the next), both have to
    stay. Add their buffers rather than crossfading between them, so neither phrase loses its end or its start.

## Which notes to touch (an experimental method)

Use this to decide what to look at, not as a rule for what to correct. The numbers are working values from one
project, and none of them makes a correction musically right. Always offer the untouched version next to the tuned
one.

- **A measured note may not be a note.** Segmenting by pitch runs merges glides, turns and bends with the notes around
  them, so a "note" whose median sits 40 cents off can be a slide that never stops there. Read the f0 in short windows
  (100 ms worked) before deciding.
- **Sort what's found.**
  - A stopped note keeps its f0 near one value. What was used: the range from the 20th to the 80th percentile inside
    the note, without its first and last 40 ms, at most 60 cents, and the medians of its two halves within 50 cents.
  - A glide or turn crosses semitones on its way. It is part of the performance, so leave it.
  - A passing note is short and leads to the next one. Leave it.
  - A note that sits steady on a semitone other than the guide's is a melodic choice. Judge it against the harmony,
    not as tuning (see Pitch and notes).
- **Short notes fool the statistics.** With the ends trimmed, a falling note of 0.2 s had few frames left and passed
  both tests. Look at its frames.
- **Choose the target from the music.** The nearest semitone isn't always the note the line aims at. A note held
  between two semitones would have gone to the wrong one by that rule. The line settled on the other one right after,
  and other takes sang it there. Check where the line settles, which pitch classes the accompaniment holds at that moment, and
  how other takes sing the passage. When they disagree, leave the note alone.
- **Correctors set to the nearest chromatic semitone.** Set that way, a corrector moves a note sung more than
  50 cents from its target toward the neighboring semitone, so it can't bring that note back. A target taken from the
  guide's melody can. Find such notes first and decide them by ear, or give them their target by hand. Limiting the
  corrector to a scale or key doesn't solve it either. It still sends each note to the nearest note of that scale,
  which need not be the note of the melody. Only target notes taken from the melody set it.
- **The guide's notes may not be the singer's.** A difference of more than half a semitone from the guide isn't by
  itself a tuning error, and the nearest semitone isn't by itself the target. Decide from the harmony, the line the
  singer means and the singer's own transitions. When notes are found from the guide's timing, also check that the
  singer holds one pitch inside the guide's note window. In one take sung with its own phrasing, the pitch inside more
  than half of the windows that were corrected moved by more than 50 cents (interquartile range), because the window
  covered a transition or a glide, and one constant shift was applied over it.

## Artifacts of alignment and tuning tools

Better alignment or tuning figures don't show that a processed version is clean. Compare it with the manual assembly
for these.
- **Frozen cycles.** A time stretch can hold a sound by repeating one waveform cycle. A sustained sung note is
  periodic too, so periodicity alone isn't the sign. In short windows (50 ms worked), find the period by
  autocorrelation and take the RMS of the window minus itself shifted by one period, in dB relative to the window's
  RMS. Do it on the processed version and on the source at the same place. In one take, a sustained note in the
  source measured −12.6 dB, and no window of the source went below about −31 dB. The processed version had stretches
  up to about 1 s where the difference was exactly zero, which the calculation shows as −240 dB, the floor set by the
  small constant added before the logarithm. Look for repetitions far more exact than anything in the source.
- **Steps in the waveform.** A detector of sample steps measured against the local level of the derivative found
  discontinuities, while one built on short bursts of energy above 3 kHz also flagged every consonant. Compare the
  steps in the processed version with those in the source, since a recording can carry its own. A step is technical
  evidence of a discontinuity, not proof of an audible click, which depends on its size, the level around it and the
  mix, so confirm by listening where it matters.
- **New content above the source's band.** A lossy source often has almost nothing above its encoder's low-pass, and
  where that cut sits depends on the codec, the encoder and its settings, so measure it on the source. In one AAC
  recording, the power spectral density averaged over the file (Welch, 8,192 points, dB relative to full scale squared
  per hertz) was near −170 dB from 19 kHz up, against about −85 dB at 8 kHz. Energy appearing there in a processed
  version points to where to look for a discontinuity. In 2 ms frames after a high-pass at 19.5 kHz (mean square in
  dBFS), one step in a processed version reached −52 dBFS, 64 dB above the same frame of its input. This is a
  pointer, not proof of a click, because resynthesis, saturation and other processing can also add content up there.
  Confirm with the waveform step at that instant.
- **Time maps.** A DTW between the manual assembly and the processed version shows where a tool shifted, compressed or
  held time. Where the tool deformed the most, the map is least reliable, so check the largest shifts with a measure
  that doesn't use it, such as the syllable onsets.

## Joining two takes

- **Cut where nothing is sung.** Look for a pause or an unvoiced consonant near the word boundary, using the take's
  level and periodicity, and cross-fade there.
- **Only when the cut has to fall on voiced sound.** In connected words the quietest point can still be voiced. Then
  move the cut to where both takes have nearly the same pitch, shift the incoming take by at most a period so its
  waveform correlates best with the outgoing one around the cut, and cross-fade over a few periods (30 ms worked on a
  low voice). Check the pitch of both takes at the cut afterwards.
- **Match the level** of the incoming phrase to the same phrase in the outgoing take before joining.

## Plosives and handling noise

- **Tell a burst from the voice.** A low voice's fundamental can sit near or below 110 Hz, so energy from 20 to 80 Hz
  also rises on sustained low notes and flags them as plosives. Compare the band below about 100 Hz with the band
  above about 150 Hz in 10 ms windows. A plosive or a handling bump shows the low band well above the upper one for
  tens of milliseconds, without a pitch.
- **Check the chain's own filter.** A vocal low cut placed below the lowest sung note leaves most of a burst at 80 to
  90 Hz in place, so measure the burst after the chain.
- **Treat it where it is.** When the bump lies before the singing, move the item's edge. When it is part of a word,
  filter only that span in a copy of the take, with short crossfades, and keep the rest identical to the original.
  One take used a high-pass at 150 Hz over each "p", which brought the low band of the burst near the other phrases'
  level in the mix. That cutoff isn't a rule. It depends on the lowest sung note and on what the consonant carries,
  and a filter can thin the consonant, so measure it in the mix and listen.
