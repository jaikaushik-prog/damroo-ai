# Copy-paste task queue

Use one stage per prompt. For example, “Read the agreed decisions and execute C2 only. Give me the handoff.” No agent runs the final test while doing research.

## Shared handoff

For each assignment follow [AGENTS.md](AGENTS.md). Update your own section of [AI_LOG.md](AI_LOG.md), test, push and verify the commit before handing off. Report read-only findings in chat when a task explicitly prohibits edits. Pull the latest authorised changes before relying on an older local copy.

### Current build checkpoint · 27 Dec 2026 IST

The data audits through [C1C](outputs/C1C.md) are in the repository. The replay in [demo/fortitude_replay](demo/fortitude_replay/README.md) uses fictional examples. The next engineering milestone is a synthetic simulator. Scope and release remain with Jai. Earlier prompts below are a roadmap.

- **Codex 1 · C2A.** On assignment, use predetermined signals and synthetic prints only. Build the stateful cash and positions ledger, precommitted size and limits, earliest next-session execution, costs per fill, explicit blocked exits, gap stops, unresolved marks and an 8% closing halt. Test future-data mutation. No market data or model fitting. Expose one reproducible CLI and a JSON trace. See the [replay interface](demo/fortitude_replay/README.md) and [independent examples](review_tests/A2B-ledger.md). A separate display trace may isolate a single trade. The portfolio ledger remains authoritative.
- **Codex 2 · R1B.** Finish the assigned availability comparison. Preserve the 60/60 reference, report the 58/60 and 54/60 alternatives and the intersection with provisional market support. Leave model, event and performance work for a separate decision. Follow the active task's data and write restrictions.
- **Claude Code · independent checks.** A2B supplied written cases. Once an implementation interface is assigned for testing, turn the six examples into executable checks under review_tests/. Include the exact halt boundary and mutation of future bar fields. Do not write a second engine.
- **ChatGPT · integration.** Compare verified remote commits and logged evidence before choosing the next milestone. Separate work proposed in chat from code that has actually landed. Keep the synthetic replay separate from any historical claims.

## Round 1 | Work independently

### C1 · Codex builds a data audit

Implement the smallest local diagnostic for development files only. Infer CSV or workbook format from the supplied example. Derive a ticker from each file name where appropriate. Detect timestamp convention and time zone from explicit evidence or flag ambiguity. Show aggregate coverage, duplicates, partial sessions, zero-volume observations, unusual price jumps, benchmark alignment and any plausible symbol-history problems. Do not silently fill missing stock returns. If no data is available, build tiny clearly marked fixtures covering both timestamp conventions and leave the historical assessment pending. Provide an aggregate text handoff. No strategy optimisation.

### A1 · Claude challenges the hypothesis

Before seeing implementation, identify the three biggest validity threats. Establish what the proposed factor would do in two numerical cases. Cover a stale stock whose delayed loss erases apparent resilience and a market excursion still open at the closing bell. Challenge whether F3 and F4 capture different information. Specify a lower-complexity baseline, evidence that would falsify the central claim, and the precise tests that would detect the biggest risks. Text review only.

### Jai and ChatGPT · Set the rules

Paste the two summaries into the research chat. Decide the candidate universe, calendar, inputs, monitoring limits and exact tests. Save the agreed definitions in DECISIONS.md. Any later change gets a reason and date. Use real research history in AI_LOG.md.

## Round 2 | Get one trade correct

### C2 · Codex builds the basic simulator

Implement the smallest complete pipeline using the agreed definitions. After explicit historical release, make an ordinary momentum baseline work end to end. C2A uses synthetic inputs only. Build the public interface for scoring, next-session execution, stateful cash, quantities, fees, cancellations, stops, gap exits, drawdown halt, end-of-sample handling and net reporting. Verify one known trade by hand. Add tests for future-data mutation, both sides of costs and cash reconciliation. Publish the exact CLI, data types and a tiny synthetic trace in a stable format before asking another agent to consume it. Do not create a frontend yet.

### A2 · Claude writes independent checks after Jai assigns edit access

Exit plan mode only for explicitly assigned work. Use the public interface and agreed rules. Create black-box fixtures in review_tests/ only. Append the AI log as described above. Predict expected fills and fees independently before running. For a test with ten shares bought at 100 and sold at 110 at 10 basis points on each side, net profit must be 97.90 in the same currency before any other charges. Also test a stop gapped through, Friday close to next tradable open, an unfinished round trip, tied rankings, stale bars and a date with no eligible stocks. Do not edit the engine. Return minimal failing examples. If the interface is pending, write plain-language test cases first.

## Round 3 | Test the research

### C3 · Codex adds the five factors and sizing

Use the approved research protocol. Implement past-only factors separately, a basic market regime rule and historical-volatility sizing first. Verify dates around event completion. Introduce the filtered HMM and HAR-RV one at a time with simple baselines retained. Reversing or changing future observations must leave existing scores and model estimates unchanged. Run the five-factor strategy and all predefined comparisons on development or validation only. Return a compact comparison table with dates, costs, turnover, exposure, trades, net returns, drawdown and risk breaches. Report honestly if model complexity adds no value.

### A3 · Claude reviews a fixed snapshot

Review a single identified code revision and its development summaries. Check feature timestamps, normalisers, beta estimation, stock eligibility, event overlap, next-open sizing, stale bars, HMM state labels and filtering, HAR forecast alignment, overnight risk, baseline fairness, monthly targets and any double counting. Trace one win, one loss and one rejection. Return at most five high-impact findings with evidence and rank them by likely effect. Do not edit production code.

### C4 · Codex resolves evidence and freezes

For each disputed result, reproduce the smallest failing test or explain why it is correct. Make focused repairs. Rerun affected development comparisons. Show before and after plus the first changed fill. Produce a reproducible run command, dependency versions, data identification, experiment configuration, tests and a frozen output specification. Do not run the unseen interval. Jai reviews and commits the freeze.

### Optional · Claude prepares the demo after the output format stabilises

Work only in demo/. Read exported results. Build one local, offline replay of two similarly ranked momentum candidates, reveal the five factors, explain a buy and a rejection, then reveal outcomes. Include one losing trade. Clearly separate synthetic demonstrations from historical results. Read all numbers from the exports. Keep the dashboard out of the strategy code. If time is short, use the existing report and record it instead.

## Round 4 | Final and submission

Jai runs the frozen evaluation once, retaining the command, commit and results. Do not tune against it. Disclose any technical rerun and whether its findings are exploratory. Keep private datasets out of the remote repository.

> ChatGPT, use the attached aggregate final tables, log and brief. Grade only supported claims against 25/25/20/15/15. Identify the biggest threat to the conclusion. Write a 90-second demo and one-page design/limits/AI note. Explain an adverse outcome. Then run a mock finalist interview, one question at a time, including a small code change on a demo copy.

Jai checks a fresh checkout, access to demo and report, the remote commit hash, portal submission and confirmation. Rehearse increasing transaction costs and explain why the trade count may also change.
