# The cloth video

`cloth.mp4` (1080×1350, about 30 s) plays Fig. 2 of the launch page, the Constitution cloth, from 1788 to 1992.
It opens on the question "How much of the 1787 Constitution survives?", gives each date a short note on the
amendment, keeps two counters on screen (the share of the words of 1787 that survive under our map, and the share
of today's text that is from 1787), outlines the rows that change on each date, and ends on a card with the answer.
`cloth-poster.png` is its last frame. Every number in it comes from the built page (`launch/index.html`), which
`launch/build.py` checks against the data; the short notes on the amendments (`G` in `record.mjs`) are written by
hand. Codex, Kimi and a human reviewer critiqued an earlier cut; Codex checked this one
(`reports/reviews/launch-video-*.md`).

To make it again (macOS or Linux, with Chrome, Node 22+ and ffmpeg):

    V=$(mktemp -d); mkdir -p $V/frames; cp launch/index.html $V/page.html
    CHROME=/path/to/chrome node launch/video/record.mjs $V      # one PNG for each date in $V/frames
    python3 -I launch/video/encode.py $V                       # writes $V/cloth.mp4

The video is a picture of the page, not a separate source: if the data change, make it again.

## The voiced version

`cloth-voice.mp4` (about 48 s) is the same frames with a narration, for places where people watch with sound
(YouTube Shorts, Reels, LinkedIn). On X, where videos start muted, use `cloth.mp4`.

The narration is an AI voice: ElevenLabs, the library voice "Valerius" (model eleven_v4), one take of
`voice-script.txt`, saved as `voice.mp3`. `voice-words.json` keeps the start time of the words that the timing uses,
from the same take. `voiced.py` starts each key frame when the narrator says its year, plays the audio 12% faster
(the pitch is kept), and zooms slowly on the first frame:

    python3 -I launch/video/voiced.py $V      # after record.mjs; writes $V/cloth-voice.mp4

The script uses only claims that the silent video makes; a new take needs new word times in `voice-words.json`.
