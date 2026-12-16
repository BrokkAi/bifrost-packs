# tar (node-tar) packs

Two declaration packs for the JavaScript `tar` npm package (node-tar), for the
`process-input-to-tar-extract-file` security policy (BrokkAi/bifrost-packs#483):

| Pack | Version | Activation | Record ids |
| --- | --- | --- | --- |
| `bifrost.npm-tar-3-0-0-javascript-declarations` | 0.1.0 | tar `>=3.0.0, <8.0.0` | `member.npm.tar-3-0-0.javascript.*` |
| `bifrost.npm-tar-javascript-declarations` | 0.1.0 | tar `>=8.0.0, <9.0.0` | `member.npm.tar.javascript.*` |

Both declare the `tar` module (`require("tar")`, `import * as tar from "tar"`)
and its extraction command:

- 3.0.0 to 7.x: `x` and `extract`, each with `(options)`, `(options, files)`
  and `(options, files, callback)`;
- 8.x: `x`, `extract` and `extractSync`, each with `(options)` and
  `(options, files)`. 8.0.0 removed the callback form and added `extractSync`
  to the `node:` entry point.

A call binds to the member with its argument count. Every member is declared
twice: as a `method` of the module (`tar.x(...)`) and with `is_static: true`
and an id ending in `-static` (`const { x } = require("tar")`, `import { x }
from "tar"`), because on Bifrost 0.16.0 and 0.17.0 one member binds only one
of those forms (bifrost-dev#11864).

`research/javascript-tar/genpacks.py` generates both files; `--check` fails
when they are stale, and `--verify-source <node-tar clone>` checks the export
and call signature at every release tag from v3.0.0 (140 tags, through
v8.1.9). Releases before 3.0.0 had a stream-only API and are not claimed.

## Why two packs

Every release before 8.0.0 has a published way for an archive entry to be
written outside `cwd`: CVE-2021-32804 (absolute roots, fixed in 3.2.2, 4.4.14,
5.0.6 and 6.1.1), the symlink advisories of 2021, CVE-2026-23745 and later
link-target advisories through 7.5.x, and the symlink containment bypasses
fixed only in 8.0.0 (GHSA-hqgx-p3r3-2cfg, GHSA-gvrf-jx37-rjv5,
GHSA-mhqm-9wj8-w7r4 and others). So one pack covers every affected release,
and its record ids carry the range. The released producer refuses one pack
whose shards activate on different ranges, so each range has its own
single-shard pack, as the lodash packs do.

## Activation

The packs activate on a tar version from `package-lock.json` or
`pnpm-lock.yaml`, with the bare package name `tar`. With no lockfile, neither
activates, no call binds and a run that uses tar stays inconclusive.

## Not modeled

`Unpack`, `Parse` and the stream form `fs.createReadStream(f).pipe(tar.x())`;
`list`, `create`, `replace` and `update`; the `tar/core` entry point of 8.x;
and the 2.x API.

Each pack has its own job in `native-generation.json`, and `packs/v0.25.0`
delivers both.

The packs and their rule are public because they serve an open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).
