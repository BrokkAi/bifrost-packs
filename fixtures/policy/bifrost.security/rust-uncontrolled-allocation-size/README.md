# Rust std::alloc uncontrolled-allocation-size fixture

Qualifies `bifrost.security.rust.uncontrolled-allocation-size` (CWE-770 /
CWE-789), aligned with CodeQL 0.1.46
(`github/codeql@1be292a1e54696ca543b4ad0f9b4537b9687caa7`)
`frameworks/stdlib/alloc.model.yml` standard-library allocation sinks and
`Layout` taint transfers:

- `std::alloc` / `alloc::alloc`: `alloc(layout)` (arg 0), `alloc_zeroed(layout)`
  (arg 0), `realloc(ptr, layout, new_size)` (arg 2).
- `GlobalAlloc` / `System`: `alloc` (arg 0), `alloc_zeroed` (arg 0), `realloc`
  (arg 2).
- `Allocator`: `allocate` (arg 0), `allocate_zeroed` (arg 0), `grow` (arg 2),
  `grow_zeroed` (arg 2).
- `Layout` transfers: `from_size_align`, `from_size_align_unchecked`, `array`,
  `repeat`, `repeat_packed`, `extend`, `extend_packed`, `align_to`,
  `pad_to_align`, and `size`. Beyond CodeQL, the alignment argument of
  `from_size_align`, `from_size_align_unchecked` and `align_to` also reaches
  the returned `Layout`: an untrusted alignment can force a huge padded
  allocation.

Each workspace copies the reviewed standard-library models into
`.bifrost/semantic-models`:

- `bifrost.rust-std-sql-taint` 0.1.0 (`std::env`, `std::io::stdin`, `Stdin::read_line`, `Args::nth`, `Result::unwrap`, `Option::unwrap`).
- `bifrost.rust-std-alloc` 0.1.0 (declares and summarizes `std::alloc` / `alloc::alloc`, `Layout`, `GlobalAlloc`, `System`, and `Allocator`, sharing `type.rust-sql.std` with `bifrost.rust-std-sql-taint`).
- `bifrost.rust-std-transfers` 0.1.0 (#416: `str::parse` and the `Result::unwrap` family), copied unchanged from `semantic-packs/rust-codeql-parity/`.

The policy is opt-in. `bifrost.rust-std-alloc` stays source-only: it is not in
`native-generation.json` (see Known limits).

## Cases

Sources are realistic: `std::env::var("USER_DATA").unwrap()`, borrowed as
`&str`, then `parse::<usize>().unwrap()`. All crates compile with
`rustc 1.99.1 --edition 2021 --crate-type lib`, except `allocator/`, which
needs `nightly-2026-09-29` for `#![feature(allocator_api)]`.

- **`positive/`**: env-derived sizes reach `alloc::realloc` (line 10),
  `alloc::alloc` through `Layout::from_size_align_unchecked` (18),
  `Layout::array` (34), `pad_to_align` (42) and `repeat_packed` (59),
  `alloc::alloc_zeroed` through `Layout::from_size_align` (26) and `align_to`
  (50), `System.alloc` (67), `System.realloc` (74), and a generic
  `GlobalAlloc::alloc_zeroed` (82).
- **`allocator/`**: `Allocator::allocate` (line 13) and `Allocator::grow` (21)
  on `System`; `constant_allocate` (27) is the near-miss.
- **`near-miss/`**: constant layout and size passed to `std::alloc::{alloc, realloc}` with unused environment reads, plus a local `local_lookalike` module defining `alloc` and `realloc` receiving untrusted sizes.
- **`bounded-size/`**: the size is checked against `MAX_ALLOC` before
  `alloc::alloc` (line 14). CodeQL treats the guard as a barrier; this rule
  cannot (Known limits), so a finding here is a known false positive.
- **`incomplete/`**: the size passes through an unmodeled `extern "C"`
  `scale_request` before `alloc::alloc` (line 15). The run must stay
  inconclusive rather than report clean.

## Validation

Released Bifrost 0.15.5 and 0.16.0 (aarch64-apple-darwin), evaluated
2026-12-10 with `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, `--no-builtin-policies`,
`--no-incremental` and a fresh cache, with a released open packs bundle
(which selects `bifrost.rust-stdlib`) or with `BIFROST_OPEN_PACKS_DISABLE=1`.

| Setup | Engine | `positive/` findings | Run |
| --- | --- | --- | --- |
| packs/v0.20.0 | 0.16.0 | 0 | inconclusive: partial discovery |
| packs/v0.20.0 | 0.15.5 | 0 | inconclusive: partial discovery |
| packs/v0.19.0 | 0.16.0 | 0 | inconclusive: partial discovery |
| packs/v0.19.0 | 0.15.5 | 0 | inconclusive: partial discovery |
| open packs disabled | 0.15.5 | 0 | inconclusive: partial discovery |

With packs/v0.20.0 the other fixtures are also inconclusive with no findings
on both engines, except `allocator/` on 0.15.5, which fails with
`endpoint_role_unresolved` (it did with packs/v0.19.0 as well).

The rule does not yet report the realistic positive case on any released
engine. The earlier 0.15.4 result (7 possible findings) used a source that
reached the size without `parse` or `unwrap`. The runs stay inconclusive, so
the empty results are not evidence of a clean program.

## Known limits

- **Blocked: source.** With the shipped stdlib selected, `std::env::var` binds
  to the stdlib's module function, not to `bifrost.rust-std-sql-taint`'s
  record on the pseudo-type `type.rust-sql.std-env`, so the source call stays
  incomplete. #325 (remodel `std.env.var`/`args` as module functions) must
  land first.
- **`Result::unwrap` (resolved).** `bifrost.rust-std-sql-taint` 0.2.1 and
  `bifrost.rust-std-transfers` now share one `Result::unwrap` record (#416),
  so delivering both packs no longer leaves `unwrap` dispatch open on 0.16.0.
  On 0.15.5 method dispatch on `Result` is open anyway.
- **Blocked: `parse` without the stdlib.** `bifrost.rust-std-transfers` binds
  through the stdlib's std aliases, so with open packs disabled `parse` stays
  unresolved.
- **Sinks.** The `std.alloc.*` declarations resolve `alloc::alloc` calls
  ("external std.alloc::alloc", dispatch complete) but keep the call
  incomplete without an applicable summary. Re-declaring them under the
  stdlib's canonical names (`alloc.alloc.alloc`, `core.alloc.layout.Layout`,
  `core.alloc.global.GlobalAlloc`, `core.alloc.Allocator`, `std.alloc.System`)
  left the sink selectors with no bound call (`CalleeUnresolved`) on 0.16.0,
  so the pack keeps its original names and stays source-only until the
  binding works. No native job is added for it.
- **Bounded sizes.** RQL `:sanitizers` match calls, not comparisons, so an
  `if size < MAX` guard cannot be expressed; `bounded-size/` records the
  resulting false positive.
- `GlobalAlloc` / `Allocator` trait-method dispatch on external types is
  declared in the model and policy; it has not been seen to bind on a
  released engine.
