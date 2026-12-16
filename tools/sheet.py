import os, sys
from PIL import Image, ImageDraw

src, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
files = sorted(f for f in os.listdir(src) if f.endswith((".img", ".png")))
T = 220
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * T, rows * (T + 18)), (40, 160, 200))
d = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    try:
        im = Image.open(os.path.join(src, f))
        info = im.mode + " " + "x".join(map(str, im.size))
        im = im.convert("RGBA")
        im.thumbnail((T - 6, T - 6))
        x, y = (i % cols) * T, (i // cols) * (T + 18)
        sheet.paste(im, (x + 3, y + 3), im)
        d.text((x + 3, y + T), f[:-4][:22] + " " + info[:14], fill=(0, 0, 0))
    except Exception as e:
        print("bad", f, e)
sheet.save(out)
print(out, sheet.size, len(files))
