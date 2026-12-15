# handlebars packs

`bifrost.npm-handlebars-javascript-declarations` 0.1.0 is a source-only declaration
pack for the `handlebars` npm package, for the
`process-input-to-template-engine-source` security policy
(BrokkAi/bifrost-packs#470). It activates on handlebars `>=3.0.2, <5.0.0` from
`package-lock.json` or `pnpm-lock.yaml`, with the bare package name, and
declares these members of the module (`require("handlebars")`, `import Handlebars from "handlebars"`):

- `compile(input)` and `compile(input, options)`;
- `precompile(input)` and `precompile(input, options)`.

Template text is code on every release of the package, so the pack has no
version split; its range is where these signatures hold.
`research/javascript-template-source/genpacks.py` generates it; `--check`
fails when it is stale, and `--verify-source` checks the definitions in
`lib/handlebars.js` at every 3.x tag from 3.0.2 and every 4.x tag through 4.7.10 (the first release with both functions on the default export is 3.0.2).

Each function is declared twice: as a `method` of the module and with
`is_static: true` and an id ending in `-static`, for destructured
`require` calls (bifrost-dev#11864). A call binds to the member with its
argument count, so each optional trailing parameter has its own member.

## Not modeled

`Handlebars.create()` environments, `registerPartial`, `registerHelper`, the runtime-only build (`handlebars/runtime`) and every other function, and summaries. Without summaries an analysis that passes through one
of these calls stays incomplete, and a taint finding at one is `possible`.

## Placement

The pack and the template-source rule are public because they serve an open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

The pack carries the repository's `Apache-2.0` model license and sets
`safety.review_required: false`. It is source-only: no native release recipe
includes it yet. Declarations restate public signatures from handlebars (MIT); no
handlebars source is copied.
