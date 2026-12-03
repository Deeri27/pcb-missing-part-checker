import glob
import json
import os

import cv2

from checker import check_board

ref = cv2.imread("data/reference.png")
with open("data/parts.json") as f:
    parts = json.load(f)

present_scores = []   # scores of parts that really are there
missing_scores = []   # scores of parts that really were removed

files = sorted(glob.glob("testdata/ok_*.jpg") + glob.glob("testdata/missing_*.jpg"))
for path in files:
    name = os.path.basename(path)
    # missing_u1.jpg means the part called "u1" was removed
    removed = name[len("missing_"):-4] if name.startswith("missing_") else None

    results = check_board(ref, cv2.imread(path), parts, threshold=0.0)
    line = []
    for r in results:
        key = r["name"].lower().replace(" ", "_")
        is_removed = removed is not None and key == removed
        (missing_scores if is_removed else present_scores).append(r["score"])
        line.append(f"{r['name']}={r['score']}{'*' if is_removed else ''}")
    print(f"{name:20s} " + "  ".join(line))

print()
print("* = part was removed in that photo")
print(f"Lowest score of a PRESENT part : {min(present_scores)}")
print(f"Highest score of a MISSING part: {max(missing_scores)}")
print(f"Threshold halfway between them : {(min(present_scores) + max(missing_scores)) / 2:.2f}")