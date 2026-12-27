# Rust unused value

CodeQL query: rust/ql/src/queries/unusedentities/UnusedValue.ql
CodeQL commit: ae741615f3e178ce61289a651790dc67fcc18e19
Stable policy ID: bifrost.rust-codeql-quality.unused-value
Engine: needs the `name` field on `dead-write` assignment relations. Checked on the released Bifrost 0.16.0
(`policy-authoring.json`) and 0.17.4, with the same result on both.

Expected: four definite findings in crate/src/lib.rs: 7:5 (value replaced before any read), 15:5 and 16:5
(compound write replaced, then a final write never read) and 56:5 (`let result_ = compute();`).

Near misses that report nothing:
- values read between writes (`read_between_writes`);
- a value read on one branch before the other branch replaces it (`read_on_some_path`);
- locals whose name starts with `_`: `_scratch`, the lock guard `_guard`, and `_slot`, which is written twice.
  CodeQL leaves these out as `DiscardVariable`.

Completion: `inconclusive` (`capability_incomplete`, `formal_parameter_write_unenumerated`). The engine adds this
reason to every procedure that has a parameter, even one that is never written (BrokkAi/bifrost-dev#13020). A
crate with no parameters completes. The filter does not cause it: the run is inconclusive with and without it. An
empty result from such a run is not evidence of a clean crate.
