// Campus + phone header: one seamless paused GSAP timeline (window.tl) for capture.js.
gsap.registerPlugin(SplitText);
const COLS = 7, ROWS = 7;
const grid = document.getElementById("grid");
for (let i = 0; i < COLS * ROWS; i++) grid.appendChild(document.createElement("i"));
const cells = [...grid.children];
let seed = 44;
const rand = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
const palette = ["#24597A", "#2E86AB", "#2E86AB", "#F2B33D"];
const dots = [...document.querySelectorAll(".dots span")];
const chars = SplitText.create(".name .line", { type: "words,chars" }).chars;

const SLIDE = 1.7, N = 4, START = 1.4, END = START + SLIDE * N; // ads run START..END
const tl = gsap.timeline({ paused: true, defaults: { ease: "power4.out" } });

// Intro (the campus photo stays put so the loop never flashes)
tl.from(".logo", { scale: 0, rotate: -120, duration: 0.9, ease: "back.out(1.8)" }, 0.05)
  .from(chars, { yPercent: 120, duration: 0.9, stagger: 0.028 }, 0.2)
  .from(".role", { y: 18, opacity: 0, duration: 0.8 }, 0.7)
  .from(".bar", { scaleX: 0, duration: 0.8, ease: "expo.out" }, 0.9)
  .from(cells, { scale: 0, opacity: 0, duration: 0.5, ease: "back.out(2)",
                 stagger: { grid: [ROWS, COLS], from: "center", amount: 0.6 } }, 0.3)
  .from(".phone", { y: 260, rotate: 14, duration: 1.1, ease: "back.out(1.3)" }, 0.35)
  .from(".shadow", { scaleX: 0.2, opacity: 0, duration: 1 }, 0.5);

// Phone bobbing (whole cycles inside the loop)
const BOB = (END - START) / 4;
for (let k = 0; k < 4; k++) {
  const at = START + k * BOB;
  tl.to(".phone", { y: -8, duration: BOB / 2, ease: "sine.inOut" }, at)
    .to(".phone", { y: 0, duration: BOB / 2, ease: "sine.inOut" }, at + BOB / 2)
    .to(".shadow", { scaleX: 0.8, opacity: 0.6, duration: BOB / 2, ease: "sine.inOut" }, at)
    .to(".shadow", { scaleX: 1, opacity: 1, duration: BOB / 2, ease: "sine.inOut" }, at + BOB / 2);
}

// Ads slide across the screen
tl.set(dots[0], { backgroundColor: "#fff" }, 0);
for (let i = 1; i < N; i++) {
  const at = START + SLIDE * i - 0.45;
  tl.to(".slides", { xPercent: -100 * i, duration: 0.45, ease: "power3.inOut" }, at)
    .to(dots[i - 1], { backgroundColor: "rgba(255,255,255,.45)", duration: 0.2 }, at + 0.2)
    .to(dots[i], { backgroundColor: "#fff", duration: 0.2 }, at + 0.2);
}

// Commits lighting up on the grid
for (let t = START; t < END - 0.8; t += 0.4) {
  for (let k = 0; k < 2; k++) {
    const cell = cells[Math.floor(rand() * cells.length)], at = t + k * 0.1;
    tl.to(cell, { backgroundColor: palette[Math.floor(rand() * palette.length)], scale: 1.2, duration: 0.3, ease: "power2.out" }, at)
      .to(cell, { backgroundColor: "rgba(19,41,61,.82)", scale: 1, duration: 0.8, ease: "power2.inOut" }, at + 0.7);
  }
}

// Outro back to the starting state
tl.to(chars, { yPercent: -120, duration: 0.55, ease: "power3.in", stagger: 0.012 }, END)
  .to([".role", ".bar"], { opacity: 0, y: -10, duration: 0.45, ease: "power2.in" }, END + 0.05)
  .to(".logo", { scale: 0, rotate: 120, duration: 0.5, ease: "back.in(1.6)" }, END + 0.1)
  .to(cells, { scale: 0, opacity: 0, duration: 0.4, ease: "power2.in", stagger: { grid: [ROWS, COLS], from: "edges", amount: 0.4 } }, END)
  .to(".phone", { y: 260, rotate: 14, duration: 0.7, ease: "back.in(1.2)" }, END)
  .to(".shadow", { opacity: 0, duration: 0.5 }, END + 0.1)
  .set({}, {}, END + 1.0);
window.tl = tl;
