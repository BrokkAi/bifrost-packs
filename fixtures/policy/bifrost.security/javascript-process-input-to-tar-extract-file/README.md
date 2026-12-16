# JavaScript process argument to node-tar extraction fixture

Qualifies `bifrost.security.javascript.process-input-to-tar-extract-file`
(BrokkAi/bifrost-packs#483; CVE-2021-32804, CVE-2026-23745 and the later
node-tar extraction advisories; CWE-22). The source is a `process.argv` keyed
read. The sinks are the `file` property of an inline options object passed to:
- `tar.x` and `tar.extract` on tar 3.0.0 to 7.x, where crafted entries can
  write outside `cwd`;
- `tar.x`, `tar.extract` and `tar.extractSync` on 8.x when the options also
  set `preservePaths: true` (or its alias `P: true`).

The sinks are field sink ports (bifrost-dev#17731), so the policy uses policy
schema 4. They bind through the two tar packs (see
`semantic-packs/npm/tar/README.md`), and only when a lockfile pins tar. The
packs have no summaries, so every finding is `possible` and every run is
`inconclusive (partial_discovery)`. The policy is opt-in.

The rule and the tar packs are public because they serve an open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

Each subdirectory is its own workspace. `package.json` declares
`engines.node` `22.11.0`, which the Node runtime-values model needs.

## Cases

`main.js` is the same in every case.

- **Positives on every release:** line 15 (`preservePaths: true`, a
  destructured `x`, with a file list) and line 28 (`P: true`, a template
  literal path).
- **Positives on 3.0.0 to 7.x only:** line 9 (`tar.x`), line 22 (a path built
  from the argument, through `const { extract: unpack }`), line 40
  (`preservePaths: false`) and line 46 (shorthand `{ file }`).
- **Near misses:** line 34 passes the argument as `cwd`, with a literal archive
  name (not reported on any release); line 40 is not reported on 8.x.
- **Not examined:** line 53 passes options held in a variable. The call binds,
  and the field port marks the run `capability_incomplete` instead of
  reporting it (bifrost-dev#17922).
- `affected-6-1-0` and `affected-7-5-24`: lines 9, 15, 22, 28, 40 and 46.
- `current-8-1-9`: lines 15 and 28, and `sync.js` lines 7 (`tar.extractSync`
  with `preservePaths: true`) and 14 (shorthand `{ file, preservePaths }`).
- `unlocked`: `package.json` names tar but there is no lockfile, so no pack
  activates: 0 findings, inconclusive. That is not a clean result.

## Validation

Released Bifrost 0.16.0 and 0.17.0 (`aarch64-apple-darwin`, binary SHA-256
`30904eebc845f5ab359fa473286d91da785a484ac6e3ef0ae292c01e3dc534b8` and
`c2e03bbe5e1c79e45a8938338d5a54ef2a280f094bb2eb300b237c27b8f987bb`),
evaluation date 2026-12-16, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, `--no-builtin-policies`,
`--no-incremental` and a fresh `BIFROST_CACHE_DIR` for each run. No bundle
carries the tar packs yet, so each workspace was copied with the Node
runtime-values pack and the two tar packs in `.bifrost/semantic-models`, with
no bundle, and `HOME` pointed at an empty directory (Bifrost also loads a
bundle installed in `~/Library/Caches/bifrost`). Both engines gave the results
listed under "Cases". The three locked runs are `inconclusive
(partial_discovery, capability_incomplete)`, the second reason from line 53;
`unlocked` is `inconclusive (partial_discovery)`.

## Known limits

- Options held in a variable, built by a helper or spread from another object
  are not examined (bifrost-dev#17922); they leave the run
  `capability_incomplete`.
- On 8.x, a `preservePaths` value held in a variable is reported as if it were
  `true`; only the literal `false` is excluded.
- An archive piped into `tar.x()` as a stream has no `file` option and is not
  covered, nor are archives that arrive over the network or as an upload.
- Hand-written extractors over `tar-stream`, `yauzl` or `adm-zip`, and the
  entry-level pattern of #483 (entry paths written with `fs`), need parser
  callback sources (bifrost-dev#2446).
- `process.argv[n]` read inline in the call is not resolved as a source.
