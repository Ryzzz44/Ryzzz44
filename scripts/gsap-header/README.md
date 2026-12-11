# GSAP header

`assets/header.gif` is a GSAP timeline (`banner.js`) recorded frame by frame,
because GitHub READMEs can't run JavaScript. Same look and motion as the Portfolio site.

    npm i gsap playwright-core
    node scripts/gsap-header/capture.js assets/header.gif

Needs Chrome and ffmpeg. The previous floating-phone header is kept as `assets/header-phone.gif`.
