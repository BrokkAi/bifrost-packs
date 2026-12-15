# jsonwebtoken verify call that does not pin the algorithms fixture

Qualifies `bifrost.security.javascript.jsonwebtoken-verify-algorithms-not-pinned`
(BrokkAi/bifrost-packs#472; CVE-2022-23540, CVE-2022-23541, CVE-2022-23539;
CWE-347). The rule reports a `jwt.verify` call that leaves out
`options.algorithms` on jsonwebtoken before 9.0.0, and one whose inline
`algorithms` list contains `"none"` on any release. It binds through the four
source-only `bifrost.npm-jsonwebtoken-*-declarations` packs
(`semantic-packs/npm/jsonwebtoken/`), which each workspace carries in
`.bifrost/semantic-models/` until a packs release delivers them. The packs
activate only when a lockfile pins the package. The policy is opt-in.

Each subdirectory is its own workspace, with JavaScript (CommonJS and ESM) and
TypeScript files.

## Cases

- `jsonwebtoken-8-5-1` (affected range)
  - **Positives:** `main.js` line 6 (no options), 10 (options without
    `algorithms`), 14 (callback as the third argument), 18 (`algorithms`
    with `"none"`), 22 (destructured `verify`), 26 (destructured alias, empty
    options) and 30 (options and callback); `esm.mjs` line 5 (default import);
    `auth.ts` line 5 (`import * as jwt`) and 9 (named import, options without
    `algorithms`).
  - **Near misses:** `main.js` line 37 (`algorithms: ["RS256"]`), 41 (pinned,
    with a callback), 46 (shorthand `{ algorithms }`) and 50 (quoted key);
    `esm.mjs` line 9 (named alias, pinned); `auth.ts` line 13 (pinned).
  - **Not reported (known limits):** `main.js` line 56 passes the options in a
    variable and line 60 spreads them from another object. The rule does not
    follow values, so neither is examined.
- `jsonwebtoken-9-0-2` (fixed range)
  - **Positives:** `main.js` line 18 (`["RS256", "none"]`) and 22
    (`["none"]` with a callback); `auth.ts` line 8.
  - **Near misses:** `main.js` lines 5 and 9 and `auth.ts` line 4 leave out
    `algorithms`, which 9.0.0 and later default from the key type; `main.js`
    line 13 pins it.
- `unlocked`: the `jsonwebtoken-8-5-1` `main.js` with jsonwebtoken declared
  but no lockfile, so no pack activates and nothing binds: 0 findings,
  inconclusive. That is not a clean result.

## Validation

RESULTS
