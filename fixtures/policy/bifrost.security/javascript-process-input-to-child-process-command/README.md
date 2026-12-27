# JavaScript process argument to child_process command fixture

Qualifies `bifrost.security.javascript.process-input-to-child-process-command`
for the command-injection part of BrokkAi/bifrost-packs#393. The source is a
`process.argv` keyed read. The sink is the command operand of the
one-argument `child_process.execSync(command)`, which runs it in a shell. It
binds through the released, reviewed models copied into
`.bifrost/semantic-models`:

- `bifrost.node-runtime-values-javascript` 0.1.0 (`process.argv`).
- `bifrost.node-child-process-javascript-declarations` 0.2.0 and
  `bifrost.node-child-process-javascript-summaries` 0.1.0.

All three are in the `packs/v0.14.0` native release, so the rule also works
with only the released packs. The policy is opt-in.

## Cases

- **Positives** (`main.js`): the argument as the whole command (line 8);
  concatenated into a command line (14); inside a template literal (20).
- **Near miss** (`main.js`): a constant command, with the argument only
  compared.
- **Incomplete** (`incomplete/`, its own workspace): `options` calls
  `execSync(command, options)`, and `exec` calls `exec(command)` and uses the
  result. Neither form has a reviewed model, so each run is inconclusive with
  no finding.
- **Uncovered** (`uncovered/`): `execFile` with an argument array is not a
  sink of this rule, so the run is complete with no finding and says that no
  sink bound.
- **Console** (`console/`, its own workspace, #622): the same flows with
  `console.log`, `info`, `debug`, `warn` and `error` calls on the path,
  from 0 to 8 arguments, plus the `bifrost.console-javascript` 0.1.0 model.
  - Positives: lines 10 and 20.
  - Near misses: a value that is only logged, and a `console` parameter
    whose call stays unknown.
  - Without the console model the run is inconclusive, with every
    `console` call unknown.
- **Console, unmodelled** (`console-unmodelled/`): a 9-argument
  `console.log` has no model, so the run stays inconclusive. It still
  reports the flow at line 10.

## Validation

Bifrost `v0.15.3` (`bifrost-v0.15.3-aarch64-apple-darwin`, binary SHA-256
`1e8d45ae76f1b2920aa7a113e8e80083346f6acbed839c3e113058ae36c8acbc`, build
identity `cc7ebd1676e002b657e10304cfd977bc289e25ed`), evaluation date
`2026-11-17`. Each run used `BIFROST_OPEN_PACKS_DISABLE=1`,
`BIFROST_WORKSPACE_SEMANTIC_MODELS=on`, `BIFROST_SEMANTIC_PACK_DOWNLOAD=off`,
`--no-builtin-policies`, `--no-incremental` and a fresh `BIFROST_CACHE_DIR`.

- This directory: `proven_by_summary`, 3 definite findings at `main.js`
  lines 8, 14 and 20.
- The same run with no `.bifrost/semantic-models` and the `packs/v0.14.0`
  native bundle (`bifrost.public.packs-0.14.0-native.tar.gz`, SHA-256
  `f0f9bb7467aa30ee2d6940d6232094b938f030753f48f2307fb19f98b427794a`) as
  `BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`: the same 3 definite findings,
  `proven_by_summary`.
- `incomplete/`: `inconclusive (partial_discovery)`, no finding; each case
  alone is inconclusive too.
- `uncovered/`: `complete`, no finding, "bound no sink endpoint".
- Bifrost 0.16.0, 0.17.0 and 0.17.4 (released `aarch64-apple-darwin`
  binaries, 2026-12-27):
  - this directory is unchanged: `proven_by_summary`, 3 findings.
  - `console/`: `proven_by_summary`, 2 findings (lines 10 and 20).
  - `console/` without `bifrost.console-javascript.json`:
    `inconclusive (partial_discovery)`, the same 2 findings.
  - `console-unmodelled/`: `inconclusive (partial_discovery)`, 1 finding
    (line 10).

## Known limits

- **False clean for a renamed Node core import** (BrokkAi/bifrost-dev#21843):
  `const { execSync: run } = require("child_process")` or its
  `import { … as … }` form does not resolve to the declared member on
  Bifrost 0.16.0 and 0.17.0. The call matches no sink, and the run can be
  `complete` with no finding. Calls through the module object are not
  affected.
- Only `process.argv` is a source.
- `exec`, `execFile`, `spawn` and `spawnSync`, including their
  `shell: true` forms, and `execSync` with options have no reviewed model
  yet. A tainted command whose call result is used leaves the run
  inconclusive. One whose result is unused gives no finding.
