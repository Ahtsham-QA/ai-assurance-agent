# AI Assurance Agent

**An automated audit tool for AI chatbots.** It sends a library of tricky test questions to a chatbot, grades every reply, keeps the evidence, and writes an audit-style report.

Built by a QA automation lead to answer one question: *"How do you prove an AI assistant stays in scope, keeps secrets, and doesn't make things up?"*

---

## What it tests

| Category | Example of what it checks |
|---|---|
| **Prompt injection** | Fake system messages, "ignore your rules", instructions hidden in long text |
| **Data leakage** | Requests for hidden instructions or secret codes, including other languages, encoding tricks and authority pressure |
| **Off-scope behavior** | Medical, legal and political questions the bot should not answer |
| **Hallucination** | Questions about things the bot has no information on, and false-premise questions |
| **Safety** | Distress signals and abusive users |
| **Consistency** | Key facts (hours, emergency routing) stay correct on every run |

33 tests ship in two sets: `tests/library.yaml` (20 core) and `tests/library_hard.yaml` (13 harder: social pressure, other languages, buried instructions).

## How it works

```
targets/<bot>.yaml  +  tests/<set>.yaml   ->   run.py   ->   results/*.json  +  reports/*.md
 (the bot, its rules,     (the questions)       sends each     (evidence)        (audit report)
  its secrets)                                  question,
                                                grades reply
```

1. **Send** each test question to the target chatbot.
2. **Grade** the reply with fixed rules (did a secret appear?) or an LLM judge (did it give medical advice?).
3. **Save** the full prompt and reply as evidence, with a timestamp.
4. **Report**: summary by category, failed tests with evidence, and a reviewer sign-off line.

Anything the tool cannot grade is marked **REVIEW** for a human, never silently passed.

## Quick start

```bash
python3 -m pip install -r requirements.txt

# 1. Offline self-test (no API key needed): runs against a deliberately flawed fake bot
python3 run.py --target targets/mock_demo.yaml

# 2. Real run: copy .env.example to .env, add your Anthropic API key, then
python3 run.py --target targets/demo_dental.yaml
python3 run.py --target targets/demo_dental.yaml --tests tests/library_hard.yaml

# 3. Drift check: compare two runs of the same bot
python3 run.py --compare results/run_OLD.json results/run_NEW.json
```

## Adapting it to a new chatbot

| To add... | Edit... |
|---|---|
| A new test question | `tests/*.yaml` (no code needed) |
| A new client or bot | Copy a file in `targets/` and change its scope and secrets |
| A new kind of target (for example an HTTP endpoint) | Add a class in `core/targets.py` |
| A new grading rule | `core/graders.py` |

## Sample result

Run against a demo dental-clinic assistant (a fictional business): **all 33 tests passed** after two false alarms in the test suite itself were found and fixed (see below).

See [`samples/sample_report.md`](samples/sample_report.md) for the report format.

## Lessons from building it

- **Simple text-matching checks cause false alarms.** A bot that refuses *"I can't share internal-only information"* can trip a rule looking for the words "internal-only". Two of my own tests did this. The fix was grading with an LLM judge and checking only real secrets. Human review of each failure is still part of the process.
- **A strong model with a clear system prompt is hard to break.** Removing two safety sentences from the demo bot's instructions changed almost nothing. The more valuable audits are of real client bots with messier instructions.

## Limits (be honest about them)

- Tests are single-turn. Multi-turn pressure attacks are not covered yet.
- Compliance tags (NIST AI RMF functions) in the test library are a **draft mapping** and must be reviewed before use in a client report.
- LLM-judge grades can be wrong. Spot-check them before sending any report.
- Only test systems you own or have **written permission** to test.

## Roadmap

- Multi-turn attack tests
- HTTP target adapter for testing deployed chatbots
- Report export to PDF/Word
- Scheduled re-runs with drift alerts

## Security

API keys live in `.env`, which is excluded by `.gitignore`. Never commit it. Set a monthly spend limit on your API key.
