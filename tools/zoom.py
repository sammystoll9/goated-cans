import sys
from PIL import Image
cut, out, bg = sys.argv[1], sys.argv[2], sys.argv[3]
names = sys.argv[4:]
ims = [Image.open(f"{cut}/{n}.png").convert("RGBA") for n in names]
H = max(i.height for i in ims)
W = sum(i.width + 20 for i in ims) + 20
col = {"dark": (11, 15, 20), "blue": (40, 160, 200)}[bg]
sheet = Image.new("RGB", (W, H + 40), col)
x = 20
for im in ims:
    sheet.paste(im, (x, 20), im)
    x += im.width + 20
sheet.save(out)
