# Rust std::process::Command command-injection fixture

Qualifies `bifrost.security.rust.command-line-injection` (CWE-78 / CWE-88),
aligned with CodeQL 0.1.46 (`github/codeql@1be292a1e54696ca543b4ad0f9b4537b9687caa7`)
`frameworks/stdlib/process.model.yml` standard-library sinks
(`std::process::Command::{new, arg, args}`) and the barriers in
`security/CommandInjectionExtensions.qll`.

Each workspace copies the reviewed standard-library models into
`.bifrost/semantic-models`:

- `bifrost.rust-std-sql-taint` 0.2.0 (`std::env::{var, var_os, args, args_os, vars, vars_os}`, `std::io::stdin`, `Stdin::read_line`, `Args::nth`, `Result::unwrap`, `Option::unwrap`).
- `bifrost.rust-std-process` 0.1.0 (`std::process::Command::{new, arg, args, env, env_clear, env_remove, current_dir, spawn, output, status}`).

Both are also native jobs (`rust-std-sql-taint`, `rust-std-process`), so the
rule can run from the released packs alone. The policy is opt-in.

## Cases

- **`positive/`**: `std::env::var` values flowing directly and through a helper into `Command::new` (lines 11, 17), `Command::arg` (lines 23, 29) and `Command::args` (lines 36, 43), plus `Command::new(&raw)` (line 48) and `.arg(raw)` (line 53) on the owned `String`.
- **`near-miss/`**: constant program and arguments with unused environment reads, plus a local `local_lookalike::Command` type with matching `new`, `arg` and `args` methods receiving untrusted environment input.
- **`allowlist/`**: CodeQL's allowlist guards: `ALLOWED_PROGRAMS.contains(&raw.as_str())` (line 9), `raw == "ls"` (line 17), `raw != "pwd"` with an early return (line 27), and a numeric `raw.len()` argument (line 33). CodeQL reports none of them.
- **`incomplete/`**: `std::env::args().nth(1)` into `Command::new` (line 8) and `std::io::stdin().read_line(&mut line)` into `Command::arg` (line 15).

## Validation (2026-12-10)

Released macOS arm64 binaries, checksum verified: Bifrost 0.15.5 (build
`5fddba999212cb83f5e44a7df5675bb13de4e83b`) and 0.16.0. Each run used a fresh
`BIFROST_CACHE_DIR`, `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`,
`BIFROST_WORKSPACE_SEMANTIC_MODELS=on`, `--no-builtin-policies` and
`--no-incremental`. The `packs/v0.19.0` runs set
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE` to that bundle. The "no rust-stdlib" runs
use a bundle the 0.15.5 producer merged from only the `rust-std-sql-taint`,
`rust-std-process` and `rust-std-fs` jobs. All crates compile with
`rustc 1.97.1 --edition 2021 --crate-type lib`.

| Case | 0.15.5, `packs/v0.19.0` | 0.16.0, no rust-stdlib | 0.16.0, `packs/v0.19.0` |
| --- | --- | --- | --- |
| positive | inconclusive (partial_discovery); definite at 11, 17, 23, 29, 36, 43; possible at 48, 53 | same | inconclusive; 0 findings |
| near-miss | `proven_by_summary`; 0 findings | inconclusive at lines 11, 17; 0 findings | inconclusive; 0 findings |
| allowlist | inconclusive; possible at 9, 17, 27 | same | inconclusive; 0 findings |
| incomplete | inconclusive; possible at 15 | inconclusive; definite at 8, possible at 15 | inconclusive; 0 findings |

- Lines 48 and 53 are possible because the engine reports the
  `env::var(...).unwrap()` composition as crossing an authored model
  (`taint-unproven-path`). The same two lines give the same result with the
  rule before the barriers were added, so the barriers do not cause it.
- The `bifrost.rust-std-process` builder summaries carry each value argument
  into the receiver and the returned builder, so a `Command`'s `Debug` view and
  its output keep the taint other rules follow. 0.16.0 marks the near-miss
  `arg`/`args` calls on a constant builder incomplete ("coverage of reads
  through the written formal is unproven"); 0.15.5 still proves it clean.
- **Native delivery.** With the workspace models removed and a bundle of
  `packs/v0.19.0` plus the two new jobs, 0.15.5 gives the positive case the
  same eight findings. With the deref-summaries toolchain bound
  (`rust =1.100.0-nightly`) on `bifrost.rust-std-process`, 0.15.5 reports the
  pack incompatible on this unpinned workspace and the rule `not_run`
  (`qualified-call-locator-zero`), so the job has no toolchain condition.
- **0.16.0 with `packs/v0.19.0`.** 0.16.0 approves the official
  `bifrost.rust-stdlib` and selects it approximately for an unpinned toolchain.
  With it active, the source and sink selectors bind nothing
  (`empty_selection`, `SemanticAnalysisPartial`) and every case is inconclusive
  with no findings. This is the interaction AGENTS.md describes for
  bifrost-dev#10045 and bifrost-packs #325; the empty result is not a clean
  verdict.

## Known limits

- **Allowlist guards are declared but not yet proven.** The rule declares
  CodeQL's guards as `:guard-barriers`: any `contains` call (argument 0, true
  branch), `==` (true branch) and `!=` (false branch). Released engines leave
  them undecided and keep the finding as possible: `contains` with
  `UnresolvedSelectedCall` (the slice `contains` target is unresolved), and
  `==`/`!=` on `String` with `UnprovenComparisonSemantics` (on `&str` locals,
  `StorageNotExclusive`). CodeQL also accepts any expression nested in the
  `contains` argument; an engine guard needs the exact operand version.
- **Value-type barriers.** The numeric, Boolean and fieldless-enum barriers are
  declared. The numeric allowlist case reports nothing, but its run is
  incomplete at the unresolved `len` and `to_string` calls, so that is not
  evidence that the barrier fired.
- **Sinks.** Only `std::process::Command::{new, arg, args}`. Tokio's
  `tokio::process::Command` and other third-party builders are out of scope;
  CodeQL's pinned standard-library models have no barrier rows to translate.
- **Sources.** Only the reviewed `std::env` and `Stdin::read_line` sources.
- **`bifrost.rust-stdlib`.** See the 0.16.0 column. The rule stays opt-in
  until it keeps its findings with the standard-library pack active.
