# lodash template source and property paths (#465, #466)

`genpacks.py` writes the two lodash declaration packs in
`semantic-packs/npm/lodash/javascript/` (see that directory's README). The
rules are in `rules/bifrost.security/policies/javascript/`.

## Version facts

Checked against the lodash git tags and the npm publish list on 2026-12-15:

- CVE-2020-8203 (GHSA-p6mc-m468-83gw): the `baseSet` guard against
  `__proto__`, `constructor` and `prototype` segments (c84fe827) is in the
  source from tag 4.17.16; the advisory and npm put the fix at 4.17.19 (4.17.16
  to 4.17.19 were all published on 2020-07-08). The pack split follows the
  advisory, so 4.17.16 to 4.17.18 count as affected.
- CVE-2021-23337 (GHSA-35jh-r3h4-6jhm): the `options.variable` check (3469357c)
  is in 4.17.21.
- CVE-2026-4800 (GHSA-r5fr-rjxr-66jc): the `options.imports` key check
  (879aaa93) is in 4.18.0; 4.17.23 still passes the import keys to `Function`
  unchecked. There is no 4.17.22 on npm.
- `template`, `set`, `setWith` and `zipObjectDeep` exist from 4.1.0; `update`
  and `updateWith` from 4.6.0, where the packs start.

## Engine behavior on 0.16.0 and 0.17.0

- npm packs activate from `package-lock.json` (lockfile v3 with a
  `node_modules/lodash` entry) and `pnpm-lock.yaml`, with the bare name
  `lodash`. A hand-written `yarn.lock` did not activate; no lockfile, nothing
  binds.
- `_.name(...)` binds to a non-static member; destructured `require` and named
  `import` bind only to a static one (bifrost-dev#11864), so each function is
  declared both ways. `require("lodash/template")` binds to neither.
- A fixture tree with nested lockfiles stops the outer workspace's packs from
  activating, so every fixture case is its own workspace.
- `process.argv[n]` read inline in any argument of a call is not resolved as a
  source; a value assigned to a variable first is.
- String concatenation and template literals carry taint; array literals,
  `String.prototype.split` and a file read keyed by the argument don't.

## Not done

- The `_.template` options variant (#465 b): it needs a sink on an options
  property or key.
- handlebars and ejs (#470): separate npm packages with their own models, a
  follow-up.
- A `_.zipObjectDeep` sink: its props are an array of paths, a string props
  is split into characters, and taint isn't carried into array elements, so
  a sink would only report strings that can't pollute.
- Native packaging of the two packs.
