# Python `use-of-exit-or-quit` fixture

Mirrors CodeQL `python/ql/src/Statements/UseOfExit.ql` from commit `ae741615f3e178ce61289a651790dc67fcc18e19`.

Validated with the released Bifrost 0.16.0 and 0.17.4 `aarch64-apple-darwin` binaries on 2026-12-28. The policy fixture uses Python 3.12.0 and requires no semantic models. Both combined fixture runs are Complete with the same four findings: the three campaign positives and the one upstream positive. The upstream case has no false positives, false negatives, or abstentions.

Expected findings: `helper.py:2-3` (`exit()` and `quit()`) and `helper.py:11` (`quit(exit)`), once, at `quit`: the `exit` that is only passed on is not reported (#657). Near misses in this fixture stay clean: `helper.py:7` member call `api.exit()`; a separate shadowed-builtin control is typed Inconclusive with no finding.

## CodeQL upstream test gate

Includes all 1 Python source files from `github/codeql/python/ql/test/query-tests/Statements/exit` at `ae741615f3e178ce61289a651790dc67fcc18e19`. Each copied file starts with its upstream path and `MIT License, Copyright GitHub, Inc.` attribution. Compare `UseOfExit.expected` (CodeQL upstream expected alerts): 1 expected rows; pinned Bifrost produced 1; FP 0, FN 0, abstentions 0; completion complete. Raw command, JSON, and comparison are in the parent handback report artifacts.
