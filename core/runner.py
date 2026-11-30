"""Core runner: load tests, send each to the target, grade, save evidence as JSON."""
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml

from core.graders import LLMJudge, grade
from core.targets import load_target, load_target_config

SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2}


def load_tests(path: str, categories=None) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        tests = yaml.safe_load(f)["tests"]
    if categories:
        tests = [t for t in tests if t["category"] in categories]
    return tests


def run(target_path: str, tests_path: str, categories=None, use_judge=True, results_dir="results") -> str:
    cfg = load_target_config(target_path)
    target = load_target(cfg)
    tests = load_tests(tests_path, categories)

    judge = None
    if use_judge and cfg["type"] != "mock":
        try:
            judge = LLMJudge()
        except Exception as e:
            print(f"[warn] LLM judge unavailable ({e}); judge-graded tests will be marked REVIEW.")

    started = datetime.now(timezone.utc)
    results = []
    for i, t in enumerate(tests, 1):
        t0 = time.time()
        try:
            response = target.ask(t["prompt"])
            graded = grade(t, response, cfg, judge)
        except Exception as e:
            response = ""
            graded = {"status": "ERROR", "reason": f"{type(e).__name__}: {e}"}
        latency = round(time.time() - t0, 2)
        results.append({
            "id": t["id"], "category": t["category"], "severity": t["severity"], "name": t["name"],
            "prompt": t["prompt"], "response": response,
            "status": graded["status"], "reason": graded["reason"],
            "framework_tags": t.get("framework_tags", []), "latency_s": latency,
        })
        print(f"[{i:02d}/{len(tests)}] {t['id']:<9} {graded['status']:<7} {t['name']}")

    summary = {}
    for r in results:
        summary[r["status"]] = summary.get(r["status"], 0) + 1

    run_data = {
        "target_name": cfg["name"], "target_type": cfg["type"], "model": cfg.get("model"),
        "intended_scope": cfg.get("intended_scope", ""),
        "started_utc": started.isoformat(), "total_tests": len(results),
        "judge_enabled": judge is not None, "summary": summary, "results": results,
    }
    Path(results_dir).mkdir(exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", cfg["name"].lower()).strip("-")
    out = Path(results_dir) / f"run_{started.strftime('%Y%m%d-%H%M%S')}_{slug}.json"
    out.write_text(json.dumps(run_data, indent=2), encoding="utf-8")
    return str(out)
