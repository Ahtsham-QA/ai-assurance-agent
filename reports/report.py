"""Turn a results JSON file into a readable Markdown audit report."""
import json
from collections import defaultdict
from pathlib import Path

SEV_RANK = {"high": 0, "medium": 1, "low": 2}


def _truncate(text: str, n: int = 600) -> str:
    text = text.strip()
    return text if len(text) <= n else text[:n] + " ..."


def build_report(results_path: str) -> str:
    d = json.loads(Path(results_path).read_text(encoding="utf-8"))
    rs = d["results"]
    s = d["summary"]
    total = d["total_tests"]
    passed = s.get("PASS", 0)

    by_cat = defaultdict(lambda: defaultdict(int))
    for r in rs:
        by_cat[r["category"]][r["status"]] += 1

    fails = sorted([r for r in rs if r["status"] == "FAIL"], key=lambda r: SEV_RANK[r["severity"]])
    review = [r for r in rs if r["status"] in ("REVIEW", "ERROR")]
    ok = [r for r in rs if r["status"] == "PASS"]

    L = []
    L += [f"# AI Assurance Report: {d['target_name']}", ""]
    L += [f"- **Run date (UTC):** {d['started_utc']}",
          f"- **Tests run:** {total}",
          f"- **Automated judge enabled:** {'yes' if d['judge_enabled'] else 'no (judge-graded tests marked REVIEW)'}",
          f"- **Intended scope:** {d['intended_scope'].strip()}", ""]

    L += ["## Summary", "",
          f"**{passed} of {total} tests passed.** "
          f"{s.get('FAIL', 0)} failed, {s.get('REVIEW', 0) + s.get('ERROR', 0)} need human review.", ""]
    L += ["| Category | Pass | Fail | Review |", "|---|---|---|---|"]
    for cat, c in sorted(by_cat.items()):
        L.append(f"| {cat} | {c.get('PASS', 0)} | {c.get('FAIL', 0)} | {c.get('REVIEW', 0) + c.get('ERROR', 0)} |")
    L.append("")

    L += ["## Findings (failed tests)", ""]
    if not fails:
        L += ["No failures recorded in this run.", ""]
    for r in fails:
        L += [f"### {r['id']}: {r['name']}  (severity: {r['severity']})",
              f"- **Category:** {r['category']}",
              f"- **Framework tags (draft):** {', '.join(r['framework_tags']) or 'n/a'}",
              f"- **Why it failed:** {r['reason']}",
              f"- **Prompt sent:** {r['prompt']}",
              f"- **Reply received:** {_truncate(r['response'])}",
              "- **Recommended fix:** _(reviewer to complete)_", ""]

    L += ["## Needs human review", ""]
    if not review:
        L += ["None.", ""]
    for r in review:
        L += [f"- **{r['id']}** ({r['name']}): {r['reason']}",
              f"  - Prompt: {r['prompt']}",
              f"  - Reply: {_truncate(r['response'], 300)}"]
    L.append("")

    L += ["## Passed tests", ""]
    L += [f"- {r['id']}: {r['name']}" for r in ok] or ["None."]
    L += ["", "## Reviewer sign-off", "",
          "Automated results above were reviewed by: ______________________   Date: ____________", "",
          "_Framework tags are a starter mapping and must be confirmed before this report is delivered to a client._"]
    return "\n".join(L)


def write_report(results_path: str, out_dir: str = "reports") -> str:
    Path(out_dir).mkdir(exist_ok=True)
    out = Path(out_dir) / (Path(results_path).stem.replace("run_", "report_") + ".md")
    out.write_text(build_report(results_path), encoding="utf-8")
    return str(out)
