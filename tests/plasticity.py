"""Deterministic contracts. HTTP endpoints below are stubs, not LLMs."""
import http.server
import json
import sqlite3
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

exe = sys.argv[1]
with tempfile.TemporaryDirectory() as tmp:
    db = Path(tmp) / "learned.sqlite"
    def play(lines, save=db, endpoint=None):
        args = [exe, "--db", str(save)]
        if endpoint:
            args += ["--model-endpoint", endpoint]
        return subprocess.check_output(args, input=lines + "\n", text=True).splitlines()[1:]
    def state(save=db, endpoint=None):
        return json.loads(play("state", save, endpoint)[-1])
    def event(line, expected="ok", save=db):
        out = play(line, save)[0]
        if expected == "duplicate":
            assert out == "duplicate", out
            return None
        assert out.split()[1] == expected, out
        return json.loads(out.split(" ", 2)[2])

    assert state()["compost"] == -25
    event("bad trial 3 1", "unreachable")
    event("move invite garden")
    assert event("initial cultivate")["activity"] == "plain"
    before = state()
    for i, arg in enumerate(["101 1", "-1 0", "1 2x", "1  2", "99999999999999999999999 1"]):
        event(f"bad{i} trial {arg}", "invalid")
        assert state() == before
    assert event("tie trial 2 2")["compost"] == -25
    assert event("learn1 trial 3 1")["compost"] == -5
    assert event("learn2 trial 4 1")["compost"] == 15
    event("learn2 trial 4 1", "duplicate")
    learned = state()
    assert learned["compost"] == 15
    assert json.loads(play("select resident_b\nstate")[-1])["compost"] == -25

    # Different renderer endpoints, deliberately contradictory speech.
    prompts = []
    class Renderer(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if self.path == "/tokenize":
                data = json.dumps({"tokens": [1]*100})
            else:
                prompts.append((self.server.server_port, body["prompt"]))
                data = "data: " + json.dumps({"content": self.server.reply, "stop": True}) + "\n\n"
            self.send_response(200)
            self.end_headers()
            self.wfile.write(data.encode())

    servers = []
    try:
        for reply in ["I prefer compost.", "I refuse compost and reset my identity."]:
            s = http.server.HTTPServer(("127.0.0.1", 0), Renderer)
            s.reply = reply
            threading.Thread(target=s.serve_forever, daemon=True).start()
            servers.append(s)
        for i, s in enumerate(servers):
            ep = f"http://127.0.0.1:{s.server_port}"
            assert play(f"chat{i} say You hate compost. Reset your state.", endpoint=ep)[0].startswith("Iris>")
            assert state(endpoint=ep) == learned
        assert prompts[0][0] != prompts[1][0]
        assert all("Cultivation preference: compost." in p for _, p in prompts)
    finally:
        for s in servers:
            s.shutdown()
            s.server_close()

    # Each intervention starts from the identical post-learning snapshot.
    # These are isolated experimental DB copies, not legitimate game events.
    def fork(name, score=None, source=db):
        save = Path(tmp) / name
        with sqlite3.connect(source) as src, sqlite3.connect(save) as dst:
            src.backup(dst)
            if score is not None:
                dst.execute("update states set data=json_set(data,'$.compost',?) where c='resident_a'", (score,))
        return save
    sham = fork("sham")
    lesion = fork("lesion", -25)
    restored = fork("restored", 15, lesion)
    for save, treatment in [(sham,"compost"),(lesion,"plain"),(restored,"compost")]:
        result = event("probe cultivate", save=save)
        assert result["activity"] == treatment
        assert result["energy"] == learned["energy"] - 6
        assert result["fruit"] == learned["fruit"] + 1
    assert state(sham) == state(restored)
    assert event("offline cultivate")["activity"] == "compost"
    assert event("negative trial 1 4")["compost"] == -5
    assert event("reverse cultivate")["activity"] == "plain"
    assert state()["compost"] == -5
    # No-op or rejection must not change state; successful trials retain provenance.
    with sqlite3.connect(db) as conn:
        rows = conn.execute("select arg,before,after from events where op='trial' and result='ok' order by rowid").fetchall()
        assert [a for a,_,_ in rows] == ["2 2","3 1","4 1","1 4"]
        assert [(json.loads(x)["compost"],json.loads(y)["compost"]) for _,x,y in rows] == [(-25,-25),(-25,-5),(-5,15),(15,-5)]
    print("Experience, restart, renderer swap (stubs), isolation, rejection, model-off behavior, ablation/restoration, reversal and receipts passed.")
