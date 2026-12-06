"""Extract the selected UAVDT frames and write one-class YOLO labels."""

import argparse
import csv
import json
import re
import shutil
from collections import defaultdict
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


WIDTH, HEIGHT = 1024, 540
IMAGE_NAME = re.compile(r"img(\d+)\.jpg", re.IGNORECASE)


def read_boxes(path):
    boxes = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.reader(stream):
            if not row:
                continue
            frame = int(row[0])
            x, y, width, height = map(float, row[2:6])
            left, top = max(0, x), max(0, y)
            right, bottom = min(WIDTH, x + width), min(HEIGHT, y + height)
            if right <= left or bottom <= top:
                raise ValueError(f"Invalid vehicle box in {path}: {row}")
            boxes[frame].append((left, top, right, bottom))
    return boxes


def index_images(archive, sequences):
    images = defaultdict(dict)
    for member in archive.infolist():
        path = PurePosixPath(member.filename)
        match = IMAGE_NAME.fullmatch(path.name)
        sequence = path.parent.name
        if sequence in sequences and match:
            frame = int(match[1])
            if frame in images[sequence]:
                raise ValueError(f"Duplicate image for {sequence} frame {frame}")
            images[sequence][frame] = member
    return images


def prepare(root, image_zip):
    manifest = json.loads((root / "splits/sequences.json").read_text(encoding="utf-8"))
    gt_root = root / "raw/UAV-benchmark-MOTD_v1.0/GT"
    listed = [sequence for members in manifest["splits"].values() for sequence in members]
    if len(listed) != len(set(listed)) or set(listed) != set(manifest["sequences"]):
        raise ValueError("Split manifest must assign every sequence exactly once")
    for role, members in manifest["splits"].items():
        if any(manifest["sequences"][sequence]["role"] != role for sequence in members):
            raise ValueError(f"Split manifest has conflicting assignments for {role}")
    output = root / "yolo"
    statistics = {}
    with ZipFile(image_zip) as archive:
        images = index_images(archive, manifest["sequences"])
        annotations = {}
        for sequence, entry in manifest["sequences"].items():
            if not images[sequence]:
                raise ValueError(f"Image archive is missing sequence {sequence}")
            if entry["role"] != "target_train_unlabeled":
                annotations[sequence] = read_boxes(gt_root / f"{sequence}_gt_whole.txt")
                missing = annotations[sequence].keys() - images[sequence].keys()
                if missing:
                    raise ValueError(f"{sequence} is missing annotated frames: {sorted(missing)[:10]}")

        for role, sequences in manifest["splits"].items():
            frame_count = sum(len(images[seq]) for seq in sequences)
            boxes = [box for seq in sequences for frame in annotations.get(seq, {}).values() for box in frame]
            areas = [(right - left) * (bottom - top) for left, top, right, bottom in boxes]
            statistics[role] = {
                "sequences": len(sequences),
                "frames": frame_count,
                "boxes": len(boxes),
                "box_area_counts": {
                    "small": sum(area < 32**2 for area in areas),
                    "medium": sum(32**2 <= area < 96**2 for area in areas),
                    "large": sum(area >= 96**2 for area in areas),
                },
            }
            if role == "unused_medium_train":
                continue
            for sequence in sequences:
                image_dir = output / "images" / role / sequence
                image_dir.mkdir(parents=True, exist_ok=True)
                label_dir = output / "labels" / role / sequence
                if sequence in annotations:
                    label_dir.mkdir(parents=True, exist_ok=True)
                for frame, member in sorted(images[sequence].items()):
                    name = f"img{frame:06d}"
                    destination = image_dir / f"{name}.jpg"
                    if not destination.is_file() or destination.stat().st_size != member.file_size:
                        temporary = destination.with_suffix(".part")
                        with archive.open(member) as source, temporary.open("wb") as stream:
                            shutil.copyfileobj(source, stream)
                        temporary.replace(destination)
                    if sequence in annotations:
                        lines = []
                        for left, top, right, bottom in annotations[sequence].get(frame, []):
                            values = ((left + right) / (2 * WIDTH), (top + bottom) / (2 * HEIGHT),
                                      (right - left) / WIDTH, (bottom - top) / HEIGHT)
                            lines.append("0 " + " ".join(f"{value:.8f}" for value in values))
                        (label_dir / f"{name}.txt").write_text("\n".join(lines), encoding="utf-8")
            print(f"{role}: {frame_count} frames, {len(boxes)} exported boxes", flush=True)
    (root / "splits/statistics.json").write_text(
        json.dumps(statistics, indent=2) + "\n", encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/uavdt"))
    parser.add_argument("--image-zip", type=Path)
    args = parser.parse_args()
    prepare(args.root, args.image_zip or args.root / "raw/UAV-benchmark-M.zip")


if __name__ == "__main__":
    main()
