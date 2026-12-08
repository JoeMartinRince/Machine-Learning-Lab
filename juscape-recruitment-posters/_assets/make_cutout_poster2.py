"""Cut-out of the poster-2 consultant (Pexels 37233394), cropped above the belt so no brand logo shows.

python make_cutout_poster2.py  ->  consultant-cutout.png
"""
import os
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
img = cv2.imread(os.path.join(HERE, "source-photos", "pexels-37233394-consultant.jpg"))[:1660]
h, w = img.shape[:2]

mask = np.full((h, w), cv2.GC_BGD, np.uint8)
poly = np.array([[640, 160], [1130, 160], [1160, 700], [1330, 860], [1450, 930], [1560, 1700], [440, 1700],
                 [440, 1000], [520, 920], [640, 820], [620, 500]], np.int32)
cv2.fillPoly(mask, [poly], cv2.GC_PR_FGD)
for p in ([[720, 300], [1040, 300], [1060, 700], [740, 760]],
          [[560, 1050], [1420, 1000], [1480, 1660], [520, 1660]],
          [[700, 830], [1150, 830], [1200, 1050], [640, 1050]]):
    cv2.fillPoly(mask, [np.array(p, np.int32)], cv2.GC_FGD)
bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(img, mask, None, bgd, fgd, 10, cv2.GC_INIT_WITH_MASK)
a = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)

# remove dark, saturated orange backdrop that GrabCut kept - but never inside the face, hair or neck
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
hh, s, v = [hsv[..., i].astype(int) for i in range(3)]
back = (((hh <= 20) | (hh >= 172)) & (s > 130) & (v < 215) & (v > 25)).astype(np.uint8)
protect = np.zeros((h, w), np.uint8)
cv2.fillPoly(protect, [np.array([[680, 420], [1075, 420], [1060, 640], [985, 755], [870, 800], [760, 755], [690, 640]], np.int32)], 1)  # face
cv2.ellipse(protect, (870, 360), (235, 200), 0, 0, 360, 1, -1)       # hair
cv2.fillPoly(protect, [np.array([[800, 760], [990, 760], [1060, 1150], [760, 1150]], np.int32)], 1)  # neck/chest
cv2.rectangle(protect, (420, 1140), (580, 1420), 1, -1)    # hand at hip
cv2.rectangle(protect, (1160, 1460), (1380, 1660), 1, -1)  # hand + bracelet
back[protect > 0] = 0
back = cv2.morphologyEx(back, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
a[cv2.dilate(back, np.ones((5, 5), np.uint8)) > 0] = 0

n, lab, st, _ = cv2.connectedComponentsWithStats(a)
a = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
# fill enclosed holes (buttons, neckline)
inv = 255 - a
n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
for i in range(1, n):
    x, y, ww, hh_, ar = st[i]
    if x > 0 and y > 0 and x + ww < w and y + hh_ < h and ar < 60000:
        a[lab == i] = 255
a = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
a = cv2.medianBlur(a, 9)
a = cv2.GaussianBlur(a, (0, 0), 1.8)
ys, xs = np.where(a > 8)
out = np.dstack([img, a])[ys.min():, xs.min():xs.max() + 1]
cv2.imwrite(os.path.join(HERE, "consultant-cutout.png"), out)
print("consultant-cutout.png", out.shape[1], "x", out.shape[0])
