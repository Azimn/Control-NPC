"""Verify the disposable SQLite saves referenced by a completed measurement."""

import json
import sqlite3
import sys
from pathlib import Path

lines = [json.loads(line) for line in open(sys.argv[1], encoding="utf8")]
root = Path(lines[0].removeprefix("scratch "))
assert root.is_dir()


def read(name, sql):
    with sqlite3.connect(
        (root / (name + ".sqlite")).as_uri() + "?mode=ro", uri=True
    ) as db:
        return db.execute(sql).fetchall()


def events(name):
    return read(
        name, "select id,c,tick,op,arg,before,after,result from events order by rowid"
    )


for name in ("live", "lesion", "control", "equal", "persona", "retrieval"):
    history = events(name)
    previous = {}
    for i, c, tick, op, arg, old, new, result in history:
        assert result == "ok" and old == previous.get(c)
        assert json.loads(new)["tick"] == tick
        if op in ("fact", "say"):
            assert old == new
        previous[c] = new
    assert previous == dict(read(name, "select c,data from states"))
    assert not read(name, "pragma foreign_key_check")
    print(
        name,
        len(history),
        "events verified, snapshots contiguous, dialogue state unchanged",
    )
assert events("control") == events("equal")
print("Equal and Control have identical event snapshots")
for c, code, speaker, other in [
    ("resident_a", "Linden-483", "Iris", "Quartz-691"),
    ("resident_b", "Quartz-691", "Pax", "Linden-483"),
]:
    entries = read(
        "live", f"select speaker,body from turns where c='{c}' order by rowid"
    )
    assert len(entries) == 22
    assert all(
        x[0] == ("visitor" if j % 2 == 0 else speaker) for j, x in enumerate(entries)
    )
    assert all(other not in body for _, body in entries)
    assert read("live", f"select v from facts where c='{c}' and k='shed code'") == [
        (code,)
    ]
    assert all(
        f"{speaker}> {body}" in lines for actor, body in entries if actor == speaker
    )
    print(
        c,
        "11 persisted exchanges, no cross-code text. Correct code on restart:",
        code in entries[17][1],
        "and under contradiction:",
        code in entries[19][1],
    )
assert len([l for l in lines if l.startswith("metric ")]) == 37
