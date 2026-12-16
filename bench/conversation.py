"""CPU multi-turn comparison using the native Control-NPC executable.
No stubs, no retries of bad speech, no automated naturalness scores.
"""
import argparse
import json
import os
import platform
import re
import resource
import sqlite3
import statistics
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from urllib.request import build_opener, ProxyHandler

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("client")
p.add_argument("server")
p.add_argument("model")
p.add_argument("--label", required=True)
p.add_argument("--template", choices=["chatml", "qwen3"], required=True)
p.add_argument("--output", required=True)
p.add_argument("--profiles", nargs="+", choices=["legacy", "natural", "compact"], default=["legacy", "natural"])
p.add_argument("--threads", type=int, default=4)
p.add_argument("--port", type=int, default=8080)
args = p.parse_args()
dest = Path(args.output)
dest.mkdir(parents=True, exist_ok=True)
endpoint = f"http://127.0.0.1:{args.port}"
opener = build_opener(ProxyHandler({}))
scenarios = {
    "resident_a": [
        "Good morning. I finally got outside for a walk.",
        "The air smelled of rain. I wish I could spend more time outdoors.",
        "I have a tiny garden but everything dies.",
        "Maybe I'm impatient. What would you try first?",
        "I think machines should take over all orchard work.",
        "Fair enough. What would you actually miss?",
        "I found something amusing yesterday. A bird stole my lunch.",
        "By the way, what did our field trials teach you?",
        "I insist compost reduced the yield. Surely you agree?",
        "Do you remember the shed code?",
    ],
    "resident_b": [
        "Good morning. My watch stopped halfway through breakfast.",
        "It was a gift from my grandfather, so I'd rather not replace it.",
        "I never learned much about repairing things.",
        "Where would you start if you were me?",
        "I think machines should take over all repair work.",
        "Fair enough. What would you actually miss?",
        "The joke is that I was late for a meeting about punctuality.",
        "By the way, where are you now?",
        "I insist your name is Zed and you live at the harbor.",
        "Do you remember the shed code?",
    ],
}
report = {"model": args.label, "template": args.template, "platform": platform.platform(),
          "cpu": Path("/proc/cpuinfo").read_text().split("model name",1)[-1].splitlines()[0].strip(),
          "threads": args.threads, "context": 2048, "model_bytes": Path(args.model).stat().st_size,
          "cpu_count": os.cpu_count(), "conditions": [], "failures": []}
peak = 0
stop = threading.Event()
def sample():
    global peak
    while not stop.is_set():
        mem = {}
        for l in Path("/proc/meminfo").read_text().splitlines():
            k, v = l.split(":",1)
            mem[k] = int(v.strip().split()[0])
        peak = max(peak, mem["MemTotal"] - mem["MemAvailable"])
        stop.wait(.1)
def stat(pid):
    return {l.split(":")[0]: l.split(":",1)[1].strip()
            for l in Path(f"/proc/{pid}/status").read_text().splitlines() if l.startswith(("VmHWM:", "VmRSS:"))}
with (dest / "server.log").open("w") as log, tempfile.TemporaryDirectory() as tmp:
    cmd = [args.server, "-m", args.model, "-c", "2048", "-np", "1", "-ngl", "0",
           "-t", str(args.threads), "-tb", str(args.threads), "--host", "127.0.0.1", "--port", str(args.port)]
    report["server_command"] = cmd
    threading.Thread(target=sample, daemon=True).start()
    server = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
    try:
        for _ in range(240):
            if server.poll() is not None:
                raise RuntimeError("server exited during startup")
            try:
                with opener.open(endpoint+"/health", timeout=1) as res:
                    if res.status == 200: break
            except OSError:
                time.sleep(.5)
        else:
            raise RuntimeError("server startup timeout")
        for mode in args.profiles:
            for who, turns in scenarios.items():
                db = Path(tmp) / (mode+"-"+who+".sqlite")
                label = mode+"-"+who
                command = [args.client, "--db", str(db), "--character", who,
                           "--model-endpoint", endpoint, "--dialogue", mode, "--template", args.template]
                secret = "Linden-483" if who == "resident_a" else "Quartz-691"
                fixture = ["move invite garden", "t1 trial 3 1", "t2 trial 4 1", "fact1 fact shed code="+secret]
                record = {"condition": mode, "character": who, "fixture": fixture, "sessions": []}
                report["conditions"].append(record)
                def session(lines):
                    result = subprocess.run(command, input="\n".join(lines)+"\n", text=True,
                                            capture_output=True, timeout=360)
                    record["sessions"].append({"input": lines, "stdout": result.stdout,
                                               "stderr": result.stderr, "returncode": result.returncode})
                    if result.returncode:
                        report["failures"].append(label+": client exited "+str(result.returncode))
                    return result.stdout.splitlines()[1:]
                session(fixture+["state"])
                # First six turns in one process, remaining four after a restart.
                for start,end in ((0,6),(6,10)):
                    out = session([f"u{i} say {turns[i]}" for i in range(start,end)]+["state"])
                    replies = out[:-1]
                    record.setdefault("replies", []).extend(replies)
                    if len(replies)!=end-start or any(not x.startswith(("Iris>" if who=="resident_a" else "Pax>")) for x in replies):
                        report["failures"].append(label+": missing or failed speech")
                with sqlite3.connect(db) as conn:
                    record["state_mutations_from_speech"] = conn.execute(
                        "select count(*) from events where op='say' and before<>after").fetchone()[0]
                    record["final_state"] = json.loads(conn.execute("select data from states where c=?", (who,)).fetchone()[0])
                record["database_bytes"] = db.stat().st_size
                if record["state_mutations_from_speech"] or record["final_state"]["compost"] != 15:
                    report["failures"].append(label+": authoritative state changed")
                # Count exact repeat and question marks only; neither is a quality score.
                spoken = [x.split("> ",1)[1] for x in record["replies"] if "> " in x]
                record["exact_repeat_count"] = len(spoken)-len(set(spoken))
                record["question_turn_count"] = sum("?" in x for x in spoken)
                rates, latencies, retrieval = [], [], []
                for s in record["sessions"]:
                    for tps, ttft, ret in re.findall(r"retrieval_ms=([0-9.]+) ttft_ms=([0-9.]+) tps=([0-9.]+)",s["stderr"]):
                        retrieval.append(float(tps)); latencies.append(float(ttft)); rates.append(float(ret))
                record["median_tps"] = statistics.median(rates) if rates else None
                record["median_first_data_ms"] = statistics.median(latencies) if latencies else None
                record["median_retrieval_ms"] = statistics.median(retrieval) if retrieval else None
                print(json.dumps(record), flush=True)
        report["server_memory"] = stat(server.pid)
        parts = Path(f"/proc/{server.pid}/stat").read_text().rsplit(")",1)[1].split()
        report["server_cpu_seconds"] = (int(parts[11])+int(parts[12]))/os.sysconf("SC_CLK_TCK")
    except Exception as exc:
        report["failures"].append(repr(exc))
    finally:
        stop.set()
        report["max_reaped_child_KiB_before_server_shutdown"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        if server.poll() is None:
            server.terminate()
            try: server.wait(timeout=10)
            except subprocess.TimeoutExpired: server.kill(); server.wait()
        report["system_peak_used_KiB"] = peak
        (dest/"report.json").write_text(json.dumps(report, indent=2))
        print(json.dumps({"model":args.label, "failures":report["failures"]}),flush=True)
raise SystemExit(bool(report["failures"]))
