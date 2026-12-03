# Architecture

## Overview

A small web app that runs entirely on one laptop. The browser shows the page and sends photos to a local Flask server. The server uses OpenCV to compare each photo with a saved reference and returns, for every named part, a score and a missing/present decision. The browser draws the result.

## Diagram

![Architecture diagram](docs/architecture.png)

**How this diagram was made:** I installed Archify through an AI agent, and its `doctor` health check passed. Its `finalize` step then failed every time on my Windows laptop with the error `finalize-receipt-changed-during-inspection`, including after I pointed its output folder to a temporary folder outside the project. I could not find the cause in the time available. I therefore drew this diagram separately with Python (matplotlib), from the same component list as the text flow below.

Text version of the same flow:

```
Browser (index.html + app.js)
   |  1. upload reference photo + named boxes  --> POST /api/reference
   |                                               Flask saves data/reference.png and data/parts.json
   |  2. upload test photo                     --> POST /api/check
   |                                               checker.py: preprocess -> align -> score each part
   |  3. result (status, scores)               <-- JSON
   v
Browser draws green OK, or red boxes and names on missing parts
```

## Components

| Component | File | Job |
|---|---|---|
| Web page | `templates/index.html`, `static/app.js`, `static/style.css` | Upload photos, draw and name boxes on a canvas, show results |
| Server | `app.py` (Flask) | Serves the page, stores the reference, runs the check |
| Checker | `checker.py` (OpenCV, NumPy) | Alignment and part matching |
| Storage | `data/reference.png`, `data/parts.json` | Saved reference, reloaded when the server starts |

### API

| Route | Purpose |
|---|---|
| `GET /` | The page |
| `GET /api/state` | Is a reference saved, and which parts |
| `GET /api/reference-image` | The saved reference photo |
| `POST /api/reference` | Save a reference photo and its named boxes |
| `POST /api/check` | Check one photo against the reference |

## The check, step by step (`checker.py`)

1. **Preprocess:** convert to grayscale, blur lightly (3x3), then apply CLAHE to even out lighting.
2. **Align:** find ORB features in both photos, match them, and estimate a homography with RANSAC. Warp the new photo onto the reference. If too few matches are found, skip alignment and use the photo as it is.
3. **Score each part:** cut the part out of the reference. Slide it over a window of the new photo, 12 pixels larger on each side. The best normalised correlation score (0 to 1) is the part's score.
4. **Decide:** a part is missing if its score is below **0.85**. The threshold comes from `calibrate.py`, which shows complete boards scoring 0.971 or higher and removed parts scoring 0.694 or lower.
5. **Report:** the browser shows a green **OK**, or red boxes and the missing names.

## Design decisions

- **Offline by design:** nothing leaves the laptop. Libraries are installed once, and there are no external requests at run time.
- **Coordinates in photo pixels:** boxes are stored in the reference photo's own pixel coordinates, so what the user draws is what the server matches, whatever size the browser shows.
- **Reference saved to disk:** a page refresh or server restart does not lose it. Without this, a check could skip parts that were no longer saved and show a false OK.

## Trade-offs

| I chose | I gave up | Why |
|---|---|---|
| Classical computer vision (alignment + template matching) | The flexibility of a trained detector | No training data was provided, there is one reference photo, and the user names parts at run time. The result is fast and explainable. |
| One global threshold (0.85) | Per-part tuning | It is simple to explain and was checked against test photos. Small or low-contrast parts could need their own threshold. |
| Flask with plain HTML, JavaScript and canvas | A framework or a polished UI toolkit | Few dependencies, easy to run, and the code is short enough to explain in a demo. |
| One reference board at a time | Managing many boards | The brief describes one board and one camera position. |
| Flask's built-in server | A production server | It is a local demo on `127.0.0.1`, so a production server adds nothing. |
| Generated test photos (darker, brighter, shifted, noisy, parts removed) | Evidence from real second photos | No data was supplied. Real photos will vary more, so the threshold may need adjusting. |

## Known limits

- A new photo is resized to the reference's size if it differs, without keeping its proportions. A different camera framing will give poor results.
- Very small parts are only a few pixels wide and are hard to judge.
- Heavy glare, a different camera angle, or a different board from the reference reduces accuracy.
- There is no sign-in or multi-user support. It is meant to run on one machine.