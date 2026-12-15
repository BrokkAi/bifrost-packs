# undici pack

A declaration pack for the JavaScript `undici` npm package, for
the `process-input-to-axios-undici-url` security policy (BrokkAi/bifrost-packs#478):

| Pack | Version | Activation | Record ids |
| --- | --- | --- | --- |
| `bifrost.npm-undici-javascript-declarations` | 0.1.0 | undici `>=5.0.0, <9.0.0` | `member.npm.undici.javascript.*` |

It declares the module functions whose first argument is the URL:

- `request(url)`, `request(url, opts)` and `request(url, opts, callback)`;
- `stream(url, factory)`, `stream(url, opts, factory)` and
  `stream(url, opts, factory, callback)`;
- `pipeline(url, handler)` and `pipeline(url, opts, handler)`;
- `fetch(input)` and `fetch(input, init)`.

Each function is declared twice: as a `method` of the module
(`undici.request(...)` binds to it) and with `is_static: true` and an id ending
in `-static` (`const { request } = require("undici")` and
`import { request } from "undici"` bind to it). On Bifrost 0.16.0 and 0.17.0 one
member binds only one of those forms (bifrost-dev#11864), and the policy names
both. A call binds to the member with its argument count. undici's dispatcher
moves a function-valued second argument into the handler slot, which is why
the two-argument `stream` and `pipeline` forms exist.

`research/javascript-http-clients/genpacks.py` generates the file; `--check`
fails when it is stale, and `--verify-source` checks the `index.js` exports and
the `(url, opts, handler)` dispatcher shape, including that argument shift,
at every release tag from 5.0.0
through 8.14.1 through the GitHub API.

## Activation

The pack activates on an undici version from `package-lock.json` or
`pnpm-lock.yaml`, with the bare package name `undici`. With no lockfile, it
does not activate, no call binds and a run that uses undici stays
inconclusive. The global `fetch` that Node bundles is a different API, covered
by `bifrost.web-network-javascript` and `process-input-to-fetch-url`.

## Not modeled

`Client`, `Pool`, `Agent` and their methods (external constructors and
instances bind to no model, bifrost-dev#14203), `connect`, `upgrade`,
`setGlobalDispatcher`, and summaries. There are no summaries, so an analysis
that passes through one of these calls stays incomplete, and a taint finding
at one is `possible`. The `path` override of CVE-2022-35949 happens in
`Client.request`, so it is not modeled.

## Placement

The pack and the axios and undici rule are public because they serve an
open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

The pack carries the repository's `Apache-2.0` model license and sets
`safety.review_required: false`. It is delivered natively from
`packs/v0.24.0` by its job in `native-generation.json`. Declarations restate public signatures from undici (MIT); no
undici source is copied.
