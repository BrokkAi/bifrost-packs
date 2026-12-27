# Python `local-shadows-global` fixture

Based on CodeQL `python/ql/src/Variables/ShadowGlobal.ql` from commit `ae741615f3e178ce61289a651790dc67fcc18e19`, and narrower than it on purpose.

CodeQL reports every local variable that shares its name with a module variable. Most of those are correct code. This rule reports only a local assignment that nothing reads, when the module assigns the same name: the assignment does nothing, and the usual cause is a missing `global`.

| File | Expected findings | Near misses |
| --- | --- | --- |
| `forgotten_global.py` | 11, 12, 17, 22 | a local that is returned (#773), a declared `global`, a local read by a closure, a partly used tuple, `locals()`, a loop target, a parameter, and an unread local named like a function |
| `positive.py` | none | a local that is returned. CodeQL and the rule before #773 report it. |
| `near_miss.py` | none | a local with its own name |
| `upstream_variables_test.py` | none | CodeQL reports line 16, where a local that is returned shares its name with a function |

Validation, on the released Bifrost 0.16.0 and 0.17.4: both runs end **complete** with exactly these findings. No semantic models are needed.

Known limit: `counter = counter + 1` without `global` is not reported, because it reads the unbound local.

The upstream source is from `github/codeql` at `ae741615f3e178ce61289a651790dc67fcc18e19`; its MIT attribution is retained in each source file and covered by `NOTICE.md` / `licenses/CodeQL-MIT.txt`.
