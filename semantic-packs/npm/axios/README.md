# axios packs

Two declaration packs for the JavaScript `axios` npm package, for
the `process-input-to-axios-undici-url` security policy (BrokkAi/bifrost-packs#478):

| Pack | Version | Activation | Record ids |
| --- | --- | --- | --- |
| `bifrost.npm-axios-0-19-0-javascript-declarations` | 0.1.0 | axios `>=0.19.0, <0.27.0` | `member.npm.axios-0-19-0.javascript.*` |
| `bifrost.npm-axios-javascript-declarations` | 0.1.0 | axios `>=0.27.0, <2.0.0` | `member.npm.axios.javascript.*` |

Both declare the request methods of the default export of `require("axios")`
and `import axios from "axios"`, whose first argument is the URL:

- `request`, with `(url)` and `(url, config)`: a string first argument
  becomes `config.url`;
- `get`, `delete`, `head` and `options`, with `(url)` and `(url, config)`;
- `post`, `put` and `patch`, with `(url)`, `(url, data)` and
  `(url, data, config)`.

The later pack also declares `postForm`, `putForm` and `patchForm`, which
axios added in 0.27.0 with the `post` shape. That is the only reason for two packs:
each range keeps to the methods its releases have, and the record ids carry
the range, as in the lodash and Handlebars packs. A call binds to the member
with its argument count, so each optional trailing parameter has its own
member. The default export carries its methods bound to it, so
`const { get } = require("axios")` works too: each function is declared twice,
as a `method` of the module and with `is_static: true` and an id ending in
`-static`. On Bifrost 0.16.0 and 0.17.0 one member binds only one of those
forms (bifrost-dev#11864).

`research/javascript-http-clients/genpacks.py` generates both files; `--check`
fails when they are stale, and `--verify-source` checks the method
definitions in `lib/core/Axios.js` at every release tag from 0.19.0 through
1.22.0 through the GitHub API, including the string-URL branch of `request`
and, from 0.27.0, the `*Form` methods.

## Activation

The packs activate on an axios version from `package-lock.json` or
`pnpm-lock.yaml`, with the bare package name `axios`. With no lockfile, or a
Yarn v1 `yarn.lock`, neither activates, no call binds and a run that uses
axios stays inconclusive.

## Not modeled

- `axios(url)`, `axios(url, config)` and `axios(config)`: a callable module
  export binds to no model on Bifrost 0.16.0 and 0.17.0 (bifrost-dev#14203).
  A direct `axios(...)` call in a file also keeps that file's other axios calls
  from binding.
- `axios.create()` instances, for the same reason. The `baseURL` bypass of
  CVE-2025-27152 and CVE-2024-39338 happens on such an instance, so it is not
  modeled.
- `getUri`, the `query` method of recent 1.x releases, and summaries. A
  `request(config)` call binds to the one-argument `request` member, and a
  config object that carries the argument only in `data` is not reported (the
  fixture checks this); one that carries it in `url` is a known miss. There are no summaries, so an
  analysis that passes through one of these calls stays incomplete, and a
  taint finding at one is `possible`.

## Placement

The packs and the axios and undici rule are public because they serve an
open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

The packs carry the repository's `Apache-2.0` model license and set
`safety.review_required: false`. They are delivered natively from
`packs/v0.24.0`, each by its own job in `native-generation.json`. Declarations restate public signatures from axios
(MIT); no axios source is copied.
