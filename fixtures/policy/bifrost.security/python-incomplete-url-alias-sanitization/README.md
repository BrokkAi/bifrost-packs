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
`e9c1103f2e2af93cd645de4d832b74bd80131016`) and 0.17.0 (build identity
`3613a7a03138a7d5a94f00d4daed4d5af57936b2`) with the `packs/v0.23.0` bundle,
evaluation date 2026-12-14, policy hash
`6f1f1c39f94de091bb58add01432d9fb421a56b3c78a1b7389ec6f5e873901ed`. Both
versions give the same result.

| Case | Run | Result |
| --- | --- | --- |
| `positive` | inconclusive | 17 definite findings: `checks.py:8, 13, 18, 23, 38, 43, 48, 53, 58, 63, 68, 73, 78` (two), and `91, 96, 103`; 2 possible findings: `checks.py:33, 86` |
| `near-miss` | complete | 0 findings: boundary-aware suffix, exact host, allowlist, split labels, collected hosts, full scheme prefix, reassignment before the check, check before the assignment, another local, values that are not URLs, a non-literal suffix, and a name the other rule reports |
| `not-covered` | inconclusive | 0 findings, see below |

The two possible findings check a local that holds the URL or host on only some
paths. Without `treat-may-as-finding` in the policy, 0.17.0 withholds them and
0.16.0 calls them definite (#708).

The positive run is inconclusive because both versions report a gap in property flow
for functions that read a field of a call result, although the rule asks only
for flow of locals (bifrost-dev#21567). It does not lower the certainty of the findings.

## Known limits

`not-covered` holds the shapes the rule misses (#694): module-level code, a
local read in a closure, a walrus assignment, a second local made from the
first, and a value passed to a helper as a parameter. Only the module-level code
makes this run inconclusive. The other shapes are silent, so a complete run doesn't rule them out.

Run from a case directory:

```console
bifrost --root . --policy-file .bifrost/policies/incomplete-url-alias-sanitization.rqlp --no-builtin-policies --format json --evaluation-date 2026-12-14
```
