# JavaScript process argument to lodash template variable fixture

Qualifies `bifrost.security.javascript.process-input-to-lodash-template-variable`
(BrokkAi/bifrost-packs#465, options case; CVE-2021-23337,
GHSA-35jh-r3h4-6jhm; CWE-94). The source is a `process.argv` keyed read. The
sink is the `variable` property of the options object passed to
`_.template(string, options)` on lodash 4.6.0 to 4.17.20. Those releases
build the compiled function's source as `'function(' + (variable || 'obj') +
') {'` with no check, and 4.17.21 throws on forbidden identifier characters
(fix 3469357c).

The sink is a field sink port, `(field :name "variable" :of (argument :index
1))` (bifrost-dev#17731), so the policy uses policy schema 4. It binds through
the affected lodash packs, `bifrost.npm-lodash-4-6-0-javascript-declarations`
and `bifrost.npm-lodash-4-17-19-javascript-declarations` (see
`semantic-packs/npm/lodash/README.md`), and only when a lockfile pins lodash.
The packs have no summaries, so every finding is `possible` and every run is
`inconclusive (partial_discovery)`. The policy is opt-in.

The rule and the lodash packs are public because they serve an open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

Each subdirectory is its own workspace. `package.json` declares
`engines.node` `22.11.0`, which the Node runtime-values model needs.

## Cases

`main.js` is the same in every case.

- **Positives:** line 9 (the argument is `options.variable`) and line 15 (a
  name built from the argument, on a destructured `template`, with another
  option beside it).
- **Near misses:** line 21 passes the argument as `options.sourceURL` with a
  literal `variable`; line 27 passes it as data to the compiled template.
  Neither is reported.
- **Not reported:** line 34 passes an options object held in a variable. The
  field port examines only an inline object literal (bifrost-dev#17922).
- `affected-4-17-15` (the `-4-6-0` pack) and `affected-4-17-20` (the
  `-4-17-19` pack): lines 9 and 15.
- `fixed-4-17-21`: no affected pack activates and no sink binds: 0 findings,
  inconclusive.
- `unlocked`: `package.json` names lodash but there is no lockfile, so no pack
  activates: 0 findings, inconclusive. That is not a clean result.

## Validation

Released Bifrost 0.16.0 and 0.17.0 (`aarch64-apple-darwin`, binary SHA-256
`30904eebc845f5ab359fa473286d91da785a484ac6e3ef0ae292c01e3dc534b8` and
`c2e03bbe5e1c79e45a8938338d5a54ef2a280f094bb2eb300b237c27b8f987bb`),
evaluation date 2026-12-15, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, `--no-builtin-policies`,
`--no-incremental` and a fresh `BIFROST_CACHE_DIR` for each run. The
`packs/v0.24.0` bundle still carries the 0.1.0 unprefixed lodash pack
(`>=4.17.19, <5.0.0`), which overlaps the new `-4-17-19` pack, so these runs
used no bundle. Each workspace was copied with the Node runtime-values and fs
packs and the three lodash packs from this commit in `.bifrost/semantic-models`,
and `HOME` pointed at an empty directory, because Bifrost also loads a bundle
installed in `~/Library/Caches/bifrost`. Both engines gave the same results,
listed under "Cases".

With the 0.1.0 unprefixed pack active beside the new pack, `affected-4-17-20`
gives 0 findings, inconclusive: two active packs declare the same members, so
the call binds to neither. That clears once the next packs release narrows the
unprefixed pack.

## Known limits

- Options held in a variable, built by a helper or spread from another object
  are not examined (bifrost-dev#17922).
- `options.imports` keys (CVE-2026-4800, up to 4.17.23) are object keys, not a
  property value, and no sink port names them.
- `_.templateSettings.variable`, `lodash-es`, `lodash/fp` and per-method
  packages (`lodash.template`, `lodash/template`) are not modeled.
- `process.argv[n]` read inline in the call is not resolved as a source.
