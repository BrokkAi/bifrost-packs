# Python Overly Permissive File

The rule reports world permission bits (`0o007`) or group-write (`0o020`).
Group-read and group-execute alone, such as `0o640` and `0o650`, are not
reported (#95, bifrost-dev#4341). CodeQL's `WeakFilePermissions` also reports
group-readable modes, so the upstream `0o550` case is a deliberate near miss.

Expected findings: `main.py:7, 9`; `group_modes.py:11, 12, 19, 20, 28, 29, 37, 38`;
`upstream/WeakFilePermissions.py:6, 7, 8, 11, 12`.

Near misses:

- Owner-only modes at `main.py:8, 10, 11` and `upstream/WeakFilePermissions.py:9`.
- Group-read or group-execute without group-write: `0o600`, `0o640` and `0o650`
  through positional and keyword `os.chmod` and `os.open` at
  `group_modes.py:9, 10, 17, 18, 26, 27, 35, 36` (and `0o600` at 8, 16, 25, 34),
  plus `upstream/WeakFilePermissions.py:10` (`0o550`).
- Local lookalikes that mirror the `os` signatures: `main.py:19` and the
  `archive_os` imports at `group_modes.py:43-46`, called with `0o660` and `0o666`.

Semantic models: `bifrost.python-stdlib-api-declarations.json`.

Validation: **Complete**, 15 definite findings at the lines above. Authored
policy hash `c00b04f8af42a8aac125059f5d28b473b53a842982e297e09a6018a8c4774bbc`;
resolved hash `1a4c7725719f20cecb7177ee019373309dd77b44121b61b4f12ea91ed02e60ea`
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
