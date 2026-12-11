# Python Overly Permissive File

The rule reports world permission bits (`0o007`) or group-write (`0o020`).
Group-read and group-execute alone, such as `0o640` and `0o650`, are not
reported (#95, bifrost-dev#4341). CodeQL's `WeakFilePermissions` also reports
group-readable modes, so the upstream `0o550` case is a deliberate near miss.

Candidate calls (#625, #676) are `os.chmod`/`os.open` on an `os` receiver,
parenthesized or not, everywhere. In a file that imports `os as X` or
`chmod`/`open` (or `*`) from `os`, or whose assignment right side has `os`,
`chmod`/`open` or a `.chmod`/`.open` attribute as a whole top-level element
(alone, or in a tuple or list whose other elements may be any expression, as in
`set_mode, x = os.chmod, f()`; strings, comments, call arguments such as
`register(os.chmod)`, set or dict braces and lambda parameters don't count),
every call of the right shape through a bare name or on an identifier or
attribute receiver is a candidate too. Other calls are never resolved against `os.chmod` or `os.open`, so they
cannot leave the run inconclusive. Inside such a gated file an unrelated
candidate (for example `round(x, 2)` next to `from os import chmod as
set_mode`) can still leave the run inconclusive, and so can rebindings the
engine cannot resolve (`fs = os; fs.chmod(...)`, `set_mode = chmod`,
`set_mode, x = os.chmod, f()`, `self.set_mode = os.chmod`, `from os import *`,
a backslash-continued import): they fail safe, never clean. A subscripted
receiver (`backends[0].chmod(...)`) is not a candidate: any receiver predicate
wider than one identifier or attribute makes the whole run inconclusive on
0.16.0 (bifrost-dev#21001).

This fixture has no `(os).chmod(...)` positive: on 0.16.0 a single
parenthesized `(os)` call anywhere in the workspace leaves every `os.chmod`
call binding undecided, so the run would lose all its findings
(bifrost-dev#21010). Such a call is a candidate, so it fails safe.

Expected findings: `main.py:7, 9`; `group_modes.py:11, 12, 19, 20, 28, 29, 37, 38`;
`aliased_imports.py:10, 11, 15, 20, 21, 23, 24`;
`upstream/WeakFilePermissions.py:6, 7, 8, 11, 12`.

Near misses:

- Owner-only modes at `main.py:8, 10, 11` and `upstream/WeakFilePermissions.py:9`.
- Group-read or group-execute without group-write: `0o600`, `0o640` and `0o650`
  through positional and keyword `os.chmod` and `os.open` at
  `group_modes.py:9, 10, 17, 18, 26, 27, 35, 36` (and `0o600` at 8, 16, 25, 34),
  plus `upstream/WeakFilePermissions.py:10` (`0o550`).
- Local lookalikes that mirror the `os` signatures: `main.py:19` and the
  `archive_os` imports at `group_modes.py:43-46`, called with `0o660` and `0o666`.
- Owner-only or group-read modes through the aliases at
  `aliased_imports.py:16, 22, 25`.
- `lookalikes.py`: unrelated calls with a matching literal (`round(value, 2)`,
  `client.fetch(path, 3)`, `client_factory().send(path, 5)`,
  `client.open(path, flags, 0o666)`) and `archive_os.chmod`/`archive_os.open`
  module-attribute calls at lines 20-23 and 29-32. Before #625 each of these
  was a call-binding candidate and the run was inconclusive
  (`partial_discovery`).
- `lookalikes.py:36-38`: string literals that mention `(path, os.chmod)` or,
  inside triple quotes, `", os, "` do not open the gate, and
  `(client).fetch(path, 0o777)` is not a parenthesized `os` call. If either were a candidate, the unrelated calls in
  the file would leave the run inconclusive.

Semantic models: `bifrost.python-stdlib-api-declarations.json`.

Validation: **Complete**, 22 definite findings at the lines above. The
previous policy gives the same 22 findings, but is inconclusive
(`partial_discovery`) at `lookalikes.py:20-23, 29-32`. Authored
policy hash `981fdaedd25438a86400bcae61c725d0a46a94f41b4987c8464a4727c6c63c3f`;
resolved hash `af5242e2416f8fd547c2c099d2d4430a3066cb1fb4246ddb30871999993834b8`
with the `packs/v0.21.0` native bundle. Validated with released Bifrost 0.16.0
(`aarch64-apple-darwin`, build identity
`e9c1103f2e2af93cd645de4d832b74bd80131016`, binary SHA-256
`30904eebc845f5ab359fa473286d91da785a484ac6e3ef0ae292c01e3dc534b8`), fresh
cache, pack download off, on 2026-12-11.

Run from this fixture directory:

```console
BIFROST_SEMANTIC_PACK_DOWNLOAD=off BIFROST_WORKSPACE_SEMANTIC_MODELS=on \
BIFROST_OPEN_SEMANTIC_PACK_BUNDLE=/path/to/bifrost-semantic-packs \
bifrost --root . --policy-file .bifrost/policies/overly-permissive-file.rqlp \
  --no-builtin-policies --no-incremental --format json --fail-on never
```
