Overall: the concept is strong and visually distinctive, but the current cut asks viewers to read far more than the pacing and phone-sized typography allow. Most people will understand “the Constitution grows over time,” but not the precise argument.

What works:

- The 4:5 format is excellent for the X feed.
- The clean editorial design, stable row order, large year, and accumulating colors make the historical progression satisfying.
- The palette works at full size, and black versus colored amendments is immediately legible.
- Silent autoplay is appropriate; nothing depends on narration.
- Holding the final state for roughly three seconds is the right instinct.
- The figures appear internally consistent. I found wording and denominator problems, not an obvious numerical error.

## Problems, ranked by impact

1. **The event captions are impossible to read at this speed.**

Several frames contain 25–35 words for only one second. The formula in [encode.py](launch/video/encode.py:12) effectively budgets `0.03 s` per word and then caps everything at one second. That is scanning time, not reading time.

Concrete fix:

- In `record.mjs`, convert events to compact labels, preferably one line:

  `17th Amendment · +134 words · 42 original words superseded`

  `20th Amendment · −20 words from Article I §4`

- Keep captions under about 10–12 words.
- In `encode.py`, use about 1.2 seconds for simple frames and 1.6–2 seconds for frames with two events. If the full sentences remain, the video needs to be much longer.
- Hold the opening for at least one second. Its current 0.4 seconds is especially abrupt.

2. **The video and post appear to give competing answers: 90% versus 58%.**

The post says roughly 9 in 10 original words still operate: `4,048 / 4,483 ≈ 90%`. The video emphasizes that `4,048 / 6,933 ≈ 58%` of today’s mapped text is original. Both are valid, but almost nobody will infer the denominator switch while scrolling.

Concrete fix: show both explicitly, in this order:

> Original words remaining: 4,048 of 4,483 — 90%  
> Share of today’s 6,933-word text: 58%

Use the 90% figure as the headline because it matches the post. Make 58% the secondary finding.

3. **The important information is too small on a phone.**

At an approximately 360-pixel feed width:

- 26-pixel body copy becomes about 9 apparent pixels.
- The 23-pixel event text becomes under 8 pixels.
- The 19-pixel legend becomes about 6 pixels.
- An 8-pixel thread becomes roughly 2.7 pixels high.

The title and year survive; the caption, legend, footer, hatching, and dotted marks do not. X recompression will further soften the diagonal pattern.

Concrete CSS changes in [record.mjs](launch/video/record.mjs:23):

- Subtitle: 32–34px.
- Count line: 36–38px.
- Event line: 32–34px.
- Simplified legend: at least 30px.
- Threads: 10px high with 2px gaps.
- Hatching: approximately 4px colored / 6px white, rather than the current fine 3px/8px pattern.
- Remove the footer from intermediate frames or make it a final-frame element. At 20px it is decorative noise on a phone.

The palette itself does not need priority work; scale and pattern contrast do.

4. **The chart encoding is incomplete without the post text.**

The subtitle says each thread is a provision, but omits the crucial fact that thread length represents word count. The source page actually includes that explanation, but the recording removes it. “Colored by when ratified” is also slightly inaccurate: colors denote grouped ratification eras.

Use:

> One row per provision. Length = words. Color = ratification era. Hatching = words our map treats as superseded.

Also transiently highlight and label the affected row when a caption names it. Otherwise “42 words of Article I, Section 3” appears while the viewer has no way to locate that provision.

5. **Some legal/model wording is too categorical.**

“Cut by a later amendment” sounds like the original document was edited. The tiny footer qualifies this, but nobody can read it in-feed. Likewise, “still operate” is stronger than the model supports: the count includes the attestation and words that expired by their own terms.

Safer wording:

- “Our map treats these words as superseded.”
- “Remain in our operative-text map,” rather than “still operate.”
- “Mapped text” or “words retained by the map,” rather than an unqualified “operative words.”

There is also a concrete legend error: the dotted marks cover both later-modified words and clauses that expired by their own terms, but the legend says only “read with a later amendment.” Rename it:

> words retained, but later modified or time-limited

Or give modified and expired passages separate patterns.

The opening date needs similar care. June 21, 1788 was the ninth ratification; the federal government began functioning under the Constitution on March 4, 1789. Label the frame “At the ninth ratification” rather than implying the entire government was already operating. The distinction is confirmed by the [National Archives](https://www.archives.gov/founding-docs/constitution-q-and-a).

6. **Showing only the year makes repeated dates look like duplicate frames.**

There are two 1913 frames and three 1933 frames, for genuinely different dates. Because [record.mjs](launch/video/record.mjs:42) deliberately strips the day and month, the changes can look like a playback glitch.

Concrete fix: show `3 FEB 1913`, `8 APR 1913`, `23 JAN 1933`, and so on. Keep the year large if desired, with the day and month directly above it.

7. **The first second informs, but does not hook.**

“The US Constitution, 1788 to 1992” reads like a museum label. During the first second the viewer barely has time to orient before the Bill of Rights appears.

Create a one-second opening card in `record.mjs`:

> **90% of the original Constitution’s words remain in our map**  
> Watch 204 years of amendments reshape the text.

Then begin the cloth. Alternatively, ask “How much of the original Constitution survives?” and answer on the final card.

8. **The ending pauses correctly but does not deliver a conclusion.**

The final frame merely says the 27th Amendment added 24 words. That is chronologically correct, but it is not the point of the video.

After showing the 27th Amendment briefly, generate a separate summary frame and hold it for 2.5–3 seconds:

> **1992**  
> **4,048 / 4,483 original words remain — 90%**  
> They make up 58% of today’s mapped text.  
> *Our supersession map, not a court ruling.*

That would make the ending useful even when the video is encountered outside the thread.

## The three changes I would make first

1. Replace every event sentence with a short, large caption and give frames at least 1.2–1.8 seconds.
2. Put the two denominators on screen explicitly: **90% of the original survives; 58% of today’s text is original**.
3. Add a real opening hook and a dedicated final summary card, while increasing the thread and hatch sizes for phone viewing.