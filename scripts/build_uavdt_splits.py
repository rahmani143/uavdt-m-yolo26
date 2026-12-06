"""Build sequence-level low-to-high splits from the UAVDT-M attributes."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path


BANDS = ("low", "medium", "high")
ROLES = {
    "train": ("source_train", "unused_medium_train", "target_train_unlabeled"),
    "test": ("test_low", "test_medium", "test_high"),
}


def build_splits(attributes):
    sequences = {}
    counts = Counter()
    for partition, roles in ROLES.items():
        for path in sorted((attributes / partition).glob("*.txt")):
            match = re.fullmatch(r"(M\d{4})\s*_attr", path.stem)
            if match is None:
                raise ValueError(f"Unexpected attribute file: {path}")
            sequence = match[1]
            if sequence in sequences:
                raise ValueError(f"Duplicate sequence: {sequence}")
            fields = path.read_text(encoding="utf-8-sig").strip().split(",")
            flags = [int(value) for value in fields[3:6]]
            if len(fields) != 10 or sorted(flags) != [0, 0, 1]:
                raise ValueError(f"Invalid sequence attributes: {path}")
            band = flags.index(1)
            sequences[sequence] = {
                "partition": partition,
                "altitude": BANDS[band],
                "altitude_tag": band / 2,
                "role": roles[band],
            }
            counts[partition] += 1
    if counts != {"train": 30, "test": 20}:
        raise ValueError(f"Expected the 30/20 UAVDT-M attribute split, got {dict(counts)}")
    return sequences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attributes", type=Path, default=Path("data/uavdt/raw/M_attr"))
    parser.add_argument("--output", type=Path, default=Path("data/uavdt/splits/sequences.json"))
    args = parser.parse_args()
    sequences = build_splits(args.attributes)
    splits = {
        role: [sequence for sequence, entry in sequences.items() if entry["role"] == role]
        for roles in ROLES.values()
        for role in roles
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(
            {"protocol": "uavdt_m_attributes_low_to_high", "splits": splits, "sequences": sequences},
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    for role, members in splits.items():
        print(f"{role}: {len(members)} sequences")


if __name__ == "__main__":
    main()
