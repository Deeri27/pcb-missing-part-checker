
import xml.etree.ElementTree as ET
from pathlib import Path

# Input and output folders
XML_DIR = Path("annotations")
OUTPUT_DIR = Path("yolo_dataset")
LABEL_DIR = OUTPUT_DIR / "labels"

LABEL_DIR.mkdir(parents=True, exist_ok=True)

# Standardize only the obvious capitalization difference.
def standardize_label(name):
    if name.upper() == "SCREW":
        return "screw"
    return name

# Read all XML files
xml_files = list(XML_DIR.glob("*.xml"))

# Collect actual classes from annotations
classes = set()

for xml_file in xml_files:
    root = ET.parse(xml_file).getroot()

    for obj in root.findall("object"):
        name = obj.findtext("name")
        if name:
            classes.add(standardize_label(name))

# Create consistent class IDs
classes = sorted(classes)
class_to_id = {name: i for i, name in enumerate(classes)}

# Save class names
with open(OUTPUT_DIR / "classes.txt", "w") as f:
    f.write("\n".join(classes))

converted = 0

for xml_file in xml_files:
    root = ET.parse(xml_file).getroot()

    size = root.find("size")
    width = int(size.findtext("width"))
    height = int(size.findtext("height"))

    lines = []

    for obj in root.findall("object"):
        name = obj.findtext("name")

        if not name:
            continue

        name = standardize_label(name)
        class_id = class_to_id[name]

        box = obj.find("bndbox")

        xmin = float(box.findtext("xmin"))
        ymin = float(box.findtext("ymin"))
        xmax = float(box.findtext("xmax"))
        ymax = float(box.findtext("ymax"))

        # Convert to YOLO normalized format
        x_center = ((xmin + xmax) / 2) / width
        y_center = ((ymin + ymax) / 2) / height
        box_width = (xmax - xmin) / width
        box_height = (ymax - ymin) / height

        lines.append(
            f"{class_id} {x_center:.6f} {y_center:.6f} "
            f"{box_width:.6f} {box_height:.6f}"
        )

    output_file = LABEL_DIR / f"{xml_file.stem}.txt"
    output_file.write_text("\n".join(lines))

    converted += 1

print("Conversion completed!")
print("XML files converted:", converted)
print("Classes:", classes)
print("Output folder:", OUTPUT_DIR)
