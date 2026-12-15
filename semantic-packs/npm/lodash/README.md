# lodash packs

Two declaration packs for the JavaScript `lodash` npm package, for
the `process-input-to-lodash-template-source` (BrokkAi/bifrost-packs#465) and
`process-input-to-lodash-property-path` (#466) security policies:

| Pack | Version | Activation | Record ids |
| --- | --- | --- | --- |
| `bifrost.npm-lodash-4-6-0-javascript-declarations` | 0.1.0 | lodash `>=4.6.0, <4.17.19` | `member.npm.lodash-4-6-0.javascript.*` |
| `bifrost.npm-lodash-javascript-declarations` | 0.1.0 | lodash `>=4.17.19, <5.0.0` | `member.npm.lodash.javascript.*` |

Both declare the same members of the `lodash` module, the default export of
`require("lodash")` and `import _ from "lodash"`:

- `template(string)` and `template(string, options)`;
- `set(object, path, value)`, and `setWith(object, path, value)` with and
  without a trailing `customizer`;
- `update(object, path, updater)`, and `updateWith(object, path, updater)` with
  and without a trailing `customizer`;
- `zipObjectDeep(props)` and `zipObjectDeep(props, values)`.

A call binds to the member with its argument count, so each optional trailing
parameter that callers omit has its own member. No policy uses the
`zipObjectDeep` members yet: their props are an array of paths, and the
engine doesn't carry taint into array elements.

`research/javascript-lodash/genpacks.py` generates both files; `--check`
fails when they are stale, and `--verify-source <lodash clone>` checks each
definition and its `lodash.<name> = <name>;` export at every 4.x tag from
4.6.0 (45 tags, through 4.18.1). The first release with `update` and
`updateWith` is 4.6.0; earlier releases are not claimed.

## Why two packs

lodash's deep setters wrote through `__proto__`, `constructor` and `prototype`
path segments before 4.17.19 (CVE-2020-8203). A rule tells an affected
release from a fixed one only from the record a call binds to, and the
released producer refuses one pack whose shards activate on different
ranges, so each range has its own single-shard pack, as the urllib3 (#423)
and aiohttp (#424) packs do. The record ids carry the affected range. The
template members are the same in both; the template rule names both ranges'
members, since template text is code on every release.

## Two members per function

Every function is declared twice: as a `method` of the module (`_.set(...)`
binds to it) and with `is_static: true` and an id ending in `-static`
(`const { set } = require("lodash")` and `import { set } from "lodash"` bind
to it). On Bifrost 0.16.0 and 0.17.0 one member binds only one of those forms
(bifrost-dev#11864), and the policies name both.

## Activation

The packs activate on a lodash version from `package-lock.json` or
`pnpm-lock.yaml`, with the bare package name `lodash` (a `pkg:npm/lodash`
name never activates). With no lockfile, neither activates, no call binds and
a run that uses lodash stays inconclusive.

## Not modeled

`lodash-es`, `lodash/fp`, per-method modules (`lodash/set`) and packages
(`lodash.set`), every other lodash function, and summaries. There are no
summaries, so an analysis that passes through one of these calls stays
incomplete, and a taint finding at one is `possible`.

## Placement

The packs and the two lodash rules are public because they serve an open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

The packs carry the repository's `Apache-2.0` model license and set
`safety.review_required: false`. They are delivered natively from
`packs/v0.24.0`, each by its own job in `native-generation.json`. Declarations restate public signatures from lodash
(MIT); no lodash source is copied.
