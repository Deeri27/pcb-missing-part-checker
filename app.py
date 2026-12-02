import json
import cv2
import numpy as np
from flask import Flask, jsonify, render_template, request
from checker import check_board

app = Flask(__name__)
STATE = {"ref": None, "parts": []}


def read_image(file_storage):
    data = np.frombuffer(file_storage.read(), np.uint8)
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/reference")
def set_reference():
    STATE["ref"] = read_image(request.files["image"])
    STATE["parts"] = json.loads(request.form["parts"])
    return jsonify(ok=True, count=len(STATE["parts"]))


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