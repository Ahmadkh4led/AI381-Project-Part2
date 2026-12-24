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
