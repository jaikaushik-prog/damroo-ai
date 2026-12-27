## P03 revision 1.1 · Event and market-gate conventions

This section resolves AS1–AS6 for the Fortitude research specification. It changes the F3-07 expectation in the original A3A fixtures. It leaves the R2 counting rule intact. Record adoption in the change log with the actual IST timestamp. This specification grants no data access, historical strategy run, model fit or evaluation release.

### AS1 · F5 simple rule

Use the 126 scheduled regular sessions strictly before the decision day. Keep valid daily market realised variance (RV) from complete 75-interval reference grids. Require at least 100 valid values. Never extend the window across a gap to find replacements.

Sort the n valid values in ascending order. At zero-based index h = 0.8 × (n − 1), linearly interpolate between the adjacent values. At an integer index use that value. With 100 observations, use 80% of the 80th sorted value and 20% of the 81st. Block new entries under the simple rule only if today's RV is strictly above this threshold AND today's breadth is strictly below 40%. Equality at either boundary fails the block condition.

With insufficient history the simple rule is unavailable. If it is needed and unavailable, abstain on that arm. Missing current market evidence blocks new risk across all matched arms. Log these separately from a discretionary veto. Preserve existing exit obligations.

### AS2 · HMM variance check

For every state and every standardised observation component, require finite fitted emission variance ≥ 0.000001 before any reporting or clipping. Reject an invalid fit for that seed. Do not make a collapsed fit eligible by rounding or raising its variance to the floor. Equality passes this check only. This is a numerical safeguard in variance units, separate from the log-RV input safeguard.

Retain P03's monthly train-only scaling, 252 valid observations in up to 504 prior live steps, seeds 11, 23 and 47, convergence and state separation checks. Select the highest training likelihood among acceptable fits. If none qualifies, use the simple rule for that month where supported. Otherwise abstain and log why. Report HMM, fallback and unavailable counts separately.

### AS3 · First F3 shock with missing evidence

Use the common market clock. After the 126-regular-session calibration window, scan the 23 eligible 15-minute starts in order. The historical cutoff Q05 uses at least 100 valid observations for the same slot among the previous 126 regular sessions.

1. If the current slot's market move is missing, stop as ambiguous.
2. If its observed log return m > −0.0020, continue even when Q05 is unavailable. It cannot satisfy the absolute decline requirement.
3. If m ≤ −0.0020 and Q05 is unavailable, stop as ambiguous. This includes equality.
4. Otherwise take the first m ≤ min(−0.0020, Q05). If the test fails, continue.

Require the full six-interval market follow-up. Missing follow-up invalidates that event. A missing stock path invalidates only that stock's participation. Never replace the first shock with a later shock. Keep ambiguous, missing follow-up and verified no-shock cases distinct.

In A3A F3-07, an earlier observed −0.0010 with 99 valid historical values permits the known qualifying slot 3. With the same history, −0.0020 and −0.0030 remain ambiguous. A missing earlier move remains ambiguous. Add independent regression cases for each.

### AS4 · HMM stress episodes

Use training-window filtered stress probability p for episode identification. An observed day with p > 0.50 is stressed. An observed day with p ≤ 0.50 is calm. A missing observation breaks a consecutive stress run and supplies no calm evidence. Time still advances in the HMM.

A qualifying run requires at least three consecutive observed stressed live sessions. Count the first qualifying run as one episode. Start another only after at least five observed calm days since the end of the previous qualifying run. Otherwise merge the runs and restart the separation count from the end of the latest qualifying run. The five calm days need not be consecutive. Never join short runs across a gap to meet the three-day minimum. For example, two observed calm days, a gap, and three more observed calm days provide five calm observations. Require at least three distinct episodes, together with the other P03 fit checks.

The entry rule uses next-step stress probability q, separate from p. Block at q ≥ 0.60. Both exact-equality examples in A3A F5-06 must block. Test above, below and at the boundary. For a reproducible comparison, use the round-trip decimal representations of the filtered stress probability and the two stress transition probabilities. Compute the calm complement and the final two-term forecast exactly from those representations, then compare with 3/5. Do not round to a display percentage.

### AS5 · F4 missing paths

Track the latest common running high. Freeze it at the first decline of at least 40 log basis points. Complete the event at the first subsequent same-session close within 5 log basis points of the anchor or higher. Retain overshoot.

- A missing common interval before establishing the trigger makes the first search unavailable.
- A gap after the trigger and before a verified first recovery makes the trip unusable. If no later recovery is observed, completion is unknown. If recovery is subsequently observable, its first time is unknown. Either case excludes the trip from the median. Both map to R2's aggregate gap-after-trigger category.
- A complete path to the close without recovery is verified incomplete. A gap after an already verified recovery does not undo that event. Independent stock-day quality rules still apply.
- A stock-only gap in its required path excludes that name from the event. Preserve the common market event and other valid names.

Never fill gaps, score unavailable or incomplete trips as zero, substitute a later excursion or carry recovery overnight.

### AS6 · F4 time indexing

For a regular session, level 0 is the 09:15 IST open. Levels 1–75 are completed five-minute closes from 09:20 to 15:30 IST. The source's 15:25 start-labelled bar is knowable at 15:30. The 76 levels define 75 returns. Preserve missing slots in place. Reset at each session open.

A3A's short `log_levels` arrays represent complete miniature synthetic sessions unless `rest_of_day` or an explicit missing marker specifies otherwise. Never interpret a truncated real feed as a confirmed close. A completed event needs an intact path only through its first recovery, subject to separate eligibility rules.

### Evidence and scope

[P03 §§5–7](https://github.com/jaikaushik-prog/damroo-ai/blob/003f6646dfe679fc065e1a2dbae8243a86a5519d/Fortitude-P03-Five-Factor-Protocol.md) · [Independent review](https://github.com/jaikaushik-prog/damroo-ai/blob/85accb462b44e46e9e898fbf80d2d33d7f3ecc82/Fortitude-P03-Review.md) · [Original A3A](https://github.com/jaikaushik-prog/damroo-ai/blob/3ec729576df330cf3ba4b127da0a4a513e4e7a84/review_tests/A3A-acceptance.md) · [R2](https://github.com/jaikaushik-prog/damroo-ai/blob/6ebc1288581d7ac458362267cf6976cd079a3ea0/Fortitude-R2.md)

R2 used a provisional unranked reference. One first-shock search differed from original AS3. R2 does not establish predictive performance. Keep the 126-session event lookback, 12 F3 and eight F4 observations on the same ≥60 names. Retain 60/60 as the daily reference, 58/60 as the sensitivity and 54/60 as a diagnostic. Neither an HMM comparison nor a broader data release follows from these decisions.

