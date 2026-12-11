// Builds one seamless, paused GSAP timeline (window.tl) that capture.js seeks frame by frame.
gsap.registerPlugin(SplitText);
const COLS = 19, ROWS = 7;
const grid = document.getElementById("grid");
for (let i = 0; i < COLS * ROWS; i++) grid.appendChild(document.createElement("i"));
const cells = [...grid.children];

// Seeded random so every render gives the same GIF.
let seed = 44;
const rand = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
const palette = ["#24597A", "#2E86AB", "#2E86AB", "#F2B33D"];

const chars = SplitText.create(".name .line", { type: "words,chars" }).chars;
const tl = gsap.timeline({ paused: true, defaults: { ease: "power4.out" } });

// Intro
tl.from(cells, { scale: 0, opacity: 0, duration: 0.6, ease: "back.out(2)",
                 stagger: { grid: [ROWS, COLS], from: "center", amount: 0.9 } }, 0)
  .from(chars, { yPercent: 120, duration: 0.9, stagger: 0.03 }, 0.15)
  .from(".eyebrow", { y: 16, opacity: 0, duration: 0.6 }, 0.3)
  .from(".role", { y: 20, opacity: 0, duration: 0.8 }, 0.7)
  .from(".bar", { scaleX: 0, duration: 0.8, ease: "expo.out" }, 0.9);

// "Commits" lighting up
for (let t = 1.6; t < 6.2; t += 0.45) {
  for (let k = 0; k < 5; k++) {
    const cell = cells[Math.floor(rand() * cells.length)];
    const at = t + k * 0.07;
    tl.to(cell, { backgroundColor: palette[Math.floor(rand() * palette.length)], scale: 1.18, duration: 0.3, ease: "power2.out" }, at)
      .to(cell, { backgroundColor: "#1C3A52", scale: 1, duration: 0.9, ease: "power2.inOut" }, at + 0.9);
  }
}

// Outro back to an empty banner so the loop is seamless
tl.to(chars, { yPercent: -120, duration: 0.6, ease: "power3.in", stagger: 0.015 }, 7.6)
  .to([".eyebrow", ".role"], { opacity: 0, y: -12, duration: 0.5, ease: "power2.in" }, 7.7)
  .to(".bar", { scaleX: 0, transformOrigin: "right", duration: 0.5, ease: "power2.in" }, 7.7)
  .to(cells, { scale: 0, opacity: 0, duration: 0.45, ease: "power2.in",
               stagger: { grid: [ROWS, COLS], from: "edges", amount: 0.6 } }, 7.6)
  .set({}, {}, 8.5);

window.tl = tl;
