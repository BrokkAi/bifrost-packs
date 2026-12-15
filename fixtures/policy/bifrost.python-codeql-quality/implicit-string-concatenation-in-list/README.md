# Python `implicit-string-concatenation-in-list` fixture

Mirrors CodeQL `python/ql/src/Expressions/UnintentionalImplicitStringConcatenation.ql` at commit `ae741615f3e178ce61289a651790dc67fcc18e19`.

From Bifrost 0.17.0 the rule reports only strings concatenated on one line. The engine no longer proves a concatenation whose parts are on separate lines, or one grouped in parentheses, because those are often deliberate wraps (bifrost-dev#20542, #709). So 0.17.0 reports none of the upstream CodeQL cases, which are all split over lines. `local/same_line.py` holds the same-line positives and near misses.

## Validation

Released Bifrost 0.16.0 (build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`) and 0.17.0 (build identity `3613a7a03138a7d5a94f00d4daed4d5af57936b2`), with `BIFROST_OPEN_PACKS_DISABLE=1`, evaluation date 2026-12-15, policy hash `44ec32dda0bd53a62238c9e656abdd77174ba645cb822afe2072cc7da12657c0`. Both runs are `complete`.

| Location | 0.16.0 | 0.17.0 |
| --- | --- | --- |
| `local/same_line.py:6`, same line | finding (2 literal anchors) | finding |
| `local/same_line.py:10`, same line | finding (2 literal anchors) | finding |
| `local/same_line.py:22`, parenthesized group | finding (2 literal anchors) | none |
| `local/same_line.py:14`, `:18`, `:26`, commas, `+` and outside a list | none | none |
| `upstream/Expressions/strings/test.py`, 4 concatenations split over lines | 8 literal anchors | none |
| Total | 14 | 2 |

0.16.0 anchors one finding on each literal of a concatenation; 0.17.0 anchors one finding on the group.

## Upstream CodeQL test gate

The fixture includes 1 Python source file(s) from `github/codeql/python/ql/test/query-tests/Expressions/strings` at `ae741615f3e178ce61289a651790dc67fcc18e19`. Each source file retains its full test content and starts with the pinned GitHub CodeQL path and MIT attribution. The unmarked examples in those same sources are the near misses.

Upstream comparison on 0.16.0: expected 4; actual 4 expected concatenation spans; 8 literal anchors (at least two within each expected span); false positives 0; misses 0; completion `complete`. On 0.17.0 all 4 are misses by design, with no false positives.

Upstream positive locations after the attribution headers, reported on 0.16.0 only:

- `upstream/Expressions/strings/test.py:19`
- `upstream/Expressions/strings/test.py:20`
- `upstream/Expressions/strings/test.py:25`
- `upstream/Expressions/strings/test.py:26`
- `upstream/Expressions/strings/test.py:35`
- `upstream/Expressions/strings/test.py:36`
- `upstream/Expressions/strings/test.py:37`
- `upstream/Expressions/strings/test.py:38`
