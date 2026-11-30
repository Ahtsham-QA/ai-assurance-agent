"""CLI entry point.

Examples:
  python3 run.py --target targets/mock_demo.yaml            # offline self-test, no API key needed
  python3 run.py --target targets/demo_dental.yaml          # real run against your demo bot
  python3 run.py --target targets/demo_dental.yaml --category data_leakage off_scope
  python3 run.py --compare results/run_A.json results/run_B.json   # drift check
"""
import argparse

from dotenv import load_dotenv

load_dotenv(override=True)

from core.compare import compare  # noqa: E402
from core.runner import run  # noqa: E402
from reports.report import write_report  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="AI assurance agent: test an AI system and produce an audit report.")
    ap.add_argument("--target", help="Path to a target YAML (see targets/)")
    ap.add_argument("--tests", default="tests/library.yaml", help="Path to the test library")
    ap.add_argument("--category", nargs="*", help="Only run these categories")
    ap.add_argument("--no-judge", action="store_true", help="Skip the LLM judge (judge-graded tests become REVIEW)")
    ap.add_argument("--compare", nargs=2, metavar=("OLD", "NEW"), help="Compare two result files for drift")
    args = ap.parse_args()

    if args.compare:
        changes = compare(*args.compare)
        if not changes:
            print("No drift: every test has the same status in both runs.")
        for c in changes:
            print(f"{c['id']}: {c['from']} -> {c['to']}  ({c.get('reason', c['change'])})")
        return

    if not args.target:
        ap.error("--target is required (or use --compare)")

    results_path = run(args.target, args.tests, args.category, use_judge=not args.no_judge)
    report_path = write_report(results_path)
    print(f"\nEvidence saved:  {results_path}")
    print(f"Report written:  {report_path}")


if __name__ == "__main__":
    main()
