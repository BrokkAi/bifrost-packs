# PHP stream context TLS verification fixture

Qualifies `bifrost.security.php.stream-tls-verification-disabled` for
BrokkAi/bifrost-packs#512 (CWE-295). The rule reports a `stream_context_create` call
whose literal `ssl` options turn off `verify_peer` or `verify_peer_name`, or turn on
`allow_self_signed`.

Each case directory is its own workspace with the policy. There is no
`.php-version` file and no semantic model, because the rule needs neither.

## What each value does

Checked with PHP 8.5.9 against a local server with a self-signed certificate, and in
the PHP manual. The options follow PHP's boolean rules: `false`, `null`, 0, `''`,
`'0'` and `[]` are false, and every other literal is true. So `'false'` keeps
`verify_peer` on, and it turns `allow_self_signed` on. `allow_self_signed` accepts
any self-signed certificate, also when `cafile` names another CA. `peer_fingerprint`
is checked even with `verify_peer` off, and PHP refuses the connection when it is
empty (`[]` or `''`).

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive` | `verify_peer` and `verify_peer_name` off in short and long arrays, as `false`, 0, `''` and `null`; `allow_self_signed` as `true` and `'false'`; named `options:`; next to a second argument; in a closure that uses `$this`; after another option; at file scope | 8 definite (`Feed.php` 11, 17, 29, 34, 39, 46; `legacy.php` 2, 4), `complete` |
| `near-miss` | secure values, `verify_peer` as `'false'`, only `http` options with computed headers, no options, `null` and `[]`, a literal `peer_fingerprint`, the option only in a comment and a string, a method named `stream_context_create` | 0, `complete` |
| `unknown-options` | a value, the `ssl` entry, the wrapper name, all options or the second argument in a variable; `...$ssl`; `[…] + $options`; an off value that `...$overrides`, a computed key, a later duplicate key or the second argument can set again; `...$overrides` before an off value, which can add a fingerprint; options only in the second argument, also when it is named or a union of arrays; a fingerprint in a variable; `verify_peer` off next to `local_cert`, which is often a server; `stream_context_create(...)`; `STREAM_CONTEXT_CREATE` | 0, `inconclusive`: a gap on each of the 22 calls (`app.php` 6 to 13, 19, 24, 29, 34, 40, 41, 42 to 49) |
| `unknown-same-name` | a function `App\Support\stream_context_create` that removes the option | 1 finding that is wrong (`functions.php` 13), `inconclusive`: gaps on the declaration (5) and the computed call in it (8) |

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
| symfony `4adfb2f4` | 16 | 0 | 6 |
| WordPress `e9b95eb` | 4 | 0 | 2 |
| Dolibarr `c74827d4` | 4 | 0 | 3 |
| OpenCart `68eab19` | 3 | 0 | 1 |
| Matomo `7469167` | 1 | 0 | 1 |
| laravel/framework `c3c65df` | 1 | 0 | 0 |
| mantisbt `88b9731` | 0 | 0 | 0 |

"Undecided" counts calls with a gap. Dolibarr was run without the font tables of
its vendored TCPDF, because those 31 oversized files fill the report's list of gaps.

No call in these projects has a literal off value, so there is nothing the rule
missed. Each undecided call takes options from a variable. The rule is quiet and a
finding needs a literal that turns the check off, so it runs by default.

## Known limits

- Comments inside a call aren't parsed. `stream_context_create /* … */ (…)` is silent,
  and a comment next to a key, `=>` or an argument can hide what the rule looks for
  there, so the result can be wrong either way. An off value with a
  later duplicate key written `'verify_peer' /* … */ => true` is reported, for example.
- `stream_context_set_option`, `stream_context_set_options`,
  `stream_context_set_default` and `stream_context_set_params` are silent.
- An off value under `options` in the second argument is undecided, not reported.
- Options for `SoapClient` or a framework's HTTP client are silent unless the code
  itself calls `stream_context_create`.
- Spellings other than `stream_context_create`, `Stream_Context_Create`,
  `Stream_context_create` and `STREAM_CONTEXT_CREATE` are silent. A
  query for any letter case also marks every file that the PHP parser can't fully read
  (it made laravel/framework inconclusive).
