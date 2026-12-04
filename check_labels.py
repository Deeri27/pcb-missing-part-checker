
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter

annotation_folder = Path("annotations")

labels = Counter()

for file in annotation_folder.glob("*.xml"):
    root = ET.parse(file).getroot()

    for obj in root.findall("object"):
        name = obj.findtext("name")
        if name:
            labels[name] += 1

print("\nPCB Annotation Labels:")
for name, count in sorted(labels.items()):
    print(f"{name}: {count}")

print("\nTotal annotated objects:", sum(labels.values()))
print("Total XML files:", len(list(annotation_folder.glob("*.xml"))))
