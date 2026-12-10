# Identical conditional branches fixture

Qualifies `bifrost.correctness.identical-conditional-branches` after
BrokkAi/bifrost-packs#496. The rule reports only runs of adjacent equal arms,
one finding per run. It reads `branch_relation.run_start_ordinal`, which the
engine sets only when every adjacent pair between two equal arms is proven
identical. Equal arms with a different arm between them are not reported:
merging them would reorder the conditional. The files come from the
#494 precision probe (`research/default-rule-precision-2026-11/icb-probe`).

## Cases

- **Positives:** `positive.py:5` (two adjacent equal arms), `:16` (a
  redundant `elif` equal to the `else`), `:23` (a run of three equal arms,
  reported once); `positive.js:4` and `:16`; `positive.go:6`.
- **Near misses:** `near_miss.py`, `near_miss.js` and `near_miss.go` hold
  ladders whose equal arms are separated by a different arm, such as the
  `discard("source")` / `discard("binary")` ladder in the issue, and guard
  chains whose equal results are not adjacent.

## Validation

Released Bifrost 0.16.0 (`aarch64-apple-darwin`, archive SHA-256 checked,
build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`), 2026-12-10, with
a fresh cache, `--no-builtin-policies` and `--no-incremental`. No semantic
models are needed.

- This rule: `complete`, no diagnostics, 6 definite findings, exactly the
  positives above. The near misses give none.
- The rule before #496, on the same engine and files: 15 findings. It also
  reports the 7 separated pairs in the near-miss files, and it reports the
  run of three as three pairs (`positive.py:23` once and `:25` twice).

Released Bifrost 0.15.5 refuses the policy (`policy-validation-failed`:
`unknown row field "run_start_ordinal"`) and the invocation exits 2. The
field has no engine capability, so the requirement is stated in the release
notes: rules releases that carry this change require Bifrost 0.16.0.

## Known limits

- An open or unproven pair inside a run ends the run, so a run with one
  unproven pair is reported as two shorter runs or not at all.
- Certainty stays `definite` (bifrost-dev#17697 also tracks a `possible`
  certainty for this review finding).
