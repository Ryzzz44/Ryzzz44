# GSAP header

GitHub READMEs can't run JavaScript, so the header is a GSAP timeline recorded frame by frame.

- `campus.html` + `campus.js`: current header (campus photo, logo, name reveal, commit grid, floating phone cycling project ads).
- `banner.html` + `banner.js`: plain navy version, saved as `assets/header-grid.gif`.
- `assets/header-phone.gif`: the earlier non-GSAP phone header.

Rebuild (needs Chrome, ffmpeg, gifsicle):

    npm i gsap playwright-core
    node scripts/gsap-header/capture.js /tmp/raw.gif campus.html campus.js   # prints the frames folder
    python scripts/gsap-header/to_gif.py <frames folder> /tmp/h.gif 15
    gifsicle -O3 /tmp/h.gif -o assets/header-campus-gsap.gif
