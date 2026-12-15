# PHP request value that chooses a file path fixture

Qualifies `bifrost.security.php.request-value-to-file-path` for
BrokkAi/bifrost-packs#514 (CWE-22, CWE-73). The sources are `$_GET`, `$_POST`,
`$_REQUEST`, `$_COOKIE` and the client-chosen `name` or `full_path` of an
uploaded file. The sinks are the paths of `readfile`, `file`,
`file_put_contents`, `unlink`, `copy`, `rename` and `move_uploaded_file`. The
result of `basename` is not followed. The motivating case is
[`WWBN/AVideo@941decd6d1`](https://github.com/WWBN/AVideo/commit/941decd6d19e2e694acb75e86317d10fbb560284),
an arbitrary file deletion through
`unlink("{$clonesDir}{$_GET['deleteDump']}")`.

Each case directory is its own workspace with `.php-version` 8.4.0 and the
policy. `bifrost.php-file-summaries` 0.1.0 (`semantic-packs/php/file/`) and the
result-use pack model the calls on the path.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive` | a request value appended to a directory for `readfile`, interpolated into `unlink` (the AVideo shape), an uploaded file's `name` as the `move_uploaded_file` destination, `trim` then `file_put_contents`, both paths of `rename`, `file`, the `copy` destination, a named `filename:` argument, a method that uses `__DIR__`, a function that also calls an unrelated `checkQuota()`, a `(string)` cast, the `full_path` of a `$_FILES` entry kept in a variable, and `(bool)` around the whole `unlink` call | 14 definite (lines 5, 11, 17, 23, 28 twice, 33, 38, 43, 50, 56, 67, 73, 78), `inconclusive`: the `__DIR__`, `trim` and `$_FILES` paths leave procedures without semantics (bifrost-dev#12563) |
| `near-miss` | `basename` of the value, an `(int)` cast, the value only as written data, `tmp_name` as the source of `move_uploaded_file`, a fixed file, a project method named `readfile`, and a `Lib\readfile` function | 0, `proven_by_summary` |
| `unknown-guard` | `realpath` with a `str_starts_with` prefix check, an `in_array` list, a `preg_match` name check, `realpath` without a check, a wrong `strpos($name, '..') === 0` check, a `match` and a `switch` on the name | 0, `inconclusive`: each guarded call is undecided |
| `unknown-inline-call` | `'/dir/' . basename($v)`, `'/dir/' . trim($v)`, a `basename` result appended to a directory, `basename` of an uploaded name kept in a variable, and a `basename` result followed by another path part (`'/srv/' . $dir . '/secret.txt'`, where `..` still climbs) | 1 definite (line 10, the `trim` form), `inconclusive`: concatenating a call result leaves each procedure without semantics (bifrost-dev#12563), so the last function is undecided, not clean |
| `unknown-upload-record` | the `tmp_name` of a `$_FILES` entry kept in a variable, copied to a fixed path | 0, `inconclusive`: reading the superglobal into a variable is a solver boundary |
| `unknown-file-scope` | the AVideo deletion at file scope | 0, `inconclusive`: the engine doesn't analyze PHP file-scope code (bifrost-dev#21540) |

With the guards taken out of the policy (no function counts as checked), every
call in `unknown-guard` is reported on 0.17.0 (lines 11, 20, 29, 34, 43, 53 and
61), so its zeros come from the guards and not from a lost flow. `realpathOnly`
and `wrongCheck` are real vulnerabilities that the rule withholds.

## Validation

Released Bifrost `v0.16.0` (`bifrost-v0.16.0-aarch64-apple-darwin.tar.gz`,
archive SHA-256
`2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`, build
identity `e9c1103f2e2af93cd645de4d832b74bd80131016`) and `v0.17.0`
(`bifrost-v0.17.0-aarch64-apple-darwin.tar.gz`, archive SHA-256
`ff8f470554836518ba0409448d637df3d30587c5704cad30ba7ec1e99eca89b1`), evaluation
date `2026-12-15`, `BIFROST_WORKSPACE_SEMANTIC_MODELS=on`,
`BIFROST_SEMANTIC_PACK_DOWNLOAD=off` and a fresh cache per run. The bundle is
the native bundle that CI's `Generate native packs` run built from `main` at
`9db66b39` (#710), which has `bifrost.php-builtin` 2026.12.15 and the result-use
pack 1.1.0. `bifrost.php-file-summaries` 0.1.0 and
`bifrost.php-network-summaries` 0.3.0 were workspace copies of the authored
models, because no native build of them exists yet. Every case matches the
table on both releases.

Without the two workspace copies, `positive` reports the same 14 lines, 7 of
them possible (5, 17, 33, 38, 56, 67, 73), `near-miss` is inconclusive with none, and the
`unknown-` cases keep their results.

## Real projects

On Bifrost 0.17.0 with the same bundle and packs:

- [`WWBN/AVideo`](https://github.com/WWBN/AVideo) before
  [`941decd6d1`](https://github.com/WWBN/AVideo/commit/941decd6d19e2e694acb75e86317d10fbb560284),
  a subset of 157 PHP files with `plugin/CloneSite`: 0 findings, inconclusive,
  149 s of CPU. The vulnerable `unlink` is in a file-scope script
  (bifrost-dev#21540), the same shape as `unknown-file-scope`.
- [`TheEssem/halcyon@856d6531`](https://github.com/TheEssem/halcyon) (83 PHP
  files): 0 findings, inconclusive, 12 s of CPU.

## Known limits

- A function with any check that looks like a fixed list, a pattern or a path
  check is never reported, also when the check is wrong or guards another value
  (`wrongCheck` in `unknown-guard`). A call whose name has `check` counts only
  when a path word follows (`checkPath`, `check_file`), so `checkQuota()` is no
  guard.
- A request value compared with one fixed string (`$f !== 'report.pdf'`) is still
  reported.
- A checked value that a guarded function passes to a helper which does the file
  call is lost, not undecided: the helper's call has no guard, and the value
  carries the checked label, which no sink accepts. The released
  `request-url-to-stream-open` guard has the same limit.
- The engine doesn't tell the keys of a `$_FILES` entry in a variable apart, so
  that entry is a source only for the `move_uploaded_file` destination: its name
  in the `copy`, `rename` or `file_put_contents` path is missed.
- A path that concatenates a call result, or a `$_FILES` element, leaves the run
  inconclusive (bifrost-dev#12563).
- `fopen` and `file_get_contents` are not sinks here, because
  `bifrost.security.php.request-url-to-stream-open` already reports a request
  value in their path. `include`, `require`, directory functions, `SplFileObject`,
  framework storage helpers and framework request objects are not covered.
