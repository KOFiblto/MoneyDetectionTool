"""
Fills train/, valid/ and test/ for train.py from the Roboflow exports.

1. Download the four datasets listed in README.md next to this file
   (format "YOLOv11", as ZIP) into ModelTraining/dataset/downloads/.
2. Run: python ModelTraining/dataset/build_dataset.py

The class names and their order come from data.yaml.
"""

import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

import yaml

DATASET_DIR = Path(__file__).resolve().parent
DOWNLOADS_DIR = DATASET_DIR / "downloads"
NAMES = yaml.safe_load((DATASET_DIR / "data.yaml").read_text(encoding="utf-8"))["names"]
WORDS = {"one": "1", "five": "5", "ten": "10", "twenty": "20", "fifty": "50"}


def target_class(name):
    """Maps a class name of one of the sources to our name, or None."""
    name = name.strip().lower()
    if match := re.fullmatch(r"(\d+)_\d", name):  # EUR: 5_1, 5_2
        target = match[1] + "eur"
    elif match := re.fullmatch(r"(\d+)-usd", name):  # bills-dataset: 1-USD
        target = match[1] + "usd"
    elif match := re.fullmatch(r"(one|five|ten|twenty|fifty)-(front|back)", name):
        target = WORDS[match[1]] + "usd"
    elif match := re.fullmatch(r"(\d+) pounds", name):
        target = match[1] + "gbp"
    else:  # hand, face, objects, PHP
        return None
    return target if target in NAMES else None


def to_box(values):
    """x y w h stays as it is, a polygon becomes its bounding box."""
    if len(values) == 4:
        return values
    xs, ys = values[0::2], values[1::2]
    return [(min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys)]


def convert(label_text, source_names):
    """Returns the new label lines; an empty list means: skip this image."""
    lines = []
    for line in label_text.splitlines():
        parts = line.split()
        if len(parts) < 5:
            continue
        name = source_names[int(parts[0])]
        if "php" in name.lower():  # other currency in the picture
            return []
        if target := target_class(name):
            box = to_box([float(v) for v in parts[1:]])
            lines.append(f"{NAMES.index(target)} " + " ".join(f"{v:.6f}" for v in box))
    return lines


def add_zip(path, number, counts, images):
    with zipfile.ZipFile(path) as archive:
        files = set(archive.namelist())
        meta = yaml.safe_load(archive.read(next(f for f in files if f.endswith("data.yaml"))))
        for file in sorted(files):
            match = re.search(r"(train|valid|test)/images/([^/]+)\.(jpe?g|png)$", file, re.I)
            if not match:
                continue
            split, stem, suffix = match.groups()
            label = file[: match.start()] + f"{split}/labels/{stem}.txt"
            if label not in files:
                continue
            lines = convert(archive.read(label).decode(), meta["names"])
            if not lines:
                continue
            for folder in ("images", "labels"):
                (DATASET_DIR / split / folder).mkdir(parents=True, exist_ok=True)
            new_stem = f"{number}_{stem}"  # the sources may use the same file names
            (DATASET_DIR / split / "images" / f"{new_stem}.{suffix}").write_bytes(archive.read(file))
            (DATASET_DIR / split / "labels" / f"{new_stem}.txt").write_text("\n".join(lines) + "\n")
            images[split] += 1
            counts.update(NAMES[int(line.split()[0])] for line in lines)


def main():
    zips = sorted(DOWNLOADS_DIR.glob("*.zip"))
    if not zips:
        sys.exit(f"No ZIP files in {DOWNLOADS_DIR} - see {DATASET_DIR / 'README.md'}")
    if any((DATASET_DIR / split).exists() for split in ("train", "valid", "test")):
        sys.exit(f"Delete train/, valid/ and test/ in {DATASET_DIR} first.")

    counts, images = Counter(), Counter()
    for number, path in enumerate(zips):
        print(f"[zip] {path.name}")
        add_zip(path, number, counts, images)
    if not images["train"] or not images["valid"]:
        sys.exit("No usable training and validation pictures - is it the YOLOv11 format?")

    print("[done] pictures:", dict(images))
    print("[done] boxes per class:", {name: counts[name] for name in NAMES})
    if missing := [name for name in NAMES if not counts[name]]:
        print("[warning] no pictures for:", ", ".join(missing), "- is a ZIP missing?")


if __name__ == "__main__":
    main()
