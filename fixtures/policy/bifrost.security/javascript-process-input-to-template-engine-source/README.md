# JavaScript process argument to Handlebars or ejs template source fixture

Qualifies `bifrost.security.javascript.process-input-to-template-engine-source`
(BrokkAi/bifrost-packs#470; CVE-2021-23369, CVE-2019-20920, CVE-2026-33937,
CVE-2026-106445, CVE-2026-106446; CWE-94). The source is a `process.argv`
keyed read. The sinks are the template text of `ejs.compile` and `ejs.render`
on any release, and of `Handlebars.compile` and `Handlebars.precompile` before
4.7.10, the first release with no known sandbox escape. They bind through the
source-only `bifrost.npm-handlebars-3-0-2-javascript-declarations` and
`bifrost.npm-ejs-javascript-declarations` packs; the
`bifrost.npm-handlebars-javascript-declarations` pack binds handlebars 4.7.10
and later, which the rule does not report (see
`semantic-packs/npm/handlebars/README.md`), copied into each workspace's
`.bifrost/semantic-models`, and only when a lockfile pins the package. The
packs have no summaries, so every finding is `possible` and every run is
`inconclusive (partial_discovery)`. The policy is opt-in.

The rule and the three packs are public because they serve an open benchmark
(owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

Each subdirectory is its own workspace. `package.json` declares
`engines.node` `22.11.0`, which the Node runtime-values model needs.

## Cases

- `handlebars-4-7-8`
  - **Positives:** `main.js` line 10 (the argument), 16 (a string built from
    it, with options), 22 (`precompile`) and 28 (a destructured `compile`, with
    a template literal); `esm.mjs` line 8 (default import).
  - **Near misses:** line 34 passes the argument as data to a fixed template;
    line 39 compiles a fixed file; line 45 lets the argument choose one of two
    literal templates.
  - **Not reported:** line 51, `Handlebars.create().compile(text)`: an
    environment from `create()` is not modeled.
- `handlebars-4-7-10` (fixed range)
  - **Near misses:** `main.js` lines 10, 15 and 20 make the same `compile`,
    `precompile` and destructured calls as the affected case. The fixed pack
    binds them, and the rule does not report them.
- `ejs-3-1-10`
  - **Positives:** `main.js` line 10 (`render(text)`), 16 (with data), 22
    (with data and options), 28 (`compile` of a built string, with options)
    and 34 (a destructured `render`, with a template literal).
  - **Near misses:** line 40 passes the argument as data; line 46 renders a
    fixed file with `renderFile`.
- `ejs-7-0-2` (ESM, default import)
  - **Positives:** `esm.mjs` line 8 (`render`) and 14 (`compile`).
  - **Near miss:** line 20 passes the argument as data.
- `unlocked`: both packages are declared but there is no lockfile, so neither
  pack activates and nothing binds: 0 findings, inconclusive. That is not a
  clean result.

## Validation

Released Bifrost 0.16.0 and 0.17.0 (`aarch64-apple-darwin`, binary SHA-256
`30904eebc845f5ab359fa473286d91da785a484ac6e3ef0ae292c01e3dc534b8` and
`c2e03bbe5e1c79e45a8938338d5a54ef2a280f094bb2eb300b237c27b8f987bb`),
evaluation date 2026-12-15, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, `--no-builtin-policies`,
`--no-incremental` and a fresh `BIFROST_CACHE_DIR` for each run.
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE` names the `packs/v0.23.0` bundle, which
supplies the Node runtime-values and fs packs. Both engines gave the same
results.

- `handlebars-4-7-8`: 5 possible findings (`esm.mjs` 8; `main.js` 10, 16, 22,
  28), sink `handlebars-template-source-affected`.
- `handlebars-4-7-10`: 0 findings. The run shows the fixed pack activated
  (`>=4.7.10, <5.0.0`) and the affected one did not.
- `ejs-3-1-10`: 5 possible findings (`main.js` 10, 16, 22, 28, 34), sink
  `ejs-template-source`.
- `ejs-7-0-2`: 2 possible findings (`esm.mjs` 8, 14).
- `unlocked`: 0 findings.

## Known limits

- `process.argv[n]` read inline in any argument of the call is not resolved
  as a source; the positives assign it to a variable first.
- A template read from a file the argument names is not reported: the fs
  summaries carry no taint from a path to the file's content.
- `Handlebars.create()` environments, `registerPartial`, `ejs.renderFile` and
  Express view rendering are not sinks.
- The rule declares JavaScript only; TypeScript callers are not analyzed.
