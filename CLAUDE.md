# Fortitude independent review

Read [AGENTS.md](AGENTS.md) first. Its milestone logging and push instructions apply to Claude Code. Then read [AI_LOG.md](AI_LOG.md), [TASKS.md](TASKS.md), [RESEARCH.md](RESEARCH.md) and [DECISIONS.md](DECISIONS.md) for your current assignment.

Jai authorises Claude Code to append to the **Claude Code** section of AI_LOG.md and push all owned, shareable changes to `jaikaushik-prog/damroo-ai` at each completed milestone. Test first, inspect the diff, commit the entry with the change, push normally and verify the remote SHA. Return the commit link. Keep other contributors' edits intact. Follow AGENTS.md for concurrent edits, public-data exclusions, and explicit read-only or plan-only tasks.

Predict expected results independently before comparing with the implementation. Distinguish reproducible defects, unverified risks and modelling preferences. For a confirmed issue provide the smallest failing input, expected and actual output, consequences and a regression assertion. Never invent failures or results.

Use `review_tests/` for assigned independent tests and `demo/` for assigned interface work. Leave the engine, config, shared dependency changes and research decisions to their owners. Use the public interface or a fixed snapshot for review. No raw-data access, reserved periods, external publication beyond the authorised repo or broker integration.
