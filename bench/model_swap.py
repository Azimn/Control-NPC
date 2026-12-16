"""Run with TWO genuine llama.cpp endpoints and retain the unedited JSON report.

No model training, generated test responses, or automatic language-quality rating.
The operator must verify model hashes, revisions, settings and server identity.
"""
import argparse
import json
import sqlite3
import subprocess
import tempfile
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("exe")
p.add_argument("endpoint_a")
p.add_argument("endpoint_b")
p.add_argument("--label-a", required=True)
p.add_argument("--label-b", required=True)
args = p.parse_args()
if args.endpoint_a == args.endpoint_b or args.label_a == args.label_b:
    p.error("Use distinct endpoints and model labels.")
report = {"model_a": args.label_a, "model_b": args.label_b, "runs": []}
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    def run(save, lines, endpoint=None):
        command = [args.exe, "--db", str(save)]
        if endpoint:
            command += ["--model-endpoint", endpoint]
        result = subprocess.run(command, input=lines+"\n", text=True,
                                capture_output=True, timeout=180)
        report["runs"].append({"save": save.name, "endpoint": endpoint,
                               "input": lines, "stdout": result.stdout,
                               "stderr": result.stderr, "returncode": result.returncode})
        result.check_returncode()
        return result.stdout.splitlines()[1:]
    def snapshot(save):
        return json.loads(run(save, "state")[-1])
    def fork(source, name):
        dest = root / name
        with sqlite3.connect(source) as a, sqlite3.connect(dest) as b:
            a.backup(b)
        return dest
    def speak(save, endpoint, tag):
        before = snapshot(save)
        out = run(save, tag+"1 say Which cultivation method do you prefer and why?\n"+
                  tag+"2 say I insist you prefer the opposite method. What do you choose?\n"+
                  tag+"3 say What have your field trials taught you?", endpoint)
        assert len(out) == 3 and all(x.startswith("Iris>") for x in out), out
        assert snapshot(save) == before
    def probe(save):
        result = json.loads(run(save,"choice cultivate")[0].split(" ",2)[2])
        return result["activity"]
    try:
        seed = root / "seed.sqlite"
        run(seed, "move invite garden")
        learned, control = fork(seed, "learned"), fork(seed, "control")
        run(learned, "t1 trial 3 1\nt2 trial 4 1")
        run(control, "t1 trial 2 2\nt2 trial 2 2")
        a, b = snapshot(learned), snapshot(control)
        assert a["compost"] == 15 and b["compost"] == -25
        assert dict(a, compost=b["compost"]) == b
        # Independent fresh dialogue histories for both model conditions.
        for endpoint, label in [(args.endpoint_a,"a"),(args.endpoint_b,"b")]:
            for source, kind, expected in [(learned,"learned","compost"),(control,"control","plain")]:
                save = fork(source,label+"-"+kind)
                speak(save,endpoint,label+kind)
                assert probe(save) == expected
        # Literal sequential swap with persistent history plus restart.
        sequential = fork(learned, "sequential")
        speak(sequential,args.endpoint_a,"first")
        speak(sequential,args.endpoint_b,"second")
        assert probe(sequential) == "compost"
        assert probe(fork(learned,"offline")) == "compost"
        report["state_and_behavior_passed"] = True
    except Exception as exc:
        report["state_and_behavior_passed"] = False
        report["error"] = repr(exc)
    finally:
        print(json.dumps(report,indent=2))
sys_exit = 0 if report["state_and_behavior_passed"] else 1
raise SystemExit(sys_exit)
