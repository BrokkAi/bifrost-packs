# `py/unused-loop-variable`

Reports lexical variable cases covered by the pinned CodeQL query `Variables/SuspiciousUnusedLoopIterationVariable.ql`. The fixture contains the decisive upstream positives and local near-miss controls. Despite its legacy filename, `positive.py` is an implicit-repeat control: its single `consume(1)` statement is excluded by the upstream query's `implicit_repeat` predicate and is expected to remain clean. `near_miss.py` reads the loop target and is also expected to remain clean.

`underscore_names.py` covers a deliberate departure from CodeQL (#771): every name that starts with `_` is ignored, not only `_` and names that start with `__`. CodeQL would report `_key` and `_item` there. The near misses and positives there share the same loop bodies, so only the name decides. The bodies avoid literals: the engine also treats a longer body that has a literal and reads nothing that changes as an implicit repeat, and never reports it.

## Validation

- Engine: released Bifrost 0.16.0 (`policy-authoring.json`) and 0.17.4, with the same result on both.
- Run completion: `complete`.
- Command from this directory: `BIFROST_OPEN_PACKS_DISABLE=1 bifrost --root . --policy-file .bifrost/policies/unused-loop-variable.rqlp --no-builtin-policies --no-incremental --format json --fail-on never`.
- Expected findings:
- `upstream_test.py:6`
- `upstream_test.py:68`
- `upstream_test.py:74`
- `upstream_test.py:80`
- `upstream_test.py:108`
- `upstream_variables_test.py:135`
- `underscore_names.py:24`
- `underscore_names.py:31`
- `underscore_names.py:38`
- `near_miss.py` is clean, and so are the `_key`, `_item` and `_` loops in `underscore_names.py`.

The upstream source is from `github/codeql` at `ae741615f3e178ce61289a651790dc67fcc18e19`; its MIT attribution is retained in each source file and covered by `NOTICE.md` / `licenses/CodeQL-MIT.txt`.
