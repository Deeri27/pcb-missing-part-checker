# AI Collaboration

I used Claude in a single long chat for this project. The full chat history is in `chat_history/`.

This file lists the main decisions: what the AI suggested, what I decided, why, and the evidence. In several places I accepted the AI's suggestion, and I say so, because the decision was still mine.

## Decision 1: Classical computer vision, not a trained model

**AI suggested:** alignment with ORB features, then template matching for each part.
**I decided:** to accept it.
**Why:** No training data was provided, only one reference photo, and the parts are named by the user at run time, so there are no fixed classes to train on.


## Decision 2: Work one step at a time

**AI did:** gave long multi-step instructions.
**I decided:** to ask for one step at a time, so I could understand and test each piece before moving on.
**Why:** so I could understand and test each piece before moving on.


## Decision 3: Choose the threshold from measurements

**AI suggested:** a starting value of 0.6, to be tuned.
**I decided:** 0.85, after running `calibrate.py` on my test photos.
**Why:** Complete boards scored 0.971 or higher and removed parts scored 0.694 or lower. A threshold of 0.6 would have missed the removed D1 part, which scored 0.706 in an earlier test. 0.85 sits in the gap.
**Evidence:** `testdata/calibration.txt`

## Decision 4: Save the reference to disk

**What happened:** the reference was only kept in memory, so refreshing the page or restarting the server wiped it. After a restart, checks silently skipped parts that were no longer saved, and a board with missing parts showed a green OK.
**AI suggested:** store the reference image and part list in a `data/` folder and reload them on start.
**I decided:** to do it.
**Why:** The demo uses a board I have not seen, and the app must not lose the reference or give a false OK.
**Evidence:** the commit "Save reference to disk so it survives restarts"

## Decision 7: Push to GitHub early

**AI suggested:** push first, then test the missing-part photos.
**I decided:** to push first.
**Why:** [YOUR REASON, for example: backup, and commit history is part of the score]
**Evidence:** the GitHub commit history

## Decision 8: Be honest about the photo's source

**What happened:** I downloaded a board photo from the web. When asked for its source I could not prove its licence, and the file's metadata names a stock-photo author. The repository is public.
**AI suggested:** replace it with a photo whose licence I can verify, such as one from Wikimedia Commons.
**I decided:** to keep the existing photo for now, to say in `RESEARCH.md` that its source is unverified, and to remove the other downloaded candidates from the repo.
