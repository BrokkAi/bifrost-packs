# Python Host Taken From Netloc By Splitting At A Colon

These fixtures are for `bifrost.security.python.netloc-split-as-host`
(BrokkAi/bifrost-packs#425, CWE-20). The lead is requests CVE-2024-47081.

`netloc` is `[userinfo@]host[:port]`. `urlparse(url).netloc.split(":")[0]` is the
host only when the URL has no userinfo. For
`http://trusted.example:@attacker.example/` it is `trusted.example`, but the
request goes to `attacker.example`. Use `hostname`.

Semantic models: none.

## Design

- **Reports the split, not a later use.** In the projects below the host is often
  returned from a helper, stored, or put back into a URL. Following it to a
  comparison or lookup would drop those. The expression is wrong wherever the
  result is used as a host, and the fix is the same.
- **Ties the netloc to `urlparse` or `urlsplit` by name in the same function**, not
  with reaching definitions as `incomplete-url-alias-sanitization` does. After
  `if "@" in netloc: netloc = netloc.split("@", 1)[1]` the first definition still
  reaches the split on the other path, so flow alone would report correct code.
  It also doesn't cover module-level code.
- **A check for userinfo leaves the whole function out**: `"@" in`, `"@" not in`, a
  split, search or substitution on a string with `@`, or an `if` on `username` or
  `password`.
- **Runs by default.** Every finding in the projects below takes the wrong host for
  a URL with userinfo, and the 14 projects that were not picked for this pattern
  have none.

## Validation

Released Bifrost 0.16.0 (build identity
`e9c1103f2e2af93cd645de4d832b74bd80131016`), no semantic pack bundle, evaluation
date 2026-12-14, policy hash
`@@HASH@@`.

| Case | Run | Result |
| --- | --- | --- |
| `positive` | complete | 14 definite findings: `hosts.py:9, 14, 20, 26, 33, 39, 44, 50, 56, 64, 69, 76, 84, 88`. Line 77 takes the port and is not reported |
| `class-attribute` | inconclusive | 1 definite finding: `hosts.py:9`. The method itself doesn't call `urlparse`, so the line is also listed as undecided |
| `near-miss` | complete | 0 findings: `hostname`, `split(".")`, port only, userinfo rejected or removed, another attribute or value, a same-named method |
| `unknown` | inconclusive | 0 findings, undecided at `hosts.py:5` (yarl `authority`), `13` (an unrelated class with a `netloc`) and `17` (a parameter) |
| `not-covered` | complete | 0 findings, see below |

@@PROJECTS@@

## Known limits

`not-covered` holds shapes that are silent: `urlparse(url)[1]`, a walrus or
conditional assignment, an `@` check on another value in the same function, and an
unknown netloc in a function that also calls `urlparse` or `urlsplit`. An unknown
netloc outside a function is silent too. For module-level code an `@` check
anywhere in the file counts. A complete run doesn't rule these out.

Other URL libraries are not modelled. yarl's `authority` is undecided; its
`raw_authority` is silent.

Run from a case directory:

```console
bifrost --root . --policy-file .bifrost/policies/netloc-split-as-host.rqlp --no-builtin-policies --format json --evaluation-date 2026-12-14
```
