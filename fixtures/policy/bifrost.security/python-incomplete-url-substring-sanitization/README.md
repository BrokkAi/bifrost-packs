# Python Incomplete URL Substring Sanitization

Expected findings (all definite): `helpers.py:5, 9, 17, 33-38, 52-55, 66-67`; `upstream/urltest.py:8, 10`.

Near misses: boundary-aware suffix at `helpers.py:13, 39` and `upstream/urltest.py:16`; scheme-anchored prefix at `helpers.py:21` and `upstream/urltest.py:19`; parsed hostname equality at `helpers.py:25`; allowlist membership at `upstream/urltest.py:13`; reversed membership at `helpers.py:29`. File names, invalid host labels, unrelated identifiers and the issue reproduction at `helpers.py:40-45, 56-60` remain clean.

The upstream Flask request/redirect wrappers were omitted. This public structural rule models no framework source or sink. Name matching is heuristic, and aliases without URL vocabulary can be missed.

Semantic models: none.

Validation: **Complete**, policy hash `3498c87c7245b70ec53b85283f94bd6ba085d432e54d61437dd174790667d367`. Validated on 2026-12-03 with a Bifrost 0.16.0 development build from bifrost-dev `184af6277f4` (`bifrost --build-identity`: `37baeb1f526ac23e7999bbdc34bbf27bfa134277`), and with released Bifrost 0.15.5 (build identity `5fddba999212cb83f5e44a7df5675bb13de4e83b`).

Run from this fixture directory:

```console
bifrost --root . --policy-file .bifrost/policies/incomplete-url-substring-sanitization.rqlp --no-builtin-policies --format json --evaluation-date 2026-12-03
```
