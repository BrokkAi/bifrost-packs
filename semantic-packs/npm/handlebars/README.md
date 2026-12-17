# handlebars packs

Two declaration packs for the `handlebars` npm package, for the
`process-input-to-template-engine-source` security policy
(BrokkAi/bifrost-packs#470). They activate from `package-lock.json` or
`pnpm-lock.yaml`, with the bare package name:

| Pack | Version | Activation | Member ids |
| --- | --- | --- | --- |
| `bifrost.npm-handlebars-3-0-2-javascript-declarations` | 0.1.0 | handlebars `>=3.0.2, <4.7.10` | `member.npm.handlebars-3-0-2.javascript.*` |
| `bifrost.npm-handlebars-javascript-declarations` | 0.1.0 | handlebars `>=4.7.10, <5.0.0` | `member.npm.handlebars.javascript.*` |

Both declare these members of the module (`require("handlebars")`,
`import Handlebars from "handlebars"`):

- `compile(input)` and `compile(input, options)`;
- `precompile(input)` and `precompile(input, options)`.

The split is the security boundary. Handlebars compiles template text inside
a sandbox meant to hold, and every release before 4.7.10 has a published
escape that runs code from the template text (CVE-2021-23369 before 4.7.7,
CVE-2026-33937 before 4.7.9, CVE-2026-106445 and CVE-2026-106446 before
4.7.10). No escape is known in 4.7.10, so the policy names only the members
of the first pack. The second pack keeps calls in the fixed range bound, so
a fixed version reads as fixed rather than unmodeled.
`research/javascript-template-source/genpacks.py` generates both; `--check`
fails when they are stale, and `--verify-source` checks the definitions in
`lib/handlebars.js` at every 3.x tag from 3.0.2 and every 4.x tag through
4.7.10. 3.0.2 is the first release with both functions on the default export.

Each function is declared twice: as a `method` of the module and with
`is_static: true` and an id ending in `-static`, for destructured `require`
calls (bifrost-dev#11864). A call binds to the member with its argument
count, so each optional trailing parameter has its own member.

## Not modeled

`Handlebars.create()` environments, `registerPartial`, `registerHelper`, the
runtime-only build (`handlebars/runtime`), every other function, and
summaries. Without summaries an analysis that passes through one of these
calls stays incomplete, and a taint finding at one is `possible`.

## Placement

The packs and the template-source rule are public because they serve an open
benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

The packs carry the repository's `Apache-2.0` model license and set
`safety.review_required: false`. They are delivered natively from
`packs/v0.24.0`, each by its own job in `native-generation.json`. Declarations restate public signatures from
handlebars (MIT); no handlebars source is copied.
