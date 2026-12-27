# Fortitude | Jai's hackathon control sheet

Dumroo Problem 1 · 27–28 December 2026 · All times IST

One research question drives this project. When two NSE stocks show similar momentum, can information in their five-minute histories identify the more fragile trade?

The shared project is [jaikaushik-prog/damroo-ai](https://github.com/jaikaushik-prog/damroo-ai). Read [AGENTS.md](AGENTS.md) and [AI_LOG.md](AI_LOG.md) before working. The latest handoff and stage assignments are in [TASKS.md](TASKS.md). The earlier Reclaim prototype represents a different set of factors.

## First 10 minutes

1. Confirm Problem 1 is selected on the event portal. Check the submission requirements and timer. Confirm which Git remote you will use.
2. Use the existing checkout of the project or clone it into a fresh directory. Confirm the remote. Every assistant updates its own AI_LOG.md section and pushes its scoped work at each completed milestone under AGENTS.md.
3. Keep the master raw-data directory outside the repo. For the first pass, prepare a small local folder with just early development history for a few liquid shares and a market proxy. Keep the unseen evaluation interval separate. Record the date boundaries before looking at returns. If you have no physical split yet, start with the schema and synthetic fixtures, then use a local date-only splitter before analysing prices.
4. For simultaneous writers use separate checkouts or worktrees. Use subscription sign-in. No API integration is required. With two simultaneous sessions, keep file ownership separate. Run Git commits and shared environment changes one at a time.
5. Keep the current ChatGPT conversation as the place to resolve research decisions. Use the verified GitHub commits and AI_LOG.md to share progress across sessions.

### Terminal 1 | Codex

Run `codex`. Sign in with ChatGPT. Replace the bracketed path below with the path to the development-only folder. If it is not ready, say “fixtures only”.

> Read AGENTS.md, RESEARCH.md and TASKS.md. Execute C1 only. My development-only input is [local path or fixtures only]. Keep the raw data private. Report the audit summary, evidence, unresolved assumptions and the one command I can run to reproduce the check. Stop before fitting models.

### Terminal 2 | Claude Code

Run `claude --permission-mode plan` and sign in using the Claude subscription. Use `/login` to change accounts if necessary. Check that you are using subscription access if a developer API key was previously configured. Plan mode helps review changes first. It does not isolate your filesystem.

> Read CLAUDE.md, RESEARCH.md and TASKS.md. Execute A1 only. Use text review only, no shell commands, file edits or data access. Work independently of Codex. Give me the three most serious ways this system could look profitable by accident and a small falsification test for each.

### This ChatGPT conversation | research checkpoint

> Here are the C1 audit summary and A1 critique. Resolve disagreements on evidence. Write one agreed research protocol with exact factor formulas, cutoffs, event windows, eligibility, timing, costs, exits and risk limits. Separate choices I need to make from implementation details. Call out anything our data cannot measure. Return the next Codex and Claude tasks.

Read the latest pushed summaries and share only missing, non-sensitive context. Leave the raw bars on your machine. Save the decisions in DECISIONS.md before requesting C2. When disagreement persists, ask for a tiny numerical example that distinguishes the two proposals.

## Time budget

| By | Milestone |
|---|---|
| First hour | C1 and A1. Validate identity, timestamps and available dates. Set the chronology and definitions. |
| 27 Dec, 23:00 | C2 and A2. Reproduce one daily decision and the resulting position, cash, costs and exit. |
| 28 Dec, 01:00 | C3. Full five-factor development run or simple fallback. Commit a working version. |
| 07:00–09:00 | A3 and C4. Fix confirmed issues. Review validation results, then freeze. |
| 09:00–10:00 | Jai runs the frozen evaluation. Save the original results, including failures. |
| 10:00–12:00 | Finish the report, record a short demo, complete the one-page explanation and AI log. |
| 12:00–14:00 | Reproduce from a clean copy, rehearse a live change, verify the remote commit and submit. |

The supplied timeline puts the 20-hour early cutoff at 15:00 IST on 28 Dec. The brief ends the event at 19:00 IST. Use the portal timer if different. Check submission editability before submitting. If time is tight, drop the interface polish, Black–Litterman and extra model variants first.

## Setup references

- [Codex CLI installation and first sign-in](https://developers.openai.com/codex/cli/) · [AGENTS.md](https://developers.openai.com/codex/guides/agents-md/)
- [Claude Code Windows installation](https://code.claude.com/docs/en/quickstart) · [Plan mode](https://code.claude.com/docs/en/permission-modes) · [Subscription sign-in](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan)
- If either CLI is unavailable, the same prompts work in the corresponding coding app. If Claude Code is unavailable, paste RESEARCH.md into Claude chat for the critique and use Codex as the only editor.
