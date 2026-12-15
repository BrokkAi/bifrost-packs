# PHP request value that chooses an include path fixture

Qualifies `bifrost.security.php.request-value-to-include-path` for
BrokkAi/bifrost-packs#505 (CWE-98, CWE-22). The sources are `$_GET`, `$_POST`,
`$_REQUEST` and `$_COOKIE`. The sink is the path of `include`, `include_once`,
`require` or `require_once`. These are language constructs, not calls, so the
rule takes as the sink a variable or request read inside the include operand,
not an argument. A variable inside `basename`, `intval` or a hash, or inside an
`(int)`, `(float)` or `(bool)` cast, is not a sink, and `basename` is a
sanitizer.

Each case directory is its own workspace with `.php-version` 8.4.0 and the
policy. The rule needs no semantic pack beyond `bifrost.php-builtin`, which
declares `basename`.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive` | a request value in `include __DIR__ . '/pages/' . $v . '.php'`, in `include_once` (the librenms `ajax_form.php` shape), through a variable in an interpolated `require`, after `trim` into `require_once`, as the whole operand, in a method, and inside `trim` in the operand | 7 definite (lines 5, 10, 16, 22, 27, 35, 41), `inconclusive`: the engine doesn't prove the semantics of a function with an `include` |
| `near-miss` | `basename` of the value, an `(int)` cast, a fixed file, a request value that is only echoed next to a fixed include, and `$this->layout` | 0, `inconclusive` for the same reason |
| `unknown-guard` | an `in_array` allow-list, a `preg_match` name check (the librenms guard), and a `match` over fixed paths | 0, `inconclusive`: each guarded function is undecided |
| `unknown-file-scope` | the include at file scope | 0, `inconclusive`: the engine doesn't analyze PHP file-scope code (bifrost-dev#21540) |

With the guards taken out of the policy, `unknown-guard` reports the `in_array`
function (line 9, definite) and the `preg_match` function (line 18, possible),
so its zeros come from the guards. The `match` case is clean either way, because
only fixed paths reach the include.

## Validation

Released Bifrost `v0.16.0` (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`,
archive SHA-256
`2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`, build
identity `e9c1103f2e2af93cd645de4d832b74bd80131016`) and `v0.17.0`
(`bifrost-v0.17.0-aarch64-apple-darwin.tar.gz`, archive SHA-256
`ff8f470554836518ba0409448d637df3d30587c5704cad30ba7ec1e99eca89b1`), evaluation
date `2026-12-15`, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off` and a fresh cache per run, with the native
bundle that CI's `Generate native packs` run built from `main` at `9db66b39`.
Every case matches the table on both releases.

A taint sink on the whole `(include)` node binds nothing on either release, and
the run then reports zero findings vacuously. That is why the sink is the
variable inside the operand.

## Known limits

- A function with any check that looks like a fixed list, a pattern or a path
  check, or with a `switch` or `match`, is never reported, also when the check
  is wrong. A checked value that such a function passes to a helper is lost,
  not undecided.
- `basename` is a sanitizer, although the client still chooses which file of
  that one directory runs.
- A request read inside any call in the operand is reported, except inside
  `basename`, `intval`, `floatval`, `boolval`, a hash, `count` or `strlen`. A
  value that reaches the operand through a variable set from a call without a
  summary leaves the run inconclusive (bifrost-dev#12563).
- Not covered: code outside functions (bifrost-dev#21540), framework routers,
  view loaders and handler parameters (the opennetadmin xajax case), and
  `$_SERVER` values.
