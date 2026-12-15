# JavaScript process argument to axios or undici request URL fixture

Qualifies `bifrost.security.javascript.process-input-to-axios-undici-url`
(BrokkAi/bifrost-packs#478; CVE-2025-27152, CVE-2024-39338, CVE-2022-35949;
CWE-918), the version-independent part. The source is a `process.argv` keyed
read. The sinks are the URL argument of the axios request methods and of
undici `request`, `stream`, `pipeline` and `fetch`, by the member a call
resolves to, so destructured calls and import aliases bind too. They bind through the
source-only `bifrost.npm-axios-0-19-0-javascript-declarations`,
`bifrost.npm-axios-javascript-declarations` and
`bifrost.npm-undici-javascript-declarations` packs (see
`semantic-packs/npm/axios/README.md` and `semantic-packs/npm/undici/README.md`),
copied into each workspace's `.bifrost/semantic-models`, and only when a
lockfile pins the package. The packs have no summaries, so every finding is
`possible` and every run is `inconclusive (partial_discovery)`. The policy is
opt-in.

The rule and the three packs are public because they serve an open benchmark
(owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

Each subdirectory is its own workspace. `package.json` declares
`engines.node` `22.11.0`, which the Node runtime-values model needs.

## Cases

- `axios-1-7-9`
  - **Positives:** `main.js` line 9 (`get`, the whole URL), 15 (`head` with a
    template-literal host and a config), 21 (`post` with a body and a config),
    27 (`postForm`), 34 (`delete` of a path under a fixed origin, reported
    as in the fetch rule), 58 (`request` with a URL string) and 64 (a
    destructured `get`); `esm.mjs` line 7 (`options`, default import).
  - **Near misses:** line 40 sends the argument only as the body; line 46 only
    as a query parameter in the config; line 52 lets it choose one of two
    fixed URLs; line 71 passes `request` a config object with a fixed `url`
    and the argument as `data`.
- `axios-0-26-1` (the range before 0.27.0)
  - **Positives:** `main.js` line 8 (`get` with a config) and 14 (`patch`).
  - **Not reported:** line 20, `postForm`, which releases before 0.27.0 don't
    have.
- `undici-6-21-0`
  - **Positives:** `main.js` line 10 (`undici.request`), 16 (a destructured
    `request` with options), 22 (a destructured `fetch` of a built URL), 28
    (`stream` with options and a factory), 40 (`request` imported as `send`),
    46 (`stream(url, factory)`) and 52 (`pipeline(url, handler)`); `esm.mjs`
    line 7 (a named import).
  - **Near miss:** line 34 sends the argument only as a query value.
- `direct-call` (known misses, bifrost-dev#14203): `axios(target)` binds to no
  model (line 8), and because the file calls `axios(...)`, its `axios.get(target)` at
  line 15 doesn't bind either; `axios.create({ baseURL }).get(path)` at line 23
  is the CVE-2025-27152 form and binds to no model. 0 findings, inconclusive.
- `unlocked`: both packages are declared but there is no lockfile, so no pack
  activates and nothing binds: 0 findings, inconclusive. That is not a clean
  result.

## Validation

Released Bifrost 0.16.0 (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`,
archive SHA-256
`2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`, build
identity `e9c1103f2e2af93cd645de4d832b74bd80131016`) and 0.17.0
(`bifrost-v0.17.0-aarch64-apple-darwin.tar.gz`, archive SHA-256
`ff8f470554836518ba0409448d637df3d30587c5704cad30ba7ec1e99eca89b1`),
evaluation date 2026-12-15, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, `--no-builtin-policies`,
`--no-incremental` and a fresh `BIFROST_CACHE_DIR` for each run.
`BIFROST_OPEN_SEMANTIC_PACK_BUNDLE` names the native bundle that CI's
`Generate native packs` run built from `main` at `9db66b39`, which supplies
the Node runtime-values pack. The three npm packs are source-only and come from
each workspace's `.bifrost/semantic-models`. Both engines gave the same
results:

| Workspace | Completion | Findings |
| --- | --- | --- |
| `axios-1-7-9` | `inconclusive (partial_discovery)` | 8 possible: `esm.mjs:7`, `main.js` 9, 15, 21, 27, 34, 58, 64 |
| `axios-0-26-1` | `inconclusive (partial_discovery)` | 2 possible: `main.js` 8, 14 |
| `undici-6-21-0` | `inconclusive (partial_discovery)` | 8 possible: `esm.mjs:7`, `main.js` 10, 16, 22, 28, 40, 46, 52 |
| `direct-call` | `inconclusive (partial_discovery)` | 0 |
| `unlocked` | `inconclusive (partial_discovery)` | 0 |

Run from a workspace directory:

```console
bifrost --root . --policy-file .bifrost/policies/process-input-to-axios-undici-url.rqlp --no-builtin-policies --no-incremental --format json --evaluation-date 2026-12-15
```

## Known limits

- `axios(url)`, `axios(config)` and `axios.create()` instances
  (bifrost-dev#14203), and with them the `baseURL` bypass the CVEs describe.
  A file that calls `axios(...)` directly loses its other axios findings too.
- undici `Client`, `Pool` and `Agent` (same issue), and with them
  CVE-2022-35949's `path` override.
- `axios({ url })`: the URL is a property of the config object.
- `process.argv[n]` read inline in the call (bifrost-dev#9986), `process.env`
  and request input.
- A value that only fills a path or query under a fixed origin is reported:
  taint doesn't see where in the URL it lands, and no origin-check sanitizer is
  modeled.
- TypeScript callers. The rule declares JavaScript only, like the other Node
  `process-input-*` rules.
