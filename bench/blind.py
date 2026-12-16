"""Make a shuffled comparison sheet and a separate key for the operator."""

import csv
import json
import random
import sys
from pathlib import Path

runs = {}
current = None
for line in map(json.loads, Path(sys.argv[1]).read_text().splitlines()):
    if line.startswith("OPEN "):
        name = line.split()[1]
        current = None
        if name in {
            "persona.sqlite",
            "retrieval.sqlite",
            "control.sqlite",
            "equal.sqlite",
        }:
            current = runs[name] = []
    elif current is not None:
        if line.startswith("> h") and " say " in line:
            current.append("Visitor: " + line.split(" say ", 1)[1])
        elif line.startswith("Pax> "):
            current.append(line)
assert len(runs) == 4 and all(len(turns) == 6 for turns in runs.values())
order = list(runs)
random.SystemRandom().shuffle(order)
with open("ratings.csv", "x", newline="", encoding="utf8") as sheet, open(
    "key.csv", "x", newline=""
) as key:
    rows = csv.writer(sheet)
    rows.writerow(
        [
            "Sample",
            "Dialogue",
            "Naturalness (1-5)",
            "Vase correct (0/1)",
            "Place correct (0/1)",
            "Score correct (0/1)",
            "Cause correct (0/1)",
            "Notes",
        ]
    )
    for i, name in enumerate(order, 1):
        rows.writerow([i, "\n".join(runs[name]), "", "", "", "", "", ""])
        csv.writer(key).writerow([i, name])
