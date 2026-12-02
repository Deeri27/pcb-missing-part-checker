import cv2
import numpy as np

ref = cv2.imread("testdata/reference.jpg")

# Approximate part positions (x1, y1, x2, y2) in photo pixels
PARTS = {
    "U2": (174, 329, 255, 395),
    "L2": (263, 323, 322, 385),
    "D1": (262, 210, 305, 298),
    "SCREW": (179, 255, 246, 322),
}

def remove(img, names):
    mask = np.zeros(img.shape[:2], np.uint8)
    for n in names:
        x1, y1, x2, y2 = PARTS[n]
        mask[y1:y2, x1:x2] = 255
    return cv2.inpaint(img, mask, 5, cv2.INPAINT_TELEA)

cv2.imwrite("testdata/missing_screw.jpg", remove(ref, ["SCREW"]))
cv2.imwrite("testdata/missing_d1_l2.jpg", remove(ref, ["D1", "L2"]))
cv2.imwrite("testdata/missing_u2.jpg", remove(ref, ["U2"]))

print("Made 3 missing-part photos in testdata/")