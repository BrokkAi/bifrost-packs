# Rust std::fs path-injection fixture

Qualifies `bifrost.security.rust.path-injection` (CWE-22 / CWE-23 / CWE-36 /
CWE-73 / CWE-99), aligned with all 24 standard-library `path-injection` sinks
in CodeQL 0.1.46 (`github/codeql@1be292a1e54696ca543b4ad0f9b4537b9687caa7`)
`frameworks/stdlib/fs.model.yml`:

- 17 `std::fs` free functions (`copy`, `create_dir`, `create_dir_all`,
  `hard_link`, `metadata`, `read`, `read_dir`, `read_link`, `read_to_string`,
  `remove_dir`, `remove_dir_all`, `remove_file`, `rename`, `set_permissions`,
  `soft_link`, `symlink_metadata`, `write`; both arguments 0 and 1 for `copy`,
  `hard_link`, `rename`, and `soft_link`).
- 5 `std::fs::File` constructors (`create`, `create_buffered`, `create_new`,
  `open`, `open_buffered`).
- `std::fs::OpenOptions::open` and `std::fs::DirBuilder::create`.

Each workspace copies the reviewed standard-library models into
`.bifrost/semantic-models`:

- `bifrost.rust-std-sql-taint` 0.2.0 (`std::env`, `std::io::stdin`, `Stdin::read_line`, `Args::nth`, `Result::unwrap`, `Option::unwrap`).
- `bifrost.rust-std-fs` 0.1.0 (declares and summarizes all 24 sinks plus `OpenOptions` and `DirBuilder` builder methods, and the `std::path::Path::{new, join, with_file_name, to_path_buf}` taint summaries from the same `fs.model.yml`).

Both are native jobs (`rust-std-sql-taint`, `rust-std-fs`). The policy is
opt-in.

## Cases

- **`positive/`** (`src/lib.rs`): `std::env::var` values flowing into all stable `std::fs` free-function sinks (including both source and destination arguments of `copy`, `rename`, and `hard_link`), `File::{open, create, create_new}`, `OpenOptions::open`, and `DirBuilder::create` (23 definite findings at lines 12, 18, 24, 30, 36, 42, 48, 54, 60, 66, 72, 78, 84, 90, 96, 102, 108, 114, 120, 126, 132, 138, and 144). (`File::{create_buffered, open_buffered}` are unstable nightly APIs; they are declared and selected in the pack and policy but omitted from the stable `rustc` fixture crate.)
- **`near-miss/`** (`src/lib.rs`): constant paths with unused environment reads, tainted data passed only as the contents argument (`arg 1`) of `fs::write`, and a local `local_lookalike` module defining `File::{open, create}` and `read` receiving untrusted environment input.
- **`positive/`** also has three Path flows: `Path::new("/srv").join(&raw)` into `fs::read` (line 150), `Path::new(&raw).to_path_buf()` into `File::open` (line 156) and `Path::new("/srv/a").with_file_name(&raw)` into `fs::remove_file` (line 162).
- **`guards/`** (`src/lib.rs`): CodeQL's two safe shapes. `if p.contains("..") { return Err(..) }` before `fs::read(p)` (line 11), and `base.join(&raw).canonicalize()?` followed by `if !canonical.starts_with(base) { return Err(..) }` before `fs::read` (line 21). CodeQL reports neither.
- **`incomplete/`** (`src/lib.rs`): `std::env::args().nth(1)` into `fs::read` (line 8) and `std::io::stdin().read_line(&mut line)` into `File::open` (line 15). 

## Validation (2026-12-10)

Released macOS arm64 binaries, checksum verified: Bifrost 0.15.5 (build
`5fddba999212cb83f5e44a7df5675bb13de4e83b`) and 0.16.0. Each run used a fresh
`BIFROST_CACHE_DIR`, `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`,
`BIFROST_WORKSPACE_SEMANTIC_MODELS=on`, `--no-builtin-policies` and
`--no-incremental`. "packs/v0.19.0" runs set `BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`
to that bundle; "no rust-stdlib" runs use a bundle the 0.15.5 producer merged
from only the `rust-std-sql-taint`, `rust-std-process` and `rust-std-fs` jobs.
All crates compile with `rustc 1.97.1 --edition 2021 --crate-type lib`.

| Case | 0.15.5, `packs/v0.19.0` | 0.16.0, no rust-stdlib | 0.16.0, `packs/v0.19.0` |
| --- | --- | --- | --- |
| positive | inconclusive (partial_discovery); 23 definite at 12–144 (every 6 lines); possible at 150, 156, 162 | same | inconclusive; 0 findings |
| near-miss | `proven_by_summary`; 0 findings | `proven_by_summary`; 0 findings | not run |
| guards | inconclusive; possible at 11 | inconclusive; possible at 11 | not run |
| incomplete | inconclusive; possible at 15 | inconclusive; definite at 8, possible at 15 | not run |

- The Path lines are possible because the engine reports the
  `env::var(...).unwrap()` composition as crossing an authored model
  (`taint-unproven-path`), as in the command-injection fixture.
- **Native delivery.** With the workspace models removed and a bundle of
  `packs/v0.19.0` plus the three new jobs, 0.15.5 lost lines 120–144: the
  `std.fs.File` locators did not resolve (`qualified-call-locator-zero`). The
  cause was that `bifrost.rust-std-fs` and the released
  `bifrost.rust-std-io-write` declared `type.rust-codeql.std-fs-file`
  differently (io-write adds `implements std.io.Write`). With both as workspace
  models the old declaration reproduces the loss and the aligned declaration
  gives all 26 lines, so the fs pack now declares `std.fs.File` exactly as
  io-write does. `File::{create_buffered, open_buffered}` also have their own
  sink entry, so the unstable locators cannot drop the stable File,
  OpenOptions and DirBuilder sinks. The aligned pack could not be regenerated
  locally (Docker Desktop stopped starting), so CI's native-packs `generate`
  job, and a bundle-only run after it, must confirm native delivery.
- **0.16.0 with `packs/v0.19.0`.** 0.16.0 approves the official
  `bifrost.rust-stdlib` and selects it approximately for an unpinned toolchain.
  With it active the source and sink selectors bind nothing, so the run is
  inconclusive with no findings: the bifrost-dev#10045 / bifrost-packs #325
  interaction AGENTS.md describes. The empty result is not a clean verdict.

## Known limits

- **`contains("..")` guard is declared but not yet proven.** The rule declares
  CodeQL's DotDotCheck (`contains` with a literal `".."`, `"../"` or `"..\\"`,
  false branch) as guard barriers. Released engines leave it undecided
  (`UnresolvedSelectedCall`: the `str::contains` target is unresolved), so the
  `guards/` line 11 flow stays a possible finding.
- **canonicalize then `starts_with` is not modeled.** CodeQL tracks a
  normalized-path state from `Path::canonicalize` and treats
  `Path::starts_with` on it as safe. RQL has no flow-state for that, and the
  pack has no `canonicalize` summary, so taint stops at `canonicalize` and
  `guards/` line 21 reports nothing because the flow is lost, not because it is
  proven safe. Other unmodeled `Path`/`PathBuf` methods (`push`, `parent`,
  `as_path`) also stop taint.
- Covers only standard-library `std::fs` sinks and the reviewed `std::env` /
  `std::io::stdin` sources.
- **`bifrost.rust-stdlib`.** See the 0.16.0 column. The rule stays opt-in
  until it keeps its findings with the standard-library pack active.
