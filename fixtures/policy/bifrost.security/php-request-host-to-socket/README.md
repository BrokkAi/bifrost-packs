# PHP request value that chooses a socket host fixture

Qualifies `bifrost.security.php.request-host-to-socket` for the
runtime-version-independent part of BrokkAi/bifrost-packs#314 (CVE-2025-1220,
[GHSA-3cr5-j632-f35r](https://github.com/php/php-src/security/advisories/GHSA-3cr5-j632-f35r)).
The sources are `$_GET`, `$_POST`, `$_REQUEST` and `$_COOKIE`. The sinks are the
host of `fsockopen` and the address of `stream_socket_client`. `parse_url` and
the socket functions can read a different host from the same text, so a comparison
of the `parse_url` result is not a sanitizer. The null-byte bug itself needs PHP
runtime version evidence and is not covered.

Each case directory is its own workspace with `.php-version` 8.4.0 and the
policy. `bifrost.php-network-summaries` (`semantic-packs/php/network/`) comes
from the native bundle.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive-direct` | the request value directly, after `ssl://`, through `trim`, inside a `tcp://` address, as a named `address:` | 5 definite (lines 5, 10, 15, 20, 25), `proven_by_summary` |
| `positive-parse-url-check` | a connection after a comparison of the `parse_url` host, after an early return on it, and in a helper without a check | 3 definite (lines 7, 18, 28), `inconclusive`: a host in a variable is also undecided |
| `possible-error-arguments` | both functions with `$errno`, `$errstr` and a timeout | 2 possible (lines 5, 10), `inconclusive`: calls with by-reference arguments have no reviewed summary (bifrost-dev#19233) |
| `near-miss` | a fixed host, a fixed address, a request value that doesn't reach the call, a project method and a namespaced function with the sink names | 0, `proven_by_summary` |
| `near-miss-chosen-by-request` | a request value that only picks one of two fixed hosts | 0, `complete` |
| `unknown-allowlist` | `in_array` before and around the call, a direct comparison of the host, one after `strtolower`, a map key check, a comparison in parentheses, a short constant and its qualified form, a `match`, a project `is_allowed_host` function | 0, `inconclusive`: each of the 10 calls is undecided |
| `unknown-allowlist-in-caller` | the list check is in the caller and the connection in a helper | 0, `inconclusive`: 1 undecided call |
| `unknown-host` | a property that another method fills from `$_POST`, a configuration element, `getenv`, `gethostbyname` of a fixed and of a request value, a fixed map, an `(int)` cast of the port | 0, `inconclusive`: a gap on each of the 7 calls |
| `unknown-file-scope` | the connection at file scope | 0, `inconclusive`: the engine doesn't analyze PHP file-scope code (bifrost-dev#21540) |

A correct allowlist must not be reported, and the engine can't prove PHP guards
yet (bifrost-dev#21539). So a function that contains something that looks like a
fixed-list check is never reported and its calls stay undecided. A direct
comparison of a `parse_url` result is the exception: it doesn't count as a check
here. The `unknown-` cases also contain real vulnerabilities, such as `connect`
after `save`. They pin that the engine says it can't decide them.

## Validation

Same engine, bundle and settings as
[`php-request-url-to-stream-open`](../php-request-url-to-stream-open/README.md#validation).
Every case matches the table.

Comparison runs on the same engine, made with a workspace copy of the summary
pack:

- With the unchanged `packs/v0.22.0` bundle, and with `bifrost.php-builtin`
  2026.12.13, `positive-direct` has the same five definite findings. The
  unchanged bundle also gives the same `near-miss` result. This policy does not
  need a newer builtin pack.
- Without `bifrost.php-network-summaries`, `positive-direct` is inconclusive with
  its five findings as possible.
- `bifrost.security.php.request-url-to-stream-open` reports nothing on
  `positive-direct`, and this policy reports nothing on that policy's.

## Known limits

- A call that passes `$errno` and `$errstr`, the usual form of `fsockopen`, gets a
  possible finding, not a definite one.
- A function with any check that looks like a fixed list is never reported, also
  when the check is wrong or guards another value.
- A cast to a number is not reported when it is in a variable or in a
  `stream_socket_client` address, although it can complete an IP address. Those
  calls stay undecided.
- A host in a variable, constant, property, array element or call result always
  leaves the run inconclusive, also when it is safe.
- `pfsockopen`, `socket_connect`, `stream_socket_server`, cURL and framework
  clients are not sinks. The port of `fsockopen` is not a sink either. Framework
  request objects and `filter_input` are not sources.
