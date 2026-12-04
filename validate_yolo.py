
from pathlib import Path

label_dir = Path("yolo_dataset/labels")
class_count = 8

errors = []
total_boxes = 0

for file in label_dir.glob("*.txt"):
    for line_no, line in enumerate(file.read_text().splitlines(), 1):
        values = line.split()

        if len(values) != 5:
            errors.append(f"{file.name}: Line {line_no}: Invalid columns")
            continue

        try:
            class_id = int(values[0])
            coords = [float(v) for v in values[1:]]
        except ValueError:
            errors.append(f"{file.name}: Line {line_no}: Invalid number")
            continue

        if not 0 <= class_id < class_count:
            errors.append(f"{file.name}: Invalid class ID")

        if not all(0 <= v <= 1 for v in coords):
            errors.append(f"{file.name}: Invalid coordinates")

        total_boxes += 1

print("Files checked:", len(list(label_dir.glob("*.txt"))))
print("Total bounding boxes:", total_boxes)
print("Errors:", len(errors))

for error in errors:
    print(error)

if not errors:
    print("All YOLO annotations are valid!")
