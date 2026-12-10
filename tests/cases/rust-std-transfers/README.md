# Rust standard-library transfer summary fixtures

These reproduction inputs live under `tests/cases/rust-std-transfers` so source
archives retain both Cargo projects and their Rust sources. They are archive
metadata, separate from the locked production content and native recipe.

- `parse-ok-positive`: sends a sensitive input through `<core::str>::parse`
  into the `Result::Ok(0)` payload (`?`, `Result::unwrap`, `Result::unwrap_or`,
  `Result::unwrap_or_default`, `if let Ok`), the `Result::unwrap_or` fallback
  argument (`unwrap_or_fallback_arg_flows`), and `<std::fs::Metadata>::is_dir`.
- `err-payload-limit`: only the `Err` payload is sensitive and `unwrap_or(0)`
  discards it. CodeQL reports nothing; this pack reports it (see the gaps).
- `parse-err-near-miss`: reads only the `Result::Err` side of
  `<core::str>::parse` (via `unwrap_err` and `if let Err`), which must not be
  tainted because the `str::parse` transfer targets `Result::Ok(0)` only.

Both crates compile with `rustc --edition 2021 --crate-type lib`.

Per-entry source locators and upstream CodeQL `1be292a1e54696ca543b4ad0f9b4537b9687caa7`
model rows (`rust/ql/lib/codeql/rust/frameworks/stdlib/core.model.yml:131`,
`rust/ql/lib/codeql/rust/frameworks/stdlib/fs.model.yml:84`, and
`rust/ql/lib/ext/generated/modelgenerator/rust.model.yml:4169,4172-4174`, MIT)
are recorded in [`bifrost.rust-std-transfers.json`](../../../semantic-packs/rust-codeql-parity/bifrost.rust-std-transfers.json).

## Probe

No released rule reads these summaries yet, so
[`std-transfers-probe.rqlp`](std-transfers-probe.rqlp) is a test policy: a
parameter whose name contains `password` or `secret` is the source, and the
first argument of a local `sink_*` function is the sink. Copy each crate to a
scratch directory, install the probe as `.bifrost/policies/probe.rqlp`, enable
the stdlib with `.bifrost/packs.json`:

```json
{"schema_version": 1, "ecosystems": ["cargo"], "enable": ["bifrost.rust-stdlib"]}
```

and run with a fresh cache and the open-pack bundle under test:

```sh
BIFROST_CACHE_DIR=<fresh> BIFROST_SEMANTIC_PACK_DOWNLOAD=off \
BIFROST_WORKSPACE_SEMANTIC_MODELS=on \
BIFROST_OPEN_SEMANTIC_PACK_BUNDLE=<bundle>/bifrost-semantic-packs \
bifrost --root . --no-builtin-policies --no-incremental --format json \
  --output r.json --policy-file .bifrost/policies/probe.rqlp
```

## Results (2026-12-10)

The open-pack bundle is the published `packs/v0.19.0` (`bifrost.rust-stdlib`
nightly-2026-08-24, schema 45), with `bifrost.rust-stdlib` enabled. The model
is installed byte for byte as `.bifrost/semantic-models/bifrost.rust-std-transfers.json`
with `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`. For an earlier draft that
targeted the stdlib locators, the pinned 0.15.5 producer generated the job and
merged it into that bundle, and the bundle and the workspace copy gave the
same results; the final job's bundle is left to the native-packs workflow. The project toolchain is unpinned, so the stdlib is selected
approximately.

| Case | Engine | Findings | Run completion |
| --- | --- | --- | --- |
| `parse-ok-positive` | 0.16.0 | 5, all definite/complete: `unwrap`, `unwrap_or` (Ok payload and fallback), `unwrap_or_default`, `is_dir` | inconclusive: partial discovery |
| `parse-ok-positive` | 0.15.5 | 1, definite/complete: `is_dir` | inconclusive: partial discovery |
| `parse-err-near-miss` | 0.16.0 | 0 | inconclusive: partial discovery |
| `parse-err-near-miss` | 0.15.5 | 0 | inconclusive: partial discovery |
| `err-payload-limit` | 0.16.0 | 1, definite/complete (the over-report described below) | proven by summary |
| `err-payload-limit` | 0.15.5 | 0 (`unwrap_or` does not bind) | inconclusive: partial discovery |

Without the pack (0.15.5), or with the stdlib-locator draft (both engines),
the positive case has no findings, and `parse`, `is_dir` and the unwrap
family are reported as external calls that need a summary.

Remaining gaps, all engine-side:

- `?` (`parse_try_ok_flows`): the `Ok(())` constructor and the `?` desugaring
  stay unresolved, so that witness is not reported.
- `if let Ok(value)` (`parse_if_let_ok_flows`): pattern destructuring is
  `unsupported (values)` on both engines.
- 0.15.5 leaves method dispatch on `Result` open ("may use a trait
  implementation after autoderef"), so no unwrap-family summary applies there.
- The near-miss stays inconclusive because `unwrap_err` is not modeled.
- An external summary whose input reads `Result::Ok(0)` is held partial
  ("retains unknown effects of selected partial summary", bifrost-dev#20699),
  so the unwrap family reads the whole receiver. A `parse` result stays
  precise, because `parse` writes only `Ok(0)`, but a `Result` built with a
  sensitive `Err` payload over-reports (`err-payload-limit`).
- Only `is_dir` claims an unchanged heap and no concurrency effects. `parse`,
  `unwrap_or_default` and `unwrap_or` can run user `FromStr`, `Default` and
  `Drop` code, so they claim neither; the results are the same either way.
- Summaries that target the generated stdlib's own locators
  (`core.json` `core.result.Result.unwrap#member.…`) load but are never applied
  to these calls, on either engine. The pack therefore declares the std alias
  paths itself; see `docs/generation.md`.
- `parse` writes only `Ok(0)`, as CodeQL's row does. That is right for the
  standard `FromStr` implementations, whose errors do not carry the input, but
  a user `FromStr` that returns the input in its `Err` is reported clean
  (#667).
