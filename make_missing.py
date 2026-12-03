import json
import os

import cv2
import numpy as np

if not os.path.exists("data/parts.json"):
    raise SystemExit("No saved reference yet. Save the reference in the app first.")

ref = cv2.imread("data/reference.png")
with open("data/parts.json") as f:
    parts = json.load(f)

# One photo per part, with just that part removed
for p in parts:
    x, y, w, h = int(p["x"]), int(p["y"]), int(p["w"]), int(p["h"])
    mask = np.zeros(ref.shape[:2], np.uint8)
    mask[y:y + h, x:x + w] = 255
    out = cv2.inpaint(ref, mask, 5, cv2.INPAINT_TELEA)

    name = p["name"].lower().replace(" ", "_")
    path = f"testdata/missing_{name}.jpg"
    cv2.imwrite(path, out)
    print("made", path)