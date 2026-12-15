# jsonwebtoken packs

Four declaration packs for the `jsonwebtoken` npm package, all 0.1.0, for the JavaScript and TypeScript
`jsonwebtoken-verify-algorithms-not-pinned` security policies
(BrokkAi/bifrost-packs#472):

| Pack | Activation | Language |
| --- | --- | --- |
| `bifrost.npm-jsonwebtoken-4-0-0-javascript-declarations` | jsonwebtoken `>=4.0.0, <9.0.0` | JavaScript |
| `bifrost.npm-jsonwebtoken-4-0-0-typescript-declarations` | jsonwebtoken `>=4.0.0, <9.0.0` | TypeScript |
| `bifrost.npm-jsonwebtoken-javascript-declarations` | jsonwebtoken `>=9.0.0, <10.0.0` | JavaScript |
| `bifrost.npm-jsonwebtoken-typescript-declarations` | jsonwebtoken `>=9.0.0, <10.0.0` | TypeScript |

They activate on the version in `package-lock.json` or `pnpm-lock.yaml`, with
the bare package name. Each declares `verify(jwtString, secretOrPublicKey)`,
`verify(jwtString, secretOrPublicKey, options)` and
`verify(jwtString, secretOrPublicKey, options, callback)` on the module
(`require("jsonwebtoken")`, `import jwt from "jsonwebtoken"`,
`import * as jwt from "jsonwebtoken"`).

## Why the packs split at 9.0.0

Before 9.0.0 (fix e1fa9dcc), a `verify` call with no `options.algorithms` lets
the token's `alg` header pick any algorithm the key can serve, does not check
that an asymmetric key matches that algorithm's family, and accepts an
unsigned token when the key is falsy (CVE-2022-23540, CVE-2022-23541,
CVE-2022-23539). From 9.0.0 the default list follows the key type. The rule
reports a missing list only through the `4-0-0` packs' members; it reports an
explicit `"none"` through both.

`verify` has the same four parameters at every tag from 4.0.0 through 9.0.3.
`research/javascript-jsonwebtoken/genpacks.py` generates the packs and the
rules; `--check` fails when they are stale, and `--verify-source` reads
`index.js` and `verify.js` at each of those 65 tags through the GitHub API.

Each function is declared twice: as a `method` of the module and with
`is_static: true` and an id ending in `-static`, for destructured `require`
and named imports (bifrost-dev#11864). A call binds to the member with its
argument count, so each optional trailing parameter has its own member.

## Not modeled

`sign`, `decode`, the error classes and summaries. Without summaries an
analysis that passes through one of these calls stays incomplete.

## Placement

The packs and the rule are public: third-party npm packs serve an open
benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

The packs carry the repository's `Apache-2.0` model license and set
`safety.review_required: false`. They are source-only: no native release
recipe includes them yet, so the next packs release must add their generation
specs and jobs in `native-generation.json`. Declarations restate public
signatures from jsonwebtoken (MIT); no jsonwebtoken source is copied.
