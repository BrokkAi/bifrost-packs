
# PHP request value that chooses a callback fixture

Qualifies `bifrost.security.php.request-value-chooses-callback` for
BrokkAi/bifrost-packs#522 (CWE-470). The sources are `$_GET`, `$_POST`,
`$_REQUEST` and `$_COOKIE`. The sinks are the callback arguments of
`call_user_func`, `call_user_func_array`, `array_filter`, `array_reduce`,
`usort`, `uasort`, `uksort` and `preg_replace_callback`. `array_map` and
`array_walk` are in the rule too, but don't bind yet.

Each case directory is its own workspace with `.php-version` 8.4.0 and the
policy. The declarations come from `bifrost.php-builtin` in the native bundle.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive-callback` | a method name from the request, also after `method_exists`, a function name, a `usort` comparator a `preg_replace_callback` callback, and a name next to a number argument | 6 possible (lines 6, 16, 22, 27, 34, 39), `inconclusive` |
| `near-miss` | constant callbacks | 0, `inconclusive`: what the callback does is unknown |
| `unknown-allowlist` | `in_array`, a fixed map, a fixed name prefix | 0, `inconclusive`: each of the 3 calls is undecided |
| `unknown-array-map` | a request value as the `array_map` callback | 0, `inconclusive`: the call doesn't bind (bifrost-dev#21618) |
| `unknown-variable-call` | `$name()` | 0, `inconclusive`: the engine marks the call as unresolved |
| `unknown-file-scope` | the call at file scope | 0, `inconclusive`: the engine doesn't analyze PHP file-scope code (bifrost-dev#21540) |

## Why findings are possible and never definite

PHP calls the callback, so the other arguments can go anywhere. A summary of
`call_user_func` would tell the engine that the call is fully known. On 0.16.0
that hides a flow through the callback, even when the summary declares an unknown
call
(bifrost-dev#21624). So these functions have no summary, every finding is
`possible`, and every run that meets such a call is inconclusive.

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

- The project must name its PHP version, as in
  `php-request-value-to-unserialize`. Without it the rule is not run.
- A function with any check that looks like a fixed list is never reported, also
  when the check is wrong or guards another value (bifrost-dev#21539).
  `method_exists`, `function_exists` and `is_callable` don't count as a check.
- A fixed prefix before the value is undecided. It limits the client to functions
  with that prefix, which may still be too many.
- `$name()`, `$object->$method()`, `new $class()`, `array_map` and `array_walk`
  are never reported.
- Framework request objects and `filter_input` are not sources.
