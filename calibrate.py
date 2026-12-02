import glob
import json
import os

import cv2

from checker import check_board

ref = cv2.imread("data/reference.png")
with open("data/parts.json") as f:
    parts = json.load(f)

# Which parts were removed in each missing-part photo (lower case)
REMOVED = {
    "missing_screw.jpg": ["screw"],
    "missing_d1_l2.jpg": ["d1", "l2"],
    "missing_u2.jpg": ["u2"],
}

present_scores = []   # scores of parts that really are there
missing_scores = []   # scores of parts that really were removed

files = sorted(glob.glob("testdata/ok_*.jpg") + glob.glob("testdata/missing_*.jpg"))
for path in files:
    name = os.path.basename(path)
    removed = REMOVED.get(name, [])
    results = check_board(ref, cv2.imread(path), parts, threshold=0.0)

    line = []
    for r in results:
        is_removed = r["name"].lower() in removed
        (missing_scores if is_removed else present_scores).append(r["score"])
        line.append(f"{r['name']}={r['score']}{'*' if is_removed else ''}")
    print(f"{name:22s} " + "  ".join(line))

print()
print("* = part was removed in that photo")
print(f"Lowest score of a PRESENT part : {min(present_scores)}")
print(f"Highest score of a MISSING part: {max(missing_scores)}")
gap_mid = (min(present_scores) + max(missing_scores)) / 2
print(f"Threshold halfway between them : {gap_mid:.2f}")