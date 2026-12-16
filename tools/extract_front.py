import os, sys
import numpy as np, cv2
from PIL import Image

src, out, side = sys.argv[1], sys.argv[2], sys.argv[3]
names = sys.argv[4:]
os.makedirs(out, exist_ok=True)
THR = int(os.environ.get("THR", 236))

for name in names:
    im = Image.open(os.path.join(src, name + ".img")).convert("RGB")
    rgb = np.array(im)
    H, W = rgb.shape[:2]
    mask = (rgb.min(axis=2) < THR)
    # drop specks
    mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    ys, xs = np.where(mask)
    y_t, y_b = ys.min(), ys.max()
    if side == "left":
        x_edge = xs.min()
        # the front can is the tallest one: take the rim run at the top
        best = 0
        for y in range(y_t + 4, y_t + 90):
            row = mask[y]
            x = x_edge
            while x < W and not row[x]:
                x += 1
            s = x
            while x < W and row[x]:
                x += 1
            run = x - s
            if run > best: best, x_start = run, s
            if y > y_t + 20 and run > best * 1.25:  # neighbours merged in
                break
        x_l, x_r = x_start, x_start + best
    else:
        x_edge = xs.max()
        best = 0
        for y in range(y_t + 4, y_t + 90):
            row = mask[y]
            x = x_edge
            while x >= 0 and not row[x]:
                x -= 1
            e = x
            while x >= 0 and row[x]:
                x -= 1
            run = e - x
            if run > best: best, x_end = run, e
            if y > y_t + 20 and run > best * 1.25:
                break
        x_l, x_r = x_end - best, x_end
    w = x_r - x_l
    y_b -= int(float(os.environ.get("BOT", 0)) * (y_b - y_t))
    # silhouette: vertical sides, elliptical top and bottom (a can seen slightly from above)
    ell = max(6, int(w * 0.09))
    sil = np.zeros((H, W), np.uint8)
    cv2.rectangle(sil, (x_l, y_t + ell), (x_r, y_b - ell), 1, -1)
    cv2.ellipse(sil, ((x_l + x_r) // 2, y_t + ell), (w // 2, ell), 0, 180, 360, 1, -1)
    cv2.ellipse(sil, ((x_l + x_r) // 2, y_b - ell), (w // 2, ell), 0, 0, 180, 1, -1)
    # only the outer edge is against white, so clip it with the real mask on that side
    sil = sil.astype(bool)
    print(name, "x", x_l, x_r, "y", y_t, y_b, "w", w, "h", y_b - y_t)
    a = cv2.erode(sil.astype(np.uint8), np.ones((3, 3), np.uint8))
    alpha = (cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.9) * 255).astype(np.uint8)
    rgba = np.dstack([rgb, alpha])[y_t - 4:y_b + 5, x_l - 4:x_r + 5]
    o = Image.fromarray(rgba, "RGBA")
    if o.height > 480:
        o = o.resize((round(o.width * 480 / o.height), 480), Image.LANCZOS)
    o.save(os.path.join(out, name + ".png"))
