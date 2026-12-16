import os, sys
import numpy as np, cv2
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
MAXH = 480
SKIP = ("batch27-", "monster-ultra-paradise", "abe-")


def cut_white(rgb, thr=244):
    # background = near-white pixels connected to the image border
    near = (rgb.min(axis=2) >= thr).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    fg = (~bg).astype(np.uint8)
    # keep the largest foreground blob (the can), drop specks
    n2, lab2, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    if n2 > 1:
        big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        fg = (lab2 == big).astype(np.uint8)
    # fill holes inside the can
    inv = (1 - fg).astype(np.uint8)
    n3, lab3 = cv2.connectedComponents(inv, connectivity=4)
    edge_labels = set(np.unique(np.concatenate([lab3[0, :], lab3[-1, :], lab3[:, 0], lab3[:, -1]])))
    holes = ~np.isin(lab3, list(edge_labels))
    fg[holes] = 1
    # a can is convex: fill gaps where a white can merged into the white backdrop
    cnts, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    hull = cv2.convexHull(max(cnts, key=cv2.contourArea))
    hm = np.zeros_like(fg)
    cv2.fillPoly(hm, [hull], 1)
    ratio = hm.sum() / max(1, fg.sum())
    if ratio < 1.15:
        fg = hm
    else:
        print("   hull skipped, ratio", round(float(ratio), 3))
    # clean edge: open to cut thin fringes, erode 1px, then feather
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, k)
    fg = cv2.erode(fg, k)
    alpha = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 0.9)
    return (alpha * 255).clip(0, 255).astype(np.uint8)


def finish(rgb, alpha, name):
    ys, xs = np.where(alpha > 8)
    if len(ys) == 0:
        print("EMPTY", name); return
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    pad = 6
    y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
    y1, x1 = min(alpha.shape[0], y1 + pad), min(alpha.shape[1], x1 + pad)
    rgba = np.dstack([rgb, alpha])[y0:y1, x0:x1]
    im = Image.fromarray(rgba, "RGBA")
    if im.height > MAXH:
        im = im.resize((max(1, round(im.width * MAXH / im.height)), MAXH), Image.LANCZOS)
    im.save(os.path.join(out, name + ".png"), optimize=True)
    print("ok", name, im.size, os.path.getsize(os.path.join(out, name + ".png")) // 1024, "KB")


for f in sorted(os.listdir(src)):
    name = f.rsplit(".", 1)[0]
    if name.startswith(SKIP):
        print("skip", name); continue
    im = Image.open(os.path.join(src, f))
    if im.mode == "RGBA" and np.array(im)[..., 3].min() < 10:
        a = np.array(im)
        # already transparent, but may carry a soft drop shadow: keep only solid can pixels
        solid = (a[..., 3] >= 190).astype(np.uint8)
        n2, lab2, stats, _ = cv2.connectedComponentsWithStats(solid, connectivity=8)
        big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        solid = (lab2 == big).astype(np.uint8)
        cnts, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        hull = cv2.convexHull(max(cnts, key=cv2.contourArea))
        hm = np.zeros_like(solid); cv2.fillPoly(hm, [hull], 1)
        if hm.sum() / solid.sum() < 1.15:
            solid = hm
        solid = cv2.erode(solid, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        alpha = (cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 0.9) * 255).clip(0, 255).astype(np.uint8)
        finish(a[..., :3], alpha, name)
    else:
        rgb = np.array(im.convert("RGB"))
        finish(rgb, cut_white(rgb), name)
