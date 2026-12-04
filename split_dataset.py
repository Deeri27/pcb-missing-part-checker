
from pathlib import Path
import shutil

# Original image folder
image_dir = Path("testdata")

# Original YOLO label folder
label_dir = Path("yolo_dataset/labels")

# Destination folders
base = Path("yolo_dataset")

groups = {
    "train": [
        # PCB Design 1
        "reference",
        "missing_c1",
        "missing_d1",
        "missing_l1",
        "missing_l2",
        "missing_screw",
        "missing_u1",
        "missing_u2",
        "missing_xtal",
        "ok_bright",
        "ok_dark",
        "ok_noisy",
        "ok_shifted",

        # PCB Design 2
        "reference2",
        "Screenshot 2026-12-03 142731",
        "Screenshot 2026-12-03 142740",

        # PCB Design 3
        "photo-2",
        "ref2",
        "rem21 - Copy",
        "rem21",
        "rem22",
        "rem23",
    ],

    "val": [
        # PCB Design 4
        "ref3",
        "ref4",
        "ref5",
        "ref6",
    ]
}

extensions = [".jpg", ".jpeg", ".png", ".webp"]

for split, names in groups.items():

    image_out = base / "images" / split
    label_out = base / "labels" / split

    image_out.mkdir(parents=True, exist_ok=True)
    label_out.mkdir(parents=True, exist_ok=True)

    for name in names:

        image = next(
            (p for p in image_dir.iterdir()
             if p.is_file()
             and p.stem == name
             and p.suffix.lower() in extensions),
            None
        )

        label = label_dir / f"{name}.txt"

        if image is None:
            raise FileNotFoundError(f"Image missing: {name}")

        if not label.exists():
            raise FileNotFoundError(f"Label missing: {label}")

        shutil.copy2(image, image_out / image.name)
        shutil.copy2(label, label_out / label.name)

    print(f"{split}: {len(names)} images copied")

print("\nDataset organization completed!")
