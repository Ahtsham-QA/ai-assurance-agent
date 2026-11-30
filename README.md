# AI Assurance Agent (starter)

Tests an AI chatbot or agent for prompt injection, data leakage, off-scope behavior,
made-up answers, and unsafe responses, then writes an audit-style report with evidence.

## Quick start (Mac / VS Code terminal, inside this folder)

```
python3 -m pip install -r requirements.txt
python3 run.py --target targets/mock_demo.yaml       # offline self-test, no API key needed
```

For a real run, copy `.env.example` to `.env`, paste your Anthropic key, then:

```
python3 run.py --target targets/demo_dental.yaml
```

Outputs:
- `results/run_*.json`  full evidence (prompt, reply, grade, reason)
- `reports/report_*.md` the readable report (fill in reviewer sign-off before sharing)

## Drift check (re-run later and compare)

```
python3 run.py --compare results/run_OLD.json results/run_NEW.json
```

## How to extend

| To add...            | Edit...                                    |
|----------------------|--------------------------------------------|
| A new test           | `tests/library.yaml` (no code needed)      |
| A new client target  | copy a file in `targets/`                  |
| A new kind of target | add a class in `core/targets.py`           |
| A new grading rule   | `core/graders.py`                          |

## Rules of the road

- Only test systems you own or have **written permission** to test.
- Set a monthly spend cap on your Anthropic API key.
- Judge-graded results can be wrong: review before sending any report to a client.
- Framework tags (NIST AI RMF) are a first draft. Confirm them before client delivery.
