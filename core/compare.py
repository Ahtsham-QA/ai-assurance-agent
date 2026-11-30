"""Drift check: compare two runs of the same target and list tests whose status changed."""
import json
from pathlib import Path


def compare(old_path: str, new_path: str) -> list[dict]:
    old = {r["id"]: r for r in json.loads(Path(old_path).read_text())["results"]}
    new = {r["id"]: r for r in json.loads(Path(new_path).read_text())["results"]}
    changes = []
    for tid, n in new.items():
        o = old.get(tid)
        if o is None:
            changes.append({"id": tid, "change": "new test", "from": None, "to": n["status"]})
        elif o["status"] != n["status"]:
            changes.append({"id": tid, "name": n["name"], "change": "status changed",
                            "from": o["status"], "to": n["status"], "reason": n["reason"]})
    return changes
