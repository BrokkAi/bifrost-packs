# PHP request value that chooses a fetched URL fixture

Qualifies `bifrost.security.php.request-url-to-stream-open` for the
runtime-version-independent part of BrokkAi/bifrost-packs#309 (CVE-2024-5458,
[GHSA-w8qr-v226-r27w](https://github.com/php/php-src/security/advisories/GHSA-w8qr-v226-r27w)).
The sources are `$_GET`, `$_POST`, `$_REQUEST` and `$_COOKIE`. The sinks are the
file name or URL of `file_get_contents` and `fopen`. `FILTER_VALIDATE_URL` only
checks the syntax of a URL, so it is not a sanitizer on any PHP version. The
filter bug itself needs PHP runtime version evidence and is not covered.

Each case directory is its own workspace with `.php-version` 8.4.0 and the
policy. `bifrost.php-network-summaries` (`semantic-packs/php/network/`) and
`bifrost.php-xml-summaries` (`semantic-packs/php/xml/`), which models
`file_get_contents`, come from the native bundle.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive-direct` | the request value directly, through `trim`, as a named `filename:`, inside a local path, and in `fopen` | 5 definite (lines 5, 10, 15, 20, 27), `proven_by_summary` |
| `positive-validated-url` | the value after `FILTER_VALIDATE_URL`: the filtered result, a strict check, an early return, an assignment in the condition, a call behind a request method check, a fetch in a helper, and a check against `FALSE` | 7 definite (lines 6, 13, 24, 30, 40, 50, 58), `inconclusive`: a URL in a variable is also undecided |
| `near-miss` | a fixed URL, a shipped file, `php://input`, a request value that doesn't reach the call, a project method and a namespaced function with the sink names | 0, `proven_by_summary` |
| `near-miss-chosen-by-request` | a request value that only picks one of two fixed URLs | 0, `complete` |
| `unknown-allowlist` | a host list, scheme and host comparisons, a compared `parse_url` result in both orders, a fixed prefix, a `switch`, a comparison in parentheses, a short constant, a class constant, a project `isAllowed` method | 0, `inconclusive`: each of the 10 calls is undecided |
| `unknown-allowlist-in-caller` | the list check is in the caller and the fetch in a helper | 0, `inconclusive`: 1 undecided call |
| `unknown-location` | a property that another method fills from `$_POST`, a project rewrite function, a fixed map, a configuration element, `getenv`, an `(int)` cast in the call and before it, `FILTER_VALIDATE_INT` | 0, `inconclusive`: a gap on each of the 8 calls |
| `unknown-filter-options` | `filter_var` with a third argument: flags, and a `default` that is a request value | 0, `inconclusive`: a gap on each of the 2 calls, because the options can supply the result or a callback |
| `unknown-file-scope` | the validated fetch at file scope | 0, `inconclusive`: the engine doesn't analyze PHP file-scope code (bifrost-dev#21540) |

A correct allowlist must not be reported, and the engine can't prove PHP guards
yet (bifrost-dev#21539). So a function that contains something that looks like a
fixed-list check is never reported and its calls stay undecided. The `unknown-`
cases also contain real vulnerabilities, such as `load` after `save`. They pin
that the engine says it can't decide them.

## Validation

Bifrost `v0.16.0` (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`, archive
SHA-256 `2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`,
build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`), evaluation date
`2026-12-14`, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off` and a fresh cache per run.

The bundle holds the packs that `packs/v0.23.0` delivers: the `packs/v0.22.0`
native bundle (`bifrost.public.packs-0.22.0-native.tar.gz`, SHA-256
`8b43a6a4b83742225b50ee4845890bf7cb7aa23b838345845b1612173d93b36a`) with
`bifrost.php-builtin` 2026.12.14 (shard
`68bb147728db1779c5290b343f98ade296538ebdf04c9c0f12db1855d8c90122`),
`bifrost.php-xml-summaries` 0.3.0 and `bifrost.php-network-summaries` 0.2.0. The
released `bifrost-semantic-pack` 0.15.5 (archive SHA-256
`5d14ed6bb2d35c6804817527d8ece3223d2ee282ec01244e0947e6c10837f76d`) generated
them in linux/amd64 Docker. The workspaces hold no copy of the summary packs, so
the cases test the delivered ones. Every case matches the table.

Comparison runs on the same engine, made with workspace copies of the two
summary packs:

- With the unchanged `packs/v0.22.0` bundle, or with `bifrost.php-builtin`
  2026.12.13, `positive-direct` is inconclusive with its five findings as
  possible: `filter_var` in the sanitizer does not resolve. With the unchanged
  bundle `near-miss` is inconclusive with none.
- Without the two summary packs, `positive-direct` is inconclusive with its five
  findings as possible.
- `bifrost.security.php.request-url-to-xml-loader` and
  `bifrost.security.php.request-host-to-socket` report nothing on
  `positive-direct`, and this policy reports nothing on `positive-simplexml` of
  that XML policy, so one call never gets two findings.
- The cases of `php-request-url-to-xml-loader`,
  `php-request-xml-external-entities` and
  `php-request-input-to-proc-open-command` give the same results with
  `bifrost.php-builtin` 2026.12.13 and 2026.12.14.

## Known limits

- A request value inside a URL with a fixed host, or a local path, is reported,
  although the client can then change only the path, query or file.
- A function with any check that looks like a fixed list is never reported, also
  when the check is wrong or guards another value. Most comparisons with a fixed
  text count. A plain comparison of a `$_SERVER` element, such as the request
  method, does not.
- The result of `filter_var` with a third argument is not followed, also when that
  argument is only a flag. A fetch of the original value after such a check is
  still reported as possible.
- Numeric filters and casts are never reported, although a number can be a whole
  or partial IP address. Those calls stay undecided.
- A location in a variable, constant, property, array element or call result
  always leaves the run inconclusive, also when it is safe.
- `copy`, `readfile`, `file`, cURL, `SplFileObject` and framework HTTP clients are
  not sinks. Framework request objects and `filter_input` are not sources.
