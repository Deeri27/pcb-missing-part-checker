import cv2
import numpy as np


def align_to_reference(ref_gray, test_gray, max_features=3000):
    """Warp the test image onto the reference using ORB + homography.
    Falls back to the original image if alignment is not reliable."""
    orb = cv2.ORB_create(max_features)
    k1, d1 = orb.detectAndCompute(ref_gray, None)
    k2, d2 = orb.detectAndCompute(test_gray, None)
    if d1 is None or d2 is None:
        return test_gray

    matches = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2)
    matches = sorted(matches, key=lambda m: m.distance)[:300]
    if len(matches) < 20:
        return test_gray

    src = np.float32([k2[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)
    dst = np.float32([k1[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 4.0)
    if H is None or mask.sum() < 15:
        return test_gray

    h, w = ref_gray.shape
    return cv2.warpPerspective(test_gray, H, (w, h))


def preprocess(img_bgr):
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    return cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)


def part_score(ref_gray, test_gray, box, pad=12):
    """Best template-match score for one part inside a padded search window."""
    x, y, w, h = box
    template = ref_gray[y:y + h, x:x + w]

    H, W = test_gray.shape
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(W, x + w + pad), min(H, y + h + pad)
    window = test_gray[y0:y1, x0:x1]

    res = cv2.matchTemplate(window, template, cv2.TM_CCOEFF_NORMED)
    return float(res.max())


def check_board(ref_bgr, test_bgr, parts, threshold=0.85):
    """parts: [{"name": str, "x": int, "y": int, "w": int, "h": int}, ...]"""
    ref = preprocess(ref_bgr)
    test = align_to_reference(ref, preprocess(test_bgr))

    results = []
    for p in parts:
        box = (p["x"], p["y"], p["w"], p["h"])
        score = part_score(ref, test, box)
        results.append({**p, "score": round(score, 3),
                        "missing": score < p.get("threshold", threshold)})
    return results