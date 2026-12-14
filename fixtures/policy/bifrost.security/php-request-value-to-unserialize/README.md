
# PHP request value to unserialize fixture

Qualifies `bifrost.security.php.request-value-to-unserialize` for
BrokkAi/bifrost-packs#502 (CWE-502). The sources are `$_GET`, `$_POST`,
`$_REQUEST`, `$_COOKIE` and `file_get_contents('php://input')`. The sink is the
data argument of `unserialize`.

Each case directory is its own workspace with `.php-version` 8.4.0 and the
policy. `bifrost.php-data-summaries` (`semantic-packs/php/data/`) and
`bifrost.php-xml-summaries`, which models `file_get_contents`, come from the
native bundle.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive-direct` | a cookie through `base64_decode`, a form value through `urldecode` and `stripslashes`, the request body as a named `data:`, and a value passed to a helper | 4 definite (lines 4, 11, 16, 26), `proven_by_summary` |
| `positive-allowed-classes-false` | `['allowed_classes' => false]` and a class list | 2 definite (lines 5, 10), `inconclusive`: the engine doesn't resolve the class constant in the list |
| `near-miss` | `json_decode` of the cookie, constant data, a database column | 0, `proven_by_summary` |
| `unknown-integrity-check` | `hash_equals` with `hash_hmac` before the call, an `md5` comparison of the body | 0, `inconclusive`: both calls are undecided |
| `unknown-integrity-check-in-caller` | the signature check is in the caller and `unserialize` in a helper | 0, `inconclusive` |
| `unknown-compressed` | `gzuncompress` on the path | 0, `inconclusive`: the function has no declaration |
| `unknown-file-scope` | the call at file scope | 0, `inconclusive`: the engine doesn't analyze PHP file-scope code (bifrost-dev#21540) |

A correct signature check must not be reported, and the engine can't prove PHP
guards yet (bifrost-dev#21539). So a function that hashes, signs, verifies or
decrypts a value is never reported. `checksumBody` is a real vulnerability: the
client can compute the `md5`. It pins that the engine says it can't decide.

## Why `allowed_classes => false` is reported

The option turns every object in the data into `__PHP_Incomplete_Class`, so no
class method runs. That stops object injection, the worst outcome. The client
still chooses every value, type and nesting level that the application reads
back, and the parser still reads attacker bytes. The PHP manual says not to pass
untrusted input to `unserialize` whatever the `allowed_classes` value is. A class
list also keeps the methods of the listed classes reachable.

## Relation to `php.unserialize-without-allowed-classes`

| | this rule | `unserialize-without-allowed-classes` (#503) |
| --- | --- | --- |
| Question | does request data reach the call? | does the call limit the classes? |
| Reads the options | no | yes |
| Reads the data source | yes | no |
| Fix | `json_decode`, or a signature | add `allowed_classes` |
| Activation | opt-in | opt-in |

`positive-direct` gets a finding from each rule when both are on. They are two
problems with two fixes. After `allowed_classes => false` is added, the #503
finding goes away and this one stays, as `positive-allowed-classes-false` shows.

## Validation

Bifrost `v0.16.0` (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`, archive
SHA-256 `2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`,
build identity `e9c1103f2e2af93cd645de4d832b74bd80131016`), evaluation date
`2026-12-14`, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off` and a fresh cache per run.

The bundle is the `packs/v0.23.0` native bundle
(`bifrost.public.packs-0.23.0-native.tar.gz`, SHA-256
`eaafbf773806a4ac9774debebd61ed8965f4d7a299cd174d8a6d0833d1574d73`) with
`bifrost.php-process-summaries` 0.2.0 and `bifrost.php-data-summaries` 0.1.0
added. The released `bifrost-semantic-pack` 0.15.5 (archive SHA-256
`5d14ed6bb2d35c6804817527d8ece3223d2ee282ec01244e0947e6c10837f76d`) generated
both in linux/amd64 Docker. The workspaces hold no copy of the summary packs.
Every case matches the table.

## Known limits

- The project must name its PHP version (`.php-version`, or `config.platform.php`
  or `require.php` in `composer.json`). Without it the builtin pack is not active
  and the rule is not run.
- A function with any hash, signature or decryption call on a variable is never
  reported, also when that call guards another value.
- Framework request objects and `filter_input` are not sources. Stored data is
  #22.
- `gzuncompress`, `gzinflate` and `gzdecode` have no declaration in
  `bifrost.php-builtin`, so such a path stays inconclusive.
- What the magic methods of created objects do is not followed. `unserialize` has no
  shared summary for that reason, so other taint rules stay inconclusive where
  request data reaches it. This policy models the call for itself.
