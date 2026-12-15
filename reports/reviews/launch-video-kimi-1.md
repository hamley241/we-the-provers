• I'll read the prompt and look at all four frames in parallel.

• Now let me look at the source files and supporting materials to ground the critique in the actual code.

• Let me check the remaining files and the page source for the cloth figure's CSS.

• I have the full picture of the frames and code. Let me probe the actual video timing and verify a couple of frames I'm unsure about (the two 1933 frames), plus check how not-yet-ratified threads are hidden in the page JS.

• I have everything I need — verified the frames against the video itself (duration 19.6 s confirmed, and the two ambiguous 1933 frames are 23 Jan and 15 Oct and 5 Dec 1933, all correct). Cleaning up my temp extracts, then the critique.

• # Critique: `cloth.mp4` (1080×1350, 19.6 s, 21 frames)

  I read `prompt.txt`, all four provided images, and cross-checked against `launch/video/record.mjs`, `encode.py`, `launch/page.html`, and the video itself. No files were changed.

  ## What works

  - **The core metaphor survives a phone screen.** Growth of color blocks + hatching reads even small; the 72 px year, the mono-bold readout line, and the legend hierarchy are strong.
  - **The percentage arc is a good silent narrative device**: 100% → 91% → 82% → … → 58% needs no audio and no post text.
  - **The numbers are trustworthy.** I spot-checked several (BoR +462; XIII cuts 52 words = the fugitive-slave clause exactly; Art V proviso = 36 words; final 4,048/4,483 = 90.3% ✓ "about 9 in 10"), and `launch/build.py` checks the cloth counts against F4. Dates check out too — including the nicely rigorous 15 Oct 1933 frame, which correctly applies Amendment XX §5's effective date rather than its ratification day.
  - **Dwell-proportional timing and the ~3 s final hold** (confirmed: 1.45 + 1.44 s) are the right skeleton.

  ## Problems, ranked by impact

  **1. The video tells a word-count story, not the story — and hides it behind roman numerals. (Comprehension, highest impact)**
  Every note is mechanical: "Amendment XIII adds 47 words. Amendment XIII cuts 52 words of Article IV, Section 2." Nothing tells a general viewer that 1865 is abolition, 1920 is women's suffrage, 1933 is Prohibition's repeal. A viewer finishes knowing *that* the text changed, not *what* changed. Roman numerals (XI, XII, XVII, XXVII) add translation work on top.
  *Fix (record.mjs only):* transform `#cl-ev` text before each screenshot — arabic numerals plus a gloss table, e.g. `Amendment 13 — abolishes slavery: adds 47 words, cuts 52 of Article IV, Section 2.` Since `encode.py` derives durations from `captions.json` lengths, longer glossed notes automatically get more screen time. Also replace the repeated jargon tail `; the words stay (our map)` with `; they stay in the text`.

  **2. The first second doesn't hook.**
  f000 gets 0.4 s and is the sparsest frame: title, all-black bars, ~300 px of dead space below (see #4), and the readout far away. The best available hooks — the colorful end state and the "9 in 10" payoff — are unused, and the 1788→1791 cut at 0.4 s is a hard flash (reduced-motion is set, so no transition).
  *Fix (encode.py + record.mjs):* open on f000 for ~1.2–1.5 s (`dur[0] = 1.2` instead of 0.4), and add a kicker to the subtitle in `v.innerHTML`: a second line like `In the end, about 9 in 10 words of 1787 still operate.` Stronger alternative: one opening frame of the 1992 end state with the question "How much of this is the original text?", then run 1788→1992.

  **3. The ending never lands the claim — and risks contradicting the post.**
  The post says "About 9 in 10 words of 1787 still operate"; the final frame says "58% … are words of 1787." Both are true, but the video never shows the 90% figure, and a skimming viewer can read 58% as a contradiction. The ~3 s hold is spent on "Amendment XXVII adds 24 words" — the least interesting event in the video.
  *Fix (record.mjs):* special-case the last frame — append a takeaway line computed from the readout itself: `4,048 of the 4,483 words of 1787 — about 9 in 10 — still operate.` Optionally fade to white at the loop seam via one extra ffmpeg pass.

  **4. Dead space: reserved slots for not-yet-ratified amendments.**
  The page keeps layout stable with `.th.no{opacity:0}` (page.html:213); invisible threads still occupy their rows, so early frames have a big blank band between the cloth and the readout — worst in the hook frame. In the video each frame is an independent screenshot, so nothing would jump.
  *Fix (record.mjs injected CSS):* `#vid .th.no{display:none!important}`. The cloth then grows downward as amendments arrive — the growth itself becomes more visible — and the readout/legend ride up.

  **5. The longest notes are unreadable at 1.0 s.**
  encode.py caps dwell at 1.0 s, but f002 is ~27 words and f008 ~41 words; 40+ words at 23 px in 1.0 s while the graphic changes is impossible.
  *Fix (encode.py):* raise the cap and base rate, e.g. `min(1.5, 0.6 + 0.035 * len(c.split()))`. Combined with the shorter tail in #1, total runtime grows to ~23 s — well within X's limits. (If 23 s feels long, split f008 into two frames.)

  **6. "Operative words" and the dotted marks are never explained in the video.**
  The page defines both in `.caveat` — and record.mjs hides `.caveat`. The subtitle defines only hatching; the first dotted box appears at 0.4–1.4 s unexplained; the legend's "words kept, read with a later amendment (our map)" is jargon, and it doesn't even cover the 1808 frame, where the *same* dotted mark means "expired by their own terms."
  *Fix (record.mjs):* extend the subtitle: `Each thread is one provision, coloured by when it was ratified. Hatched words were cut by a later amendment; boxed words are read differently after one. "Operative" means still in force.` Space exists once #4 reclaims the dead band.

  **7. Threads and hatching are thin at 8 px.**
  The 3 px-on/5 px-off hatch inside an 8 px bar reads as "texture," and short cuts (22 words ≈ 30 px wide) are four diagonal dashes. With #4 there's vertical budget, but not much: the 1992 frame already fills the cloth area (~580 px of ~600 available).
  *Fix (record.mjs CSS):* `#vid .th{height:9–10px}` and a bolder hatch, e.g. `repeating-linear-gradient(135deg,var(--c) 0 4px,transparent 4px 9px)`. Check the 1992 frame for overflow; if it overflows, keep 8 px and only coarsen the hatch.

  **Minor:** three consecutive frames say "1933" (the readout disambiguates, but full dates in the big `.date` would be clearer); orange/olive may collide for color-blind viewers (black/blue/teal/purple/magenta are safe); the loop seam last→first is a hard cut.

  **Accuracy:** I found no factual errors in what is shown — counts, dates, and the effective-date handling are right; the disclaimer footer ("cuts follow our supersession map, not a legal ruling") is good and should stay.

  ## The 3 changes I would make first

  1. **Gloss the notes and arabicize the numerals in `record.mjs`** (#1) — transforms comprehension for a general audience at zero cost to the pipeline; `encode.py` then allocates time automatically via `captions.json`.
  2. **Fix the bookends** (#2, #3): hold f000 ~1.2 s with a kicker line stating the 9-in-10 claim, and put the payoff line on the final frame — the video becomes self-contained: hook states the claim, body shows the evidence, ending restates it.
  3. **Kill the dead space and thicken the threads** (#4, #7): `#vid .th.no{display:none!important}` plus 9–10 px bars and a coarser hatch — tighter framing, a bigger-looking cloth, and hatching that reads as "cut" on a phone.

  Everything else (#5's longer dwell, #6's subtitle definitions) is a small follow-up diff on top of these.

