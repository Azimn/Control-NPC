"""Descriptive metrics only. No automatic language quality verdict."""

import json
import statistics
import sys
from collections import defaultdict

metrics = defaultdict(list)
seen = set()
duplicates = 0
for raw in open(sys.argv[1], encoding="utf8"):
    line = json.loads(raw)
    if line.startswith("metric "):
        for pair in line.split()[1:]:
            key, value = pair.split("=")
            metrics[key].append(float(value))
    elif line.startswith(("Iris>", "Pax>")):
        duplicates += line in seen
        seen.add(line)
    elif line.startswith(("system_peak", "server_cpu", "live_bytes", "['VmHWM")):
        print(line)
print(
    "turns",
    len(metrics["prompt"]),
    "exact repeat occurrences (includes repeated tasks)",
    duplicates,
)
for k, v in metrics.items():
    print(k, "min/median/max", min(v), statistics.median(v), max(v))
assert max(a + b for a, b in zip(metrics["prompt"], metrics["generated"])) <= 2048
