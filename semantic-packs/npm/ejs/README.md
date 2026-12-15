# ejs packs

`bifrost.npm-ejs-javascript-declarations` 0.1.0 is a declaration
pack for the `ejs` npm package, for the
`process-input-to-template-engine-source` security policy
(BrokkAi/bifrost-packs#470). It activates on ejs `>=2.5.1, <8.0.0` from
`package-lock.json` or `pnpm-lock.yaml`, with the bare package name, and
declares these members of the module (`require("ejs")`, `import ejs from "ejs"` (ejs 4 and later publish ESM with only a default export)):

- `compile(template)` and `compile(template, opts)`;
- `render(template)`, `render(template, d)` and `render(template, d, o)`.

Template text is code on every release of the package, so the pack has no
version split; its range is where these signatures hold.
`research/javascript-template-source/genpacks.py` generates it; `--check`
fails when it is stale, and `--verify-source` checks the definitions in
`lib/ejs.js` (2.x and 3.x) and `lib/esm/ejs.js` (4.x to 7.x) at every tag from 2.5.1 through 7.0.2 (`render(template, d, o)` appears in 2.5.1).

Each function is declared twice: as a `method` of the module and with
`is_static: true` and an id ending in `-static`, for destructured
`require` calls (bifrost-dev#11864). A call binds to the member with its
argument count, so each optional trailing parameter has its own member.

## Not modeled

`renderFile`, Express view rendering, `ejs.cache` and every other function, and summaries. Without summaries an analysis that passes through one
of these calls stays incomplete, and a taint finding at one is `possible`.

## Placement

The pack and the template-source rule are public because they serve an
open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

The pack carries the repository's `Apache-2.0` model license and sets
`safety.review_required: false`. It is delivered natively from
`packs/v0.24.0` by its job in `native-generation.json`. Declarations restate public signatures from ejs (Apache-2.0); no
ejs source is copied.
