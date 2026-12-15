# PHP request value that chooses a curl or get_headers URL fixture

Qualifies `bifrost.security.php.request-url-to-curl` for
BrokkAi/bifrost-packs#515 (CWE-918). The sources are `$_GET`, `$_POST`,
`$_REQUEST` and `$_COOKIE`. The sinks are the URL of `curl_init` and
`get_headers`, the value of `curl_setopt` with `CURLOPT_URL`, and a literal
options array of `curl_setopt_array` whose `CURLOPT_URL` entry is not a literal.
`FILTER_VALIDATE_URL` checks syntax only, so it is not a sanitizer.

Each case directory is its own workspace with `.php-version` 8.4.0 and the
policy. The curl declarations come from `bifrost.php-builtin` 2026.12.15, and
`bifrost.php-network-summaries` 0.3.0 models `curl_init`, `curl_exec` and
`get_headers`.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive` | the value in `curl_init`, through `trim`, after `FILTER_VALIDATE_URL`, as a named `url:`, in `get_headers` in a function and a method, in a function that also calls an unrelated `checkCode()` (the halcyon shape below), after a `(string)` cast, and with `(bool)` around the whole `get_headers` call | 9 definite (lines 5, 11, 17, 26, 32, 40, 46, 58, 64), `inconclusive`: the cast inside the call at line 58 is not modeled |
| `positive-curl-setopt` | the value in `curl_setopt($h, CURLOPT_URL, ...)` and in a `curl_setopt_array` `CURLOPT_URL` entry | 2 possible (lines 6, 13), `inconclusive`: `curl_setopt` changes the handle and has no summary |
| `near-miss` | a fixed URL, an `(int)` cast in the path, a request value that doesn't reach the call, and a project method named `curl_init` | 0, `proven_by_summary` |
| `near-miss-curl-options` | the value as `CURLOPT_USERAGENT`, and as `CURLOPT_POSTFIELDS` next to a literal `CURLOPT_URL` | 0, `inconclusive`: `curl_setopt` has no summary |
| `unknown-guard` | a `parse_url` host checked with `in_array`, a `str_starts_with` prefix, a `preg_match` scheme check, a `match` whose default arm keeps the request value, and a `switch` on the URL | 0, `inconclusive`: each guarded call is undecided |
| `unknown-file-scope` | a curl proxy at file scope | 0, `inconclusive`: the engine doesn't analyze PHP file-scope code (bifrost-dev#21540) |

With the guards taken out of the policy, the five calls of `unknown-guard` are
reported on 0.17.0 (lines 10, 20, 29, 39 and 48). The scheme check and the
`match` default arm are real vulnerabilities that the rule withholds.

## Validation

As for `php-request-value-to-file-path`: released Bifrost `v0.16.0` and `v0.17.0`,
evaluation date `2026-12-15`, CI's native bundle from `main` at `9db66b39`, and
workspace copies of `bifrost.php-file-summaries` 0.1.0 and
`bifrost.php-network-summaries` 0.3.0. Every case matches the table on both
releases.

Without the workspace copies (network summaries 0.2.0 from the bundle), the nine
`positive` findings are possible, `near-miss` is inconclusive with none, and the
other cases keep their results.

## Real projects

On Bifrost 0.17.0 with the same bundle and packs:

- [`TheEssem/halcyon@856d6531`](https://github.com/TheEssem/halcyon/blob/856d6531cc177e24f59307465478d2bcde60506f/unshorten.php#L27)
  (83 PHP files): 1 definite finding, `curl_init($_GET['url'])` in
  `checkRedirect()` of `unshorten.php`, a real SSRF; inconclusive elsewhere, 6 s
  of CPU. An earlier guard that took any call named `check...` as a check lost it,
  because the function calls `checkCode()`.
- [`WWBN/AVideo`](https://github.com/WWBN/AVideo) before `941decd6d1`, a subset of
  157 PHP files: 0 findings, inconclusive, 38 s of CPU. Its curl calls are in
  file-scope scripts (bifrost-dev#21540).

## Known limits

- A request value in the path or query of a fixed host is reported, although the
  client then chooses only part of the URL.
- In `curl_setopt_array`, a request value under another option is reported when
  the `CURLOPT_URL` entry is not a literal.
- A function with any check that looks like a fixed list or a URL check is never
  reported, also when the check is wrong. A call whose name has `check` counts
  only when a URL word follows (`checkUrl`, `check_host`).
- A request value compared with one fixed string is still reported.
- A checked value that a guarded function passes to a helper which makes the
  curl call is lost, not undecided, as in the released
  `request-url-to-stream-open`.
- `curl_setopt` and `curl_setopt_array` calls with named arguments are not
  matched.
- `file_get_contents` and `fopen` are reported by
  `bifrost.security.php.request-url-to-stream-open`, not here. `curl_multi`,
  handles kept in properties, Guzzle, Symfony HttpClient and framework request
  objects are not covered.
