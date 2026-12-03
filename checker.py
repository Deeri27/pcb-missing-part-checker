import cv2
import numpy as np


def _estimate(ref_gray, test_gray, max_features=3000):
    """ORB features + RANSAC homography from test_gray to ref_gray.
    Returns (H or None, number of agreeing feature matches)."""
    orb = cv2.ORB_create(max_features)
    k1, d1 = orb.detectAndCompute(ref_gray, None)
    k2, d2 = orb.detectAndCompute(test_gray, None)
    if d1 is None or d2 is None:
        return None, 0

    matches = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2)
    matches = sorted(matches, key=lambda m: m.distance)[:300]
    if len(matches) < 20:
        return None, 0

    src = np.float32([k2[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)
    dst = np.float32([k1[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 4.0)
    if H is None:
        return None, 0
    return H, int(mask.sum())


def best_alignment(ref_gray, test_gray):
    """Decide how to line the test photo up with the reference.
    Tries the photo as it is; if that does not match well, also tries it
    mirrored left to right (ORB features do not survive a mirror).
    Returns (H, flipped). H is None when no reliable alignment exists."""
    H, n = _estimate(ref_gray, test_gray)
    if H is not None and n >= 50:
        return H, False

    H2, n2 = _estimate(ref_gray, cv2.flip(test_gray, 1))
    if H2 is not None and n2 > n and n2 >= 30:
        return H2, True
    if H is not None and n >= 30:
        return H, False
    return None, False


def apply_alignment(img, size, H, flipped):
    """Warp img (gray or colour) into the reference's frame."""
    if H is None:
        return img
    if flipped:
        img = cv2.flip(img, 1)
    return cv2.warpPerspective(img, H, size)


def box_to_photo(box, H, flipped, photo_width):
    """Map a box from the reference's frame back onto the photo as it was
    uploaded (undoing the turning and the mirroring). Returns the four
    corners as [[x, y], ...]. The corners form a tilted shape when the
    photo is turned."""
    x, y, w, h = box
    corners = np.float32([[x, y], [x + w, y], [x + w, y + h], [x, y + h]]).reshape(-1, 1, 2)
    if H is None:
        pts = corners
    else:
        pts = cv2.perspectiveTransform(corners, np.linalg.inv(H))
        if flipped:
            pts[:, :, 0] = (photo_width - 1) - pts[:, :, 0]
    return [[int(round(float(px))), int(round(float(py)))] for px, py in pts.reshape(-1, 2)]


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


def check_board_aligned(ref_bgr, test_bgr, parts, threshold=0.78):
    """Returns (results, aligned_bgr).
    results: one dict per part with its score and a missing flag.
    aligned_bgr: the test photo warped into the reference's frame, so boxes
    drawn at the reference positions land on the right parts."""
    ref = preprocess(ref_bgr)
    test = preprocess(test_bgr)
    size = (ref.shape[1], ref.shape[0])

    H, flipped = best_alignment(ref, test)
    test_aligned = apply_alignment(test, size, H, flipped)
    aligned_bgr = apply_alignment(test_bgr, size, H, flipped)

    results = []
    for p in parts:
        box = (p["x"], p["y"], p["w"], p["h"])
        score = part_score(ref, test_aligned, box)
        results.append({**p, "score": round(score, 3),
                        "missing": score < p.get("threshold", threshold),
                        "quad": box_to_photo(box, H, flipped, test_bgr.shape[1])})
    return results, aligned_bgr


def check_board(ref_bgr, test_bgr, parts, threshold=0.78):
    """Same check, results only (used by the calibration scripts)."""
    return check_board_aligned(ref_bgr, test_bgr, parts, threshold)[0]