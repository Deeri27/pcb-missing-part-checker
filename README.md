# PCB Missing Part Checker

An offline web app that finds missing components on a circuit board. You show it one photo of a good board, name the parts once, and then upload new photos of the same board. For each photo it reports which named parts are missing and shows where. If nothing is missing, it shows a green **OK**.

Everything runs on your own laptop. There are no online APIs and no model downloads at runtime.

## Requirements

- Python 3.13 (3.11 or newer should work)
- Windows, macOS or Linux
- Internet is needed **only once**, to install the libraries

## Install

```
git clone https://github.com/Deeri27/pcb-missing-part-checker.git
cd pcb-missing-part-checker
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux, activate with `source venv/bin/activate` instead.

## Run

```
python app.py
```

Open http://127.0.0.1:5000 in a browser.

## How to use

1. **Reference board.** Choose a photo of a good board.
2. **Name the parts.** Drag a box around each part, type its name and press Enter. Draw each box slightly larger than the part. Click the x on a part to remove it.
3. Click **Save reference**. It is stored in the `data/` folder and is loaded again automatically, so it survives page refreshes and restarts.
4. **Check boards.** Choose up to 3 photos of the same board, taken the same way.
5. Each photo gets a result card: a green **OK** if every named part is present, or a red banner with red boxes and the names of the missing parts.

## How it works

1. **Alignment.** The new photo is aligned to the reference using ORB features and a homography, so a small camera shift does not matter.
2. **Part check.** Each part is cropped from the reference. It is then matched (normalised cross-correlation) inside a slightly larger window of the new photo.
3. **Decision.** A part is reported missing if its best match score is below **0.85**.

Classical computer vision was used on purpose. The camera is fixed and the board is the same every time, so there is no need for training data. The result is fast, can be explained, and works offline.

## Test data and threshold

`testdata/` holds a reference photo plus test photos made from it:

- `ok_*.jpg`: complete boards that are darker, brighter, shifted or noisy (made by `make_variants.py`)
- `missing_*.jpg`: boards with parts removed by inpainting (made by `make_missing.py`)

`python calibrate.py` scores every test photo. Results are in `testdata/calibration.txt`.

| Group | Scores |
|---|---|
| Parts that are present | 0.971 or higher |
| Parts that were removed | 0.706 or lower |

The threshold of 0.85 sits in the middle of this gap.

## Limitations

- The test photos all come from one image. Real photos have more variation, so scores for present parts will be lower and the threshold may need adjusting.
- Very small parts are hard to judge, because they are only a few pixels wide.
- Large lighting changes, glare or a different camera angle reduce accuracy.
- Only one reference board is stored at a time.

## Project files

| File | Purpose |
|---|---|
| `app.py` | Flask server and API |
| `checker.py` | Alignment and part-matching logic |
| `templates/`, `static/` | The web page |
| `make_variants.py`, `make_missing.py` | Create test photos |
| `calibrate.py` | Measures scores and suggests a threshold |

## Documents

- [AI_COLLAB.md](AI_COLLAB.md): how I worked with the AI
- [RESEARCH.md](RESEARCH.md): what I looked into
- [ARCHITECTURE.md](ARCHITECTURE.md): system design and trade-offs