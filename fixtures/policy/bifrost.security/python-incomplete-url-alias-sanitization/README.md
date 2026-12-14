# Python Incomplete URL Substring Sanitization Through A Local Variable

These fixtures are for `bifrost.security.python.incomplete-url-alias-sanitization`
(#663), the opt-in companion of `incomplete-url-substring-sanitization`. The
companion reports a local that is assigned a URL or host and then checked with a
host literal, such as `h = request.get_host(); h.endswith("example.com")`.

The flow comes from the engine's reaching definitions, so a reassignment before
the check ends it and a value assigned on one branch is enough. The two rules
never report the same check: this one needs a checked name without URL
vocabulary, the other one needs a name with it.

Semantic models: none.

## Validation

Released Bifrost 0.16.0 (build identity
`e9c1103f2e2af93cd645de4d832b74bd80131016`) with the `packs/v0.22.0` bundle,
evaluation date 2026-12-14, policy hash
`3d94c2b08688c5859e0ebce27954f89e91faae59b11f96e10d6b15140283c3b3`.

| Case | Run | Result |
| --- | --- | --- |
| `positive` | inconclusive | 19 definite findings: `checks.py:8, 13, 18, 23, 33, 38, 43, 48, 53, 58, 63, 68, 73, 78` (two), and `86, 91, 96, 103` |
| `near-miss` | complete | 0 findings: boundary-aware suffix, exact host, allowlist, split labels, collected hosts, full scheme prefix, reassignment before the check, check before the assignment, another local, values that are not URLs, a non-literal suffix, and a name the other rule reports |
| `not-covered` | inconclusive | 0 findings, see below |

The positive run is inconclusive because 0.16.0 reports a gap in property flow
for functions that read a field of a call result, although the rule asks only
for flow of locals (bifrost-dev#21567). The findings stay definite.

## Known limits

`not-covered` holds the shapes the rule misses (#694): module-level code, a
local read in a closure, a walrus assignment, a second local made from the
first, and a value passed to a helper as a parameter. Only the module-level code
makes this run inconclusive. The other shapes are silent, so a complete run doesn't rule them out.

Run from a case directory:

```console
bifrost --root . --policy-file .bifrost/policies/incomplete-url-alias-sanitization.rqlp --no-builtin-policies --format json --evaluation-date 2026-12-14
```
