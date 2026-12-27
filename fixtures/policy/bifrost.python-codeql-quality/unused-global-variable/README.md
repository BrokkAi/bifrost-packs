# Python `unused-global-variable` fixture

Based on CodeQL `python/ql/src/Variables/UnusedModuleVariable.ql` from commit `ae741615f3e178ce61289a651790dc67fcc18e19`.

The rule reports a module-level assignment to a name that nothing reads, when the name starts with an underscore or the module's `__all__` leaves it out. A public name in a module without `__all__` is part of its interface, so it is not reported.

| File | Expected findings | Near misses |
| --- | --- | --- |
| `helper.py` | 1 | a private name that a function reads |
| `exports.py` | 12, 13, 14 (twice) | `__all__` itself, the names it lists, `__version__`, and names another module reads or imports |
| `private_names.py` | 5, 7 | a public name; a private name read by a function or method above its assignment, spelled in a string, used in a string annotation, partly unpacked, renamed on import, or read as an attribute |
| `computed_all.py` | none | `__all__` built with `+=` from a comprehension |
| `extended_all.py` | none | `__all__` extended through a call |
| `dynamic_names.py` | none | a module that looks names up with `globals()` |
| `typed_strings.py` | none | an alias used only inside `"Optional[_Key]"` |

Validation, on the released Bifrost 0.16.0 and 0.17.4: both runs end **complete** with exactly these findings and the upstream ones below. No semantic models are needed.

Until #772, `helper.py` held `unused_global = 1` and the rule reported it. That is a public name in a module without `__all__`, so it is now left out on purpose, as CodeQL does.

One limit can add a false finding: `__all__[0] = name` is not seen as a change of `__all__`.

Known limits, which cost findings and not precision:
- `private_names.py:6` is overwritten before any read. The assignment that replaces it is reported, and it is not.
- A dead redefinition of a name that is read elsewhere is not reported. `definition_is_unused` is also true for a name that only functions above the assignment read ([bifrost-dev#23542](https://github.com/BrokkAi/bifrost-dev/issues/23542)), so the rule also asks that the name has no read at all.
- `_T = TypeVar("_T")` spells its own name, so it is never reported.
- An attribute or import of the same name anywhere in the workspace hides the finding.

## CodeQL upstream test gate

Includes all 4 Python source files from `github/codeql/python/ql/test/query-tests/Variables/unused` at `ae741615f3e178ce61289a651790dc67fcc18e19`. Each copied file starts with its upstream path and `MIT License, Copyright GitHub, Inc.` attribution. `UnusedModuleVariable.expected` has 6 rows. The rule reports 4, in `variables_test.py` at lines 50, 51 and 88 (twice), and no others. It misses line 88 `c` and line 102 `glob_var`, through the second limit above.
