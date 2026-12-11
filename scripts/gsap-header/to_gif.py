# usage: python to_gif.py <frames_dir> <out.gif> <fps>
# Shared palette + transparent rounded corners; Pillow stores only the changed area of each frame.
import sys, glob
from PIL import Image, ImageDraw
d, out, fps = sys.argv[1], sys.argv[2], float(sys.argv[3])
files = sorted(glob.glob(d + "/*.png"))
fr = [Image.open(f).convert("RGB") for f in files]
W, H = fr[0].size
mont = Image.new("RGB", (W, H * 6))
for i, k in enumerate(range(0, len(fr), max(1, len(fr) // 6))):
    if i < 6: mont.paste(fr[k], (0, H * i))
pal = mont.quantize(255, method=Image.Quantize.MEDIANCUT)
mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=16, fill=255)
inv = Image.eval(mask, lambda v: 255 - v)
q = []
for f in fr:
    p = f.quantize(palette=pal, dither=Image.Dither.NONE); p.paste(255, mask=inv); q.append(p)
q[0].save(out, save_all=True, append_images=q[1:], duration=round(1000 / fps), loop=0, transparency=255, disposal=1, optimize=False)
