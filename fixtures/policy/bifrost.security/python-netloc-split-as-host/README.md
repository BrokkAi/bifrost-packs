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
  a URL with userinfo, and correct code such as `hostname` or an `@` check is not
  reported.

## Validation

Released Bifrost 0.16.0 (build identity
`e9c1103f2e2af93cd645de4d832b74bd80131016`), no semantic pack bundle, evaluation
date 2026-12-14, policy hash
`67be54f2045c7bcc9672b8b871a1b4ddbe848e7b255c286f2677d973896199d7`.

| Case | Run | Result |
| --- | --- | --- |
| `positive` | complete | 17 definite findings: `hosts.py:9, 14, 20, 26, 33, 39, 44, 50, 56, 64, 69, 76, 84, 88, 93, 100, 104`. Lines 77 and 94 take the port and are not reported |
| `class-attribute` | inconclusive | 1 definite finding: `hosts.py:9`. The method itself doesn't call `urlparse`, so the line is also listed as undecided |
| `near-miss` | complete | 0 findings: `hostname`, `split(".")`, port only, userinfo rejected or removed, another attribute or value, a same-named method |
| `unknown` | inconclusive | 0 findings, undecided at `hosts.py:7` (yarl `authority`), `15` (an unrelated class with a `netloc`), `19` and `29` (a `netloc` parameter), `24` (yarl `raw_authority`) and `38` (a `urlparse` method of an unrelated class) |
| `not-covered` | complete | 1 wrong finding: `hosts.py:30`. The other shapes are silent, see below |

The five cases give the same results on Bifrost 0.17.0.

The policy also ran on real projects with 0.16.0. Every finding was read, and each
one takes the wrong host for a URL with userinfo. Twenty-one projects were
picked by searching public code for `netloc.split(":")[0]`.

| Projects | Findings |
| --- | --- |
| 21 picked projects, including swift, rengine-ng, CORScanner and petastorm | 44, at least one in each; one run is inconclusive at a netloc from a parameter |
| requests 2.32.3 | 1: `src/requests/utils.py:242`, the line fixed for CVE-2024-47081 |
| crawl4ai | 6 |
| scrapy | 3, all in tests; also inconclusive at a netloc from a parameter in a test |
| sqlmap | 1; its sites that remove userinfo first are not reported |
| requests (current), flask, mail-parser, aiohttp, yarl, aiohue, urllib3, certbot, gpt-researcher, mitmproxy, pip | 0, complete |
| aliyun-oss-python-sdk, httpx | 0, inconclusive at a netloc from a parameter |
| celery | no result: Bifrost 0.16.0 stops on any structural Python rule (bifrost-dev#21684) |

## Known limits

`not-covered` holds shapes that are silent: `urlparse(url)[1]`, a walrus or
conditional assignment, an `@` check on another value in the same function, and an
unknown netloc in a function that also calls `urlparse` or `urlsplit`, unless it
is a parameter named `netloc`. An unknown
netloc outside a function is silent too. For module-level code an `@` check
anywhere in the file counts. A complete run doesn't rule these out.

It also holds one wrong finding: only the port is used, but the function reads
`[0]` of another value. BrokkAi/bifrost-packs#712 tracks that, the unrelated `@`
check and the unknown netloc.

Other URL libraries are not modelled. yarl's `authority` and `raw_authority` are
undecided in a function and silent in module-level code.

Run from a case directory:

```console
bifrost --root . --policy-file .bifrost/policies/netloc-split-as-host.rqlp --no-builtin-policies --format json --evaluation-date 2026-12-14
```
