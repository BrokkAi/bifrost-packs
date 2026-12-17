# jsonwebtoken verify call that does not pin the algorithms fixture

Qualifies `bifrost.security.javascript.jsonwebtoken-verify-algorithms-not-pinned`
and its TypeScript twin `bifrost.security.typescript.jsonwebtoken-verify-algorithms-not-pinned`
(BrokkAi/bifrost-packs#472; CVE-2022-23540, CVE-2022-23541, CVE-2022-23539;
CWE-347). Each workspace carries both in `.bifrost/policies/`. The rules
report a `jwt.verify` call that leaves out `options.algorithms` on
jsonwebtoken before 9.0.0, and one whose inline `algorithms` array contains
`"none"` on any release. They bind through the four
`bifrost.npm-jsonwebtoken-*-declarations` packs
(`semantic-packs/npm/jsonwebtoken/`), which `packs/v0.25.0` delivers. The packs
activate only when a lockfile pins the package. Both policies are opt-in.

Each subdirectory is its own workspace, with JavaScript (CommonJS and ESM) and
TypeScript files.

## Cases

- `jsonwebtoken-8-5-1` (affected range)
  - **Positives:** `main.js` line 6 (no options), 10 (options without
    `algorithms`), 14 (callback as the third argument), 18 (`algorithms`
    with `"none"`), 22 (destructured `verify`), 26 (destructured alias, empty
    options), 30 (options and callback), 36 (`algorithms` only inside a
    nested `header` object, which jsonwebtoken does not read) and 40
    (`algorithms: null`, which falls back to the default list); `esm.mjs` line 5 (default import);
    `auth.ts` line 5 (`import * as jwt`) and 9 (named import, options without
    `algorithms`).
  - **Near misses:** `main.js` line 45 (`algorithms: ["RS256"]`), 49 (pinned,
    with a callback), 54 (shorthand `{ algorithms }`) and 58 (quoted key);
    `esm.mjs` line 9 (named alias, pinned); `auth.ts` line 13 (pinned).
  - **Not reported (known limits):** `main.js` line 64 passes the options in a
    variable and line 68 spreads them from another object. The rule does not
    follow values, so neither is examined.
- `jsonwebtoken-9-0-2` (fixed range)
  - **Positives:** `main.js` line 18 (`["RS256", "none"]`), 22
    (`["none"]` with a callback) and 43 (`["none"]` with an empty, falsy
    secret); `auth.ts` line 8.
  - **Near misses:** `main.js` lines 5 and 9 and `auth.ts` line 4 leave out
    `algorithms`, which 9.0.0 and later default from the key type; `main.js`
    line 13 pins it; line 27 names `"none"` only to filter it out; line 31
    spreads another object after `["none"]`, which may replace the list;
    line 35 names `"none"` only inside a conditional element; line 39 lists
    `"none"` with a string-literal secret, and jsonwebtoken rejects an
    unsigned token whenever the key is nonempty.
- `unlocked`: the `jsonwebtoken-8-5-1` `main.js` and `auth.ts` with
  jsonwebtoken declared but no lockfile, so no pack activates and nothing binds: 0 findings,
  inconclusive. That is not a clean result.

## Validation

Released Bifrost 0.16.0 and 0.17.0 (`aarch64-apple-darwin`, archive SHA-256
`2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412` and
`ff8f470554836518ba0409448d637df3d30587c5704cad30ba7ec1e99eca89b1`),
evaluation date 2026-12-15, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off`, `--no-builtin-policies`,
`--no-incremental`, a fresh `BIFROST_CACHE_ROOT` for each run, and the
`packs/v0.24.0` native bundle as `BIFROST_OPEN_SEMANTIC_PACK_BUNDLE`, with
workspace copies of the four packs. Both engines gave the same results. On
2026-12-16 the copies were removed and the `packs/v0.25.0` trial bundle gave
the same findings on both engines. Every finding is `definite` (a direct structural match on the
exact member). Every run with a JavaScript or TypeScript file is
`inconclusive (partial_discovery)`, some also `capability_incomplete`, as
with the other npm rules, so an empty
run is not a clean one.

| Workspace | JavaScript rule | TypeScript rule |
| --- | --- | --- |
| `jsonwebtoken-8-5-1` | 10: `main.js` 6, 10, 14, 18, 22, 26, 30, 36, 40; `esm.mjs` 5 | 2: `auth.ts` 5, 9 |
| `jsonwebtoken-9-0-2` | 3: `main.js` 18, 22, 43 | 1: `auth.ts` 8 |
| `unlocked` | 0 | 0 |

Before the fix for the shorthand property, `main.js` line 54 was reported;
it is the shorthand near miss. The filter and spread near misses (`main.js`
27 and 31 in `jsonwebtoken-9-0-2`) were reported by a first draft that
searched the whole `algorithms` value for `"none"`. The rules match only
direct elements (`:elements`): an `algorithms` key must be a property of the
options object itself, and `"none"` must be an element of the array itself,
so the nested key (`main.js` 36) is reported and the conditional element
(`jsonwebtoken-9-0-2` `main.js` 35) is not. A `"none"` entry is reported
only when the key argument is an empty string literal or not a string literal
at all, since a nonempty key rejects unsigned tokens; a variable or key
callback may be empty at run time. Other keys that are certainly nonempty,
such as `Buffer.from("secret")`, are still reported, and a later duplicate
`algorithms` property in the same object literal is not considered.
`algorithms: undefined` also falls back to the default list, but the engine
gives `undefined` no kind a pattern can name, so it is not reported.

**Real project:** Uptime Kuma (louislam/uptime-kuma), with the rules'
`.bifrost` directory added to each checkout:

- tag `1.18.5` locks jsonwebtoken 8.5.1: 1 finding,
  `server/server.js:264`, `jwt.verify(token, jwtSecret)`, a real instance of
  the advisory pattern. Both runs are `inconclusive (partial_discovery,
  capability_incomplete)`. Both rules together took 45 to 62 s of user
  CPU on 0.16.0 and 0.17.0; the same run with no jsonwebtoken pack took
  63 s, so the cost is the workspace, not the rules.
- tag `1.23.16` locks jsonwebtoken 9.0.x: 0 findings for the same call, which
  9.0.0 and later default from the key type.
