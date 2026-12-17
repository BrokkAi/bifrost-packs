# lodash packs

Three declaration packs for the JavaScript `lodash` npm package, for
the `process-input-to-lodash-template-source` and
`process-input-to-lodash-template-variable` (BrokkAi/bifrost-packs#465) and
`process-input-to-lodash-property-path` (#466) security policies:

| Pack | Version | Activation | Record ids |
| --- | --- | --- | --- |
| `bifrost.npm-lodash-4-6-0-javascript-declarations` | 0.1.0 | lodash `>=4.6.0, <4.17.19` | `member.npm.lodash-4-6-0.javascript.*` |
| `bifrost.npm-lodash-4-17-19-javascript-declarations` | 0.1.0 | lodash `>=4.17.19, <4.17.21` | `member.npm.lodash-4-17-19.javascript.*` |
| `bifrost.npm-lodash-javascript-declarations` | 0.2.0 | lodash `>=4.17.21, <5.0.0` | `member.npm.lodash.javascript.*` |

All three declare the same members of the `lodash` module, the default export of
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

`research/javascript-lodash/genpacks.py` generates the three files; `--check`
fails when they are stale, and `--verify-source <lodash clone>` checks each
definition and its `lodash.<name> = <name>;` export at every 4.x tag from
4.6.0 (45 tags, through 4.18.1). The first release with `update` and
`updateWith` is 4.6.0; earlier releases are not claimed.

## Why three packs

lodash's deep setters wrote through `__proto__`, `constructor` and `prototype`
path segments before 4.17.19 (CVE-2020-8203). A rule tells an affected
release from a fixed one only from the record a call binds to, and the
released producer refuses one pack whose shards activate on different
ranges, so each range has its own single-shard pack, as the urllib3 (#423)
and aiohttp (#424) packs do. The record ids carry the affected range. The
template members are the same in all three; the template-source rule names
every range's members, since template text is code on every release.

`_.template` spliced `options.variable` into the compiled function's parameter
list until 4.17.21 checked it against forbidden identifier characters
(CVE-2021-23337, fix 3469357c), so 4.17.21 starts a third range. The
unprefixed pack keeps its record ids and now covers only `>=4.17.21, <5.0.0`
(0.2.0); 4.17.19 and 4.17.20 moved to the new `-4-17-19` pack, which every
lodash rule names. A policy written against 0.1.0 that names only the
unprefixed records doesn't bind on 4.17.19 or 4.17.20 and stays incomplete
there rather than reporting a clean run.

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

The packs and the three lodash rules are public because they serve an open benchmark (owner decision, 2026-12-15; see `semantic-packs/npm/README.md`).

The packs carry the repository's `Apache-2.0` model license and set
`safety.review_required: false`. They are delivered natively from
`packs/v0.24.0`, each by its own job in `native-generation.json`;
`packs/v0.25.0` delivers the 4.17.21 split (unprefixed 0.2.0 and the new
4-17-19 pack). Declarations restate public signatures from lodash
(MIT); no lodash source is copied.
