
# PHP request value to shell command fixture

Qualifies `bifrost.security.php.request-input-to-shell-command` for
BrokkAi/bifrost-packs#513 (CWE-78). The sources are `$_GET`, `$_POST`,
`$_REQUEST`, `$_COOKIE` and the `$_SERVER` elements that hold request text. The
sinks are the command arguments of `exec`, `system`, `shell_exec`, `passthru` and
`popen`. `proc_open` has its own rule and fixture.

Each case directory is its own workspace with `.php-version` 8.4.0 and the
policy. `bifrost.php-process-summaries` (`semantic-packs/php/process/`) comes
from the native bundle.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive-command` | a value joined to the command, interpolated after `trim`, a request header, a whole command in `popen`, a call behind a dispatch on `$_POST['action']`, a helper that runs its argument, and uncast values next to a cast one | 8 definite (lines 4, 11, 16, 21, 27, 40, 45, 52), `inconclusive`: a command in a variable is also undecided |
| `positive-escapeshellcmd` | `escapeshellcmd` around a `find` command | 1 definite (line 5), `inconclusive`: a command made by a call is also undecided |
| `near-miss` | constant commands, and a request value that only picks one of two | 0, `proven_by_summary` |
| `unknown-escapeshellarg` | a quoted value joined to the command, the same through a variable, and a quoted value as the whole command | 0, `inconclusive`: each of the 3 calls is undecided |
| `unknown-allowlist` | `in_array`, `match`, a fixed map and comparisons with a constant | 0, `inconclusive`: each of the 5 calls is undecided |
| `unknown-number` | an `(int)` cast in the call and before it, `FILTER_VALIDATE_IP` | 0, `inconclusive`: each of the 3 calls is undecided |
| `possible-output-argument` | `exec` with an `$output` argument: a constant command, and a request value in the command whose output is run as a second command | 1 possible (line 12), `inconclusive`: both `exec` calls have no summary, and the second command is undecided |
| `unknown-backtick` | a request value in a backtick command | 0, `inconclusive`: backticks can't be a sink yet (bifrost-dev#21619) |
| `unknown-file-scope` | the call at file scope | 0, `inconclusive`: the engine doesn't analyze PHP file-scope code (bifrost-dev#21540) |

The `unknown-` cases mix safe code and real vulnerabilities, such as
`unknown-backtick` and `anyProgram`. They pin that the engine says it can't decide
them. `unknown-escapeshellarg` has the recommended fix. It can't be
`complete`: `escapeshellarg` has no summary, because quoting a whole command still
lets the client choose the program, and the engine doesn't follow a call result
joined to a string (bifrost-dev#12563).

`escapeshellcmd` escapes shell operators but not spaces, so a client can still add
options to the program. That is why it is reported.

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
  `php-request-value-to-unserialize`. Without it the sinks don't resolve and the
  run is inconclusive.
- A function with any check that looks like a fixed list is never reported, also
  when the check is wrong or guards another value (bifrost-dev#21539). A direct
  comparison of a request element, such as `$_POST['action'] === 'list'`, doesn't
  count as a check.
- A command in a variable, property, array element or call result always leaves
  the run inconclusive, also when it is safe. Most real projects build commands
  that way.
- `exec` with an `$output` or `$result_code` argument has no summary, because a
  summary can't describe a value written to an argument (bifrost-dev#19233). A
  finding there is possible and the run is inconclusive, also for a constant
  command.
- `pcntl_exec`, the options of `mail`, text written to a `popen` or `proc_open`
  pipe, framework request objects and `filter_input` are not covered.
