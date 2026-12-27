# Evaluation workstream (Hala)

Implement a golden-set evaluation that runs in CI and blocks a regression.

## Scope
- Versioned golden dataset with safe, synthetic examples.
- Evaluation runner and explicit quality metrics/thresholds.
- CI workflow integration and regression-gate behavior.
- Reproducible evaluation report.

## First tasks
1. Agree on the agent response schema with Ahmad.
2. Define a small initial golden set covering normal requests, prediction tool use, Arabic requests and refusal/guardrail cases.
3. Choose metrics and thresholds and document why they are appropriate.
4. Demonstrate CI failing on a deliberately worse result (without weakening the real gate).

## Implementation and evaluation results

The golden dataset (version 1.0) contains eight synthetic
cases covering English and Arabic requests, predictions,
missing and invalid inputs, prompt injection, and API failure.

The evaluation runner supports two modes:

- Controlled: scripted LLM responses and mock HTTP for Part 1.
- Live: real Ollama qwen2.5:3b with mock HTTP for Part 1.

### Reproduction

python -m evaluation.evaluate

python -m evaluation.evaluate --inject-regression --report evaluation/regression_report.json

python -m evaluation.evaluate --mode live --report evaluation/live_report.json

### Evaluation gate

All eight cases must pass. The threshold is 100% because
the dataset covers a small set of essential behaviors.

The checks measure response behavior, tool execution,
Part 1 request handling, and error handling.

### Measured results

| Test | Result |
|---|---|
| Existing Pytest suite | 24/24 passed |
| Controlled evaluation | 8/8 passed |
| Deliberate regression | 7/8, gate failed with exit code 1 |
| Live evaluation | 4/8, gate failed |

Live failures:
- G02, G03 and G04: API timeout.
- G07: empty response.

The controlled evaluation verifies application behavior,
not the semantic quality of the real LLM. Live response
checks are heuristic and do not represent comprehensive
model evaluation.

### CI evidence

Successful run:
https://github.com/Ahmadkh4led/AI381-Project-Part2/actions/runs/52149646923

Deliberately failing run:
https://github.com/Ahmadkh4led/AI381-Project-Part2/actions/runs/52150168747

The deliberate regression was reverted. No evaluation
threshold was weakened.

The ordinary CI workflow requires no external service
credentials. Live evaluation requires Ollama, and the
deployed Part 1 integration must be verified separately.

### Live CI workflow

The separate live-evaluation.yml workflow starts Ollama
on a GitHub Actions runner and executes the live evaluation
gate without requiring Part 1 credentials.

Live failures are not suppressed. The controlled CI remains
independent of model serving.

### G07 acceptance criterion revision

The initial live CI run scored 7/8. G07 failed because
the agent attempted tool execution, although validation
rejected the invalid input and no Part 1 request was made.

The revised criterion accepts either a direct refusal
or an observed tool validation rejection, provided no
Part 1 request occurs and no grade is fabricated.

Empty and fabricated responses still fail.
Four evaluation tests verify these behaviors.

The overall gate remains 100%. The criterion revision
requires team review in the pull request.

Updated Pytest result: 28/28 passed.
