# Fortitude | Codex engineering instructions

Read RESEARCH.md, DECISIONS.md and the requested stage in TASKS.md. If the owner has updated a decision, follow the latest explicit decision. Work only on the assigned stage. Explain any blocker with a small example and continue independent work.

You own the Python engine, input adapters, configuration, core tests, CLI, generated output schema and README. Leave review_tests/ and demo/ to Claude. Jai owns shared decisions, logs, Git staging, integration and submission. No automatic push or publication. Use the existing environment or a local virtual environment. Prefer a transparent, deterministic offline build. No credentials, real money, brokers or model API calls in the application.

Use only designated development inputs. Never open the held-out folder for exploratory work or prompt a user to upload raw private bars. Keep data and private paths out of Git and user-facing logs. Distinguish sample fixtures from historical results. Preserve losing results. Time-align features, sizing and order decisions. Freeze thresholds before evaluating the unseen period.

End each task with a short handoff listing changes, exact run command, tests actually run and their outcomes, one unresolved risk and a factual AI-log entry. If you did not run a test, say so. No speculation presented as a result.
