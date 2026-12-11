// usage: node capture.js <out.gif>   (needs gsap + playwright-core installed, Chrome, ffmpeg)
const { chromium } = require("playwright-core");
const { execFileSync } = require("child_process");
const fs = require("fs"), path = require("path"), os = require("os");
const FPS = 15;
(async () => {
  const out = path.resolve(process.argv[2] || "header.gif");
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "hdr-"));
  const gsapDir = path.dirname(require.resolve("gsap/dist/gsap.min.js"));
  const b = await chromium.launch({ executablePath: process.env.CHROME || "/usr/bin/google-chrome", args: ["--no-sandbox"] });
  const p = await b.newPage({ viewport: { width: 1200, height: 280 } });
  await p.goto("file://" + path.join(__dirname, "banner.html"));
  await p.evaluate(() => document.fonts.ready.then(() => true));
  for (const f of ["gsap.min.js", "SplitText.min.js"]) await p.addScriptTag({ path: path.join(gsapDir, f) });
  await p.addScriptTag({ path: path.join(__dirname, "banner.js") });
  const dur = await p.evaluate(() => tl.duration());
  const n = Math.round(dur * FPS);
  const el = await p.$("#banner");
  for (let i = 0; i < n; i++) {
    await p.evaluate((t) => { tl.seek(t, false); }, i / FPS);
    await el.screenshot({ path: path.join(dir, String(i).padStart(4, "0") + ".png"), omitBackground: true });
  }
  await b.close();
  execFileSync("ffmpeg", ["-loglevel", "error", "-y", "-framerate", String(FPS), "-i", path.join(dir, "%04d.png"),
    "-vf", "split[a][b];[a]palettegen=max_colors=64:stats_mode=diff:reserve_transparent=1[p];[b][p]paletteuse=dither=none:diff_mode=rectangle:alpha_threshold=128",
    "-loop", "0", out]);
  console.log(`${n} frames, ${dur}s -> ${out} (${(fs.statSync(out).size / 1024).toFixed(0)} KB)`);
})();
