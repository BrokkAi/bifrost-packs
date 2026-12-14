# PHP curl TLS verification fixture

Qualifies `bifrost.security.php.curl-tls-verification-disabled` for
BrokkAi/bifrost-packs#512 (CWE-295). The rule reports `curl_setopt` and
`curl_setopt_array` calls that set `CURLOPT_SSL_VERIFYPEER` or
`CURLOPT_SSL_VERIFYHOST` to a literal value that turns the check off.

Each case directory is its own workspace with the policy. There is no
`.php-version` file and no semantic model, because the rule needs neither.

## What each value does

Checked with PHP 8.5.9 and libcurl 8.21.0 against a local server with a self-signed
certificate, and in the curl documentation.

| Option | Check off (reported) | Check on (near miss) |
| --- | --- | --- |
| `CURLOPT_SSL_VERIFYPEER` | `false`, `null`, 0, `'0'`, `''`, and any word, even `'true'`, because PHP converts it to 0 | `true`, 1, 2, `'1'` |
| `CURLOPT_SSL_VERIFYHOST` | the same | 2, `'2'`, and also 1 and `true` |

`CURLOPT_SSL_VERIFYHOST` set to 1 looks like a weaker check, and the issue text
lists it as unsafe. It isn't: libcurl 7.28.1 to 7.65.3 refuses the value and keeps
the default 2, and 7.66.0 and later treat 1 like 2. Only 7.28.0 and earlier (2012)
accepted any name. `CURLOPT_PINNEDPUBLICKEY` is checked even when both options are
off, so an option array with a literal pin is a near miss.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive` | off values as `false`, `FALSE`, 0, `'0'`, `null` and `'true'`; `\curl_setopt` with `\CURLOPT_…`; named arguments; short and long option arrays; in a closure that uses `$this`; after another option; at file scope | 13 definite (`Client.php` 15, 16, 22, 23, 24, 25, 30, 36, 48, 58; `legacy.php` 4, 6, 8), `complete` |
| `near-miss` | on values, `CURLOPT_SSL_VERIFYHOST` 1 and `true`, other options set to `false`, an array with a computed URL, header and callback, the option only in a comment and a string, a pinned key, methods named `curl_setopt` | 0, `complete` |
| `unknown-options` | value in a variable, a ternary or a constant; option in a variable, in a project constant or as the number 64; options in a variable, `$options + […]`, `...$options`; an off value that `...$overrides`, a computed key or a later duplicate key can set again; `...$overrides` before an off value, which can add a pin; a pin in a variable; an unpacked call, `curl_setopt(...)`, `Curl_Setopt` | 0, `inconclusive`: a gap on each of the 18 calls (`app.php` 7, 8, 9, 14, 15, 20, 21, 22, 23, 28, 33, 34, 35, 40, 41, 42, 43, 44) |
| `unknown-same-name` | a function `App\Support\curl_setopt` that forces the check on, and an import of it | 2 findings that are wrong (`functions.php` 12, `imports.php` 9), `inconclusive`: gaps on the declaration (`functions.php` 5), the computed call in it (7) and the import (`imports.php` 5) |

`unknown-same-name` pins a limit, not wanted behavior. The rule can't tell the
project's own function from the builtin, so it reports the call and says the run is
inconclusive. The exact forms lose real findings on 0.16.0 (bifrost-dev#21606,
bifrost-dev#21540); see `../php-unserialize-without-allowed-classes/README.md`.

## Validation

Released Bifrost 0.16.0 (`bifrost-v0.16.0-aarch64-apple-darwin`, archive SHA-256
`2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`, build identity
`e9c1103f2e2af93cd645de4d832b74bd80131016`) with `--no-builtin-policies
--no-incremental`. Every case matches the table, with the same result on three
setups: the native bundle of `packs/v0.23.0`, that bundle with
`bifrost.php-builtin` 2026.12.15 from the released 0.15.5 producer (which adds the
curl stubs), and no semantic pack at all.

Real projects, compared with a list of calls from PHP's own tokenizer:

| Project | Calls | Reported | Undecided |
| --- | --- | --- | --- |
| WordPress `e9b95eb` | 77 | 3, in `Requests/src/Transport/Curl.php` 195, 196, 203 | 3 |
| Dolibarr `c74827d4` | 89 | 1, in vendored Restler, `Resources.php` 926 | 13 |
| Matomo `7469167` | 109 | 0 | 4 |
| OpenCart `68eab19` | 85 | 0 | 1 |
| symfony `4adfb2f4` | 30 | 0 | 1 |
| mantisbt `88b9731` | 1 | 0 | 1 |
| laravel/framework `c3c65df` | 0 | 0 | 0 |

"Undecided" counts calls with a gap. Dolibarr was run without the font tables of
its vendored TCPDF, because those 31 oversized files fill the report's list of gaps.

All four findings turn the check off. WordPress does it when its caller passes
`verify => false`. No other call has a literal off value, and the undecided calls
take the value, option or array from a variable. Four findings in seven projects is
quiet, so the rule runs by default.

The rule also reports the public pre-fix code from the issue:
`czim/file-handling`, `src/Support/Download/UrlDownloader.php` line 74, before commit
`c70166aa89`.

## Known limits

- Comments inside a call aren't parsed. `curl_setopt /* … */ (…)` is silent,
  and a comment next to a key, `=>` or an argument can hide what the rule looks for
  there, so the result can be wrong either way. An off value with
  a later duplicate key written `CURLOPT_SSL_VERIFYPEER /* … */ => true` is reported,
  for example.
- `CURLOPT_PROXY_SSL_VERIFYPEER`, `CURLOPT_DOH_SSL_VERIFYPEER` and their host
  options are silent. So are wrappers such as Guzzle's `'verify' => false`.
- A project's own constant named `CURLOPT_…`, such as `const CURLOPT_CHECK =
  CURLOPT_SSL_VERIFYPEER`, is taken for PHP's option, so the call is silent. A query
  for such declarations also marks every file that the PHP parser can't fully read:
  it made laravel/framework inconclusive, and no project here declares one.
- An options array built before the call is undecided, even when it turns the checks
  off a few lines earlier.
- A pin set in a separate `curl_setopt` call isn't seen, so the call that turns the
  peer check off is still reported.
- Spellings other than `curl_setopt`, `Curl_Setopt`, `Curl_setopt` and `CURL_SETOPT`
  (and the same for the array form) are silent. A
  query for any letter case also marks every file that the PHP parser can't fully read
  (it made laravel/framework inconclusive).
