# Python comparison-using-is fixture

Mirrors CodeQL query python/ql/src/Expressions/IncorrectComparisonUsingIs.ql at pinned CodeQL commit ae741615f3e178ce61289a651790dc67fcc18e19.

Validated with a Bifrost 0.12.0 development build (`bifrost --build-identity` prints a61cdcc7ea892570a3f99c6be1981442f22a6140), evaluation date 2026-10-08. No semantic model is required.

Expected findings: lib.py:11, lib.py:12, upstream_codeql.py:8, upstream_codeql.py:26, upstream_codeql.py:27. The campaign-only fixture completed completely before the upstream excerpt was added; the combined gate fixture completion is recorded below.

Near misses: Identity-only classes, mixed value-equality and identity-only operands, None singleton identity, and the empty tuple `()` at upstream_codeql.py:20.

## Upstream CodeQL test evidence

Added upstream excerpt from `github/codeql/python/ql/test/query-tests/Expressions/eq/expressions_test.py` at `ae741615f3e178ce61289a651790dc67fcc18e19` in `upstream_codeql.py`, with the source license header. Original decisive source lines: 44-47, 49-52, 69-72.


### Required upstream-test gate result

Upstream case `Expressions/eq/IncorrectComparisonUsingIs.expected`: 1 CodeQL rows, 1 Bifrost rows, FP=0, FN=0, abstentions=0; completion `inconclusive`. The interned-string, empty-tuple, and small-integer near misses at upstream lines 51, 71, and 72 are excluded; the expected positive at line 46 remains.

### Non-empty tuple positives

`upstream_codeql.py:26` (`arg is (1,)`) and `upstream_codeql.py:27` (`(1,) is arg`) are Bifrost additions after the upstream excerpt. CodeQL treats only the empty tuple `()` as interned, so identity comparison with a non-empty tuple literal stays reported. The policy recognizes the empty tuple by the source text of the `tuple_literal` node: `()` with only whitespace, comments, or backslash line continuations inside.

Validated with released Bifrost 0.16.0 (build identity e9c1103f2e2af93cd645de4d832b74bd80131016), 0.17.2, and 0.17.4: each reports lib.py:11, lib.py:12, upstream_codeql.py:8, upstream_codeql.py:26, and upstream_codeql.py:27, and excludes upstream_codeql.py:20 and 21. Completion is `inconclusive` on all three, for the same unresolved operand classes as before this change; the tuple exclusion adds no diagnostics.
