# PHP request value that chooses an include path fixture

Qualifies `bifrost.security.php.request-value-to-include-path` for
BrokkAi/bifrost-packs#505 (CWE-98, CWE-22). The sources are `$_GET`, `$_POST`,
`$_REQUEST` and `$_COOKIE`. The sink is the path of `include`, `include_once`,
`require` or `require_once`. These are language constructs, not calls, so the
sinks are values inside the include operand, not an argument: a variable or
request read, unless it sits in a comparison, an `(int)`, `(float)` or `(bool)`
cast, inside a lookup in another array (a fixed map), or a call other than a
string function that keeps the value (`trim`, `sprintf`, `str_replace`, ...); a
lookup in an array variable, which may hold request values; and the result of the outermost other call, such as a project helper,
unless it is `basename`, `intval`, a hash, `isset` or a file check. `basename`
is a sanitizer.

Each case directory is its own workspace with `.php-version` 8.4.0 and the
policy. The rule needs no semantic pack beyond `bifrost.php-builtin`, which
declares `basename`.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive` | a request value in `include __DIR__ . '/pages/' . $v . '.php'`, in `include_once` (the librenms `ajax_form.php` shape), through a variable in an interpolated `require`, after `trim` into `require_once`, as the whole operand, in a method, inside `trim` in the operand, through a project helper that returns its argument, before `??`, as the non-default branch of a ternary, as the host of a remote include whose path has a `?` query, as an element of a list, and through a copy of `$_GET` | 13 definite (lines 5, 10, 16, 22, 27, 35, 41, 51, 56, 61, 66, 72, 78), `inconclusive`: the engine doesn't prove the semantics of a function with an `include` |
| `near-miss` | `basename` of the value, an `(int)` cast, a fixed file, a request value that is only echoed next to a fixed include, `$this->layout`, a request value that chooses between fixed files in a ternary through `isset` or a comparison, a project helper that maps the value to a fixed file, the value as the key of a literal map and of a map in a variable, and `(int) trim(...)` | 0, `inconclusive` for the same reason and `capability_incomplete`: the engine doesn't support a lookup with a variable key (`index_memory`) in `pageMap` |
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
- A request value that is only the condition of a ternary between fixed files
  (`include $_GET['dark'] ? 'dark.php' : 'light.php'`) is reported. A comparison
  or `isset` in the condition is not.
- A value used only as the key into an array (`$pages[$page]`) is not a sink.
  The lookup is, so the case stays honest when the array holds request values:
  with a constant key it is reported, and with a variable key the run is
  incomplete (`index_memory`).
- `sprintf('%d.php', $_GET['id'])` is reported, although `%d` makes the value a
  number.
- A request read inside a builtin outside the string-function list, such as
  `pathinfo`, is not reported in the operand. A value that reaches the operand
  through a variable set from a call without a summary leaves the run
  inconclusive (bifrost-dev#12563).
- Not covered: code outside functions (bifrost-dev#21540), framework routers,
  view loaders and handler parameters (the opennetadmin xajax case), and
  `$_SERVER` values.
