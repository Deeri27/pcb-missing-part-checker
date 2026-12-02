import json
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, jsonify, render_template, request, send_file

from checker import check_board

app = Flask(__name__)

DATA = Path("data")
DATA.mkdir(exist_ok=True)
REF_IMG = DATA / "reference.png"
REF_PARTS = DATA / "parts.json"

STATE = {"ref": None, "parts": []}


def load_reference():
    """Load the saved reference from disk, if there is one."""
    if REF_IMG.exists() and REF_PARTS.exists():
        STATE["ref"] = cv2.imread(str(REF_IMG))
        STATE["parts"] = json.loads(REF_PARTS.read_text())


def read_image(file_storage):
    data = np.frombuffer(file_storage.read(), np.uint8)
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


load_reference()


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/state")
def state():
    if STATE["ref"] is None:
        return jsonify(has_reference=False)
    h, w = STATE["ref"].shape[:2]
    return jsonify(has_reference=True, width=w, height=h, parts=STATE["parts"])


@app.get("/api/reference-image")
def reference_image():
    if not REF_IMG.exists():
        return "", 404
    return send_file(REF_IMG)


@app.post("/api/reference")
def set_reference():
    img = read_image(request.files["image"])
    parts = json.loads(request.form["parts"])
    cv2.imwrite(str(REF_IMG), img)
    REF_PARTS.write_text(json.dumps(parts))
    STATE["ref"] = img
    STATE["parts"] = parts
    return jsonify(ok=True, count=len(parts))


@app.post("/api/check")
def check():
    if STATE["ref"] is None:
        return jsonify(error="Upload a reference first"), 400
    test = read_image(request.files["image"])
    if test.shape != STATE["ref"].shape:
        test = cv2.resize(test, (STATE["ref"].shape[1], STATE["ref"].shape[0]))
    results = check_board(STATE["ref"], test, STATE["parts"])
    missing = [r for r in results if r["missing"]]
    return jsonify(status="OK" if not missing else "MISSING",
                   missing=missing, results=results)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)