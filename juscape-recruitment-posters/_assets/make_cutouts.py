"""Cut the consultant and the plane out of their plain studio / sky backgrounds.

python make_cutouts.py  ->  plane-cutout.png (the poster-2 consultant uses make_cutout_poster2.py)
"""
import os
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "source-photos")


def refine(img, prob_bg, sure_bg, sure_fg, iters=6):
    mask = np.full(img.shape[:2], cv2.GC_PR_FGD, np.uint8)
    mask[prob_bg] = cv2.GC_PR_BGD
    mask[sure_bg] = cv2.GC_BGD
    mask[sure_fg] = cv2.GC_FGD
    bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(img, mask, None, bgd, fgd, iters, cv2.GC_INIT_WITH_MASK)
    return np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)


def clean(alpha, feather=1.2, keep_largest=True):
    if keep_largest:
        n, lab, stats, _ = cv2.connectedComponentsWithStats(alpha)
        if n > 1:
            big = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
            alpha = np.where(lab == big, 255, 0).astype(np.uint8)
    # fill holes
    inv = cv2.bitwise_not(alpha)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(inv)
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        if x > 0 and y > 0 and x + w < alpha.shape[1] and y + h < alpha.shape[0] and a < 0.01 * alpha.size:
            alpha[lab == i] = 255
    alpha = cv2.GaussianBlur(alpha, (0, 0), feather)
    return alpha


def despill(img, alpha, strength=0.85):
    """Pull blue spill out of semi-transparent / edge pixels."""
    f = img.astype(np.float32)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    lim = np.maximum(g, r) * 1.05 + 8
    edge = (alpha < 250)[..., None]
    nb = np.where(b > lim, b - (b - lim) * strength, b)
    f[..., 0] = np.where(edge[..., 0], nb, b)
    return np.clip(f, 0, 255).astype(np.uint8)


def save(img, alpha, name, crop=True):
    out = np.dstack([img, alpha])
    if crop:
        ys, xs = np.where(alpha > 8)
        out = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imwrite(os.path.join(HERE, name), out)
    print(name, out.shape[1], "x", out.shape[0])


def consultant():
    img = cv2.imread(os.path.join(SRC, "pexels-9864024-consultant.jpg"))
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    backdrop = (h >= 96) & (h <= 112) & (s > 150) & (v > 150)
    sure_bg = cv2.erode(backdrop.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
    core = cv2.erode((~backdrop).astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool)
    alpha = refine(img, backdrop, sure_bg, core)
    alpha = clean(alpha, 0.1)
    alpha = cv2.erode(alpha, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    alpha = cv2.medianBlur(alpha, 7)  # smooth jagged GrabCut steps
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.6)
    save(despill(img, alpha, 1.0), alpha, "consultant-cutout.png")


def plane():
    img = cv2.imread(os.path.join(SRC, "pexels-20604685-plane.jpg"))
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    sky = np.median(lab[:40, :40].reshape(-1, 3), axis=0)
    d = np.linalg.norm(lab - sky, axis=2)
    fg = d > 14
    sure_fg = cv2.erode(fg.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (d > 30)
    sure_bg = cv2.erode((~fg).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    alpha = refine(img, ~fg, sure_bg, sure_fg, 5)
    alpha = clean(alpha, 0.9)
    save(despill(img, alpha, 0.7), alpha, "plane-cutout.png")


if __name__ == "__main__":
    plane()
