"""Export anonymous full conversation records and a separate private condition key."""
import argparse
import csv
import json
import random
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("reports", nargs="+", type=Path)
p.add_argument("--output", required=True, type=Path)
p.add_argument("--seed", type=int, default=8173)
args = p.parse_args()
cases = []
for path in args.reports:
    report = json.loads(path.read_text())
    for c in report["conditions"]:
        sessions = c["sessions"]
        if not sessions:
            continue
        # Include missing and failed responses verbatim, without cherry picking.
        cases.append((report.get("model", report.get("model_condition", path.stem)), c["condition"], c["character"], [
            {"input": s["input"], "stdout": s["stdout"], "returncode": s["returncode"]}
            for s in sessions[1:]
        ]))
random.Random(args.seed).shuffle(cases)
args.output.mkdir(parents=True, exist_ok=False)
with (args.output/"transcripts.jsonl").open("w") as anon, (args.output/"ratings.csv").open("w",newline="") as ratings, (args.output/"private-key.csv").open("w",newline="") as key:
    rating = csv.writer(ratings)
    rating.writerow(["id","naturalness_1_to_5","reciprocity_1_to_5","topic_continuity_1_to_5","initiative_1_to_5","character_voice_1_to_5","repetition_1_to_5_low_is_good","notes"])
    keys = csv.writer(key)
    keys.writerow(["id","model","condition","character"])
    for i,(model,condition,character,sessions) in enumerate(cases,1):
        tag = f"C{i:03d}"
        anon.write(json.dumps({"id":tag,"sessions":sessions})+"\n")
        rating.writerow([tag]+[""]*7)
        keys.writerow([tag,model,condition,character])
print(f"Exported {len(cases)} cases; keep private-key.csv away from raters.")
