# The cloth video

`cloth.mp4` (1080×1350, about 20 s) plays Fig. 2 of the launch page, the Constitution cloth, from 1788 to 1992.
`cloth-poster.png` is its last frame. Every number in it comes from the built page (`launch/index.html`), which
`launch/build.py` checks against the data.

To make it again (macOS or Linux, with Chrome, Node 22+ and ffmpeg):

    V=$(mktemp -d); mkdir -p $V/frames; cp launch/index.html $V/page.html
    CHROME=/path/to/chrome node launch/video/record.mjs $V      # one PNG for each date in $V/frames
    python3 -I launch/video/encode.py $V                       # writes $V/cloth.mp4

The video is a picture of the page, not a separate source: if the data change, make it again.
