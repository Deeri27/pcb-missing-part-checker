# Research

What I looked into before choosing the solution: existing approaches, tools, and data sources, what I compared, and what I rejected.

## The problem in one line

A fixed camera photographs the same board many times. The app has to say which **named** parts are missing from a new photo, given one good reference photo and no training data.

This shapes everything below. There is only one example of a good board, and the user names the parts at run time. The solution must also run offline on a laptop.

## Approaches compared

| Approach | How it works | Needs training data? | Verdict |
|---|---|---|---|
| **Template matching per part** (chosen) | Crop each named part from the reference. Search for it near the same place in the new photo. A low match score means missing. | No | Fits the brief exactly. Fast, offline, and easy to explain. |
| **Whole-image difference** | Subtract the new photo from the reference and look for changed areas. | No | Rejected. Lighting changes and small camera shifts make the whole image "different", and it cannot tell the user *which named part* is missing. |
| **Trained object detector** (YOLO and similar) | Train a model to find each component type. | Yes, a lot | Rejected. Parts are named by the user at run time, so there are no fixed classes to train on. There is no dataset and no time to label one. |
| **Anomaly detection** (learned "normal" appearance) | Learn what a good board looks like and flag deviations. | Usually many good boards | Rejected. Only one reference photo is given, and the output would not be per-named-part. |
| **Feature matching for each part** (ORB per crop) | Match keypoints inside each crop. | No | Considered. Small parts have too few keypoints. I used feature matching only for **aligning the whole photo**, which suits it well. |

## Decision

**Classical computer vision in two stages:**

1. **Align** the new photo to the reference with ORB features and a RANSAC homography. This absorbs small camera shifts and rotations.
2. **Check each part** with normalised cross-correlation template matching in a slightly enlarged window around the part. Below the threshold means missing.

Reasons:

- It needs no training data, and the brief provides none.
- It works with a single reference photo.
- It runs offline on a laptop CPU with only `opencv-python-headless` and `numpy`.
- Each decision is a score I can show and explain: a number per part, compared with one threshold.

## Threshold

The threshold was chosen from measurements, not guessed. `calibrate.py` scores every test photo, and results are saved in `testdata/calibration.txt`. The threshold sits in the gap between the lowest score of a present part and the highest score of a removed part. A first guess of 0.6 was wrong: one removed part scored above it and would have been missed.

## Tools and documentation used

- OpenCV template matching: https://docs.opencv.org/4.x/d4/dc6/tutorial_py_template_matching.html
- OpenCV ORB feature detector: https://docs.opencv.org/4.x/d1/d89/tutorial_py_orb.html
- OpenCV feature matching with homography: https://docs.opencv.org/4.x/d1/de0/tutorial_py_feature_homography.html
- OpenCV inpainting (used to make "missing part" test photos): https://docs.opencv.org/4.x/df/d3d/tutorial_py_inpainting.html
- Flask: https://flask.palletsprojects.com/
- Background on printed circuit boards: https://en.wikipedia.org/wiki/Printed_circuit_board
- Background on automated optical inspection, the industry name for this kind of check: https://en.wikipedia.org/wiki/Automated_optical_inspection

## Existing public datasets (looked at, not used)

- DeepPCB, a PCB defect dataset: https://github.com/tangsanli5201/DeepPCB

Not used, because it is about *trace* defects (opens, shorts) on bare boards, not missing components on populated boards. It would also tie the project to a trained model.

## Data used

No data was supplied, so I made my own.

- **Reference board:** a photograph from Wikimedia Commons.
  - File: `SEG DVD 430 - Printed circuit board-4276.jpg`
  - Author: Raimond Spekking
  - Licence: CC BY-SA 4.0
  - Link: [PASTE THE ADDRESS OF THE FILE PAGE FROM YOUR BROWSER]
  - Resized to about 1,200 px wide.
- **Test photos:** generated from the reference with scripts in this repo.
  - `make_variants.py`: complete boards that are darker, brighter, shifted or noisy. All should read OK.
  - `make_missing.py`: one photo per part with that part removed by inpainting.
  - These are edited copies of the Commons photo, so they carry the same licence (CC BY-SA 4.0).

I first tried a stock photo whose source and licence I could not confirm. Because this repository is public, I replaced it with the Commons photo above.

## What I would do with more time

- Test on real second photos taken with a phone, not only generated ones.
- Test on more boards with smaller and lower-contrast parts, where scores may overlap.
- Use a per-part threshold, calibrated from a few good photos of each board.