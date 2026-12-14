# PHP process summaries

`bifrost.php-process-summaries` 0.2.0 holds reviewed procedure summaries for the
PHP builtins that start a command, and for `escapeshellcmd`. The
declarations come from the `bifrost.php-builtin` native pack, which has no
summaries. Two security policies read it:

- `request-input-to-proc-open-command` (BrokkAi/bifrost-packs#311)
- `request-input-to-shell-command` (BrokkAi/bifrost-packs#513)

The pack is native: job `php-process-summaries`, spec
`semantic-packs/php/php-process-summaries.spec.json`. 0.1.0 covered `proc_open`
only and was source-only, so released packs up to `packs/v0.23.0` don't have it.

## Reviewed claims

The claims follow the PHP manual page of each function.

| Function | Arguments | Value flow | Network effect |
| --- | --- | --- | --- |
| `proc_open` | 3 to 6 | none | possible |
| `shell_exec` | 1 | command to result | possible |
| `exec` | 1 | command to result | possible |
| `system` | 1, 2 | command to result | possible |
| `passthru` | 1, 2 | none | possible |
| `popen` | 2 | command to the returned handle | possible |
| `escapeshellcmd` | 1 | argument to result | none |

- **Command argument.** It escapes to the `php.proc-open.command` or
  `php.shell.command` event: the function starts that command. A string runs
  through the system shell. A `proc_open` array runs the program directly.
- **Command to result.** A command usually prints text that depends on its
  arguments (`cat`, `echo`, `grep`), so the output keeps the command's labels.
- **Network effect.** The child process can use the network (`curl`, `scp`).
  Without a declared effect,
  `bifrost.effects.php.selected-boundary-no-network-io` would complete with no
  finding on `shell_exec('curl ...')`, where it was inconclusive before this pack
  was native. The effect is `possible`, so
  `bifrost.performance.network-call-in-loop`, which accepts only `definite`
  effects, doesn't change. #697 holds the wider question of child processes in
  other languages.

`escapeshellarg` has no summary. Quoting a whole command still lets the client
choose the program, and a quoted element of a `proc_open` array isn't safe for a
batch file on Windows. Without a summary, a value that goes through it leaves a
taint run inconclusive, also behind a wrapper or an import alias.

## Arguments that PHP fills

`exec` with two or three arguments writes the command's output lines into
`$output`. A schema 8 summary can't describe a value written to an argument
(bifrost-dev#19233), and a complete summary without it would hide a flow that
reads `$output` later. So those two call forms have no summary: a taint finding
there is possible, and the run is inconclusive.

`$pipes` of `proc_open` gets new pipe resources, and no argument value flows into
them. `$result_code` of `system` and `passthru` gets only the exit status.
Output of a `proc_open` or `popen` process reaches PHP through a read call such as
`fread`, and that call's own model decides whether its result is tainted.

The pack has the repository's `Apache-2.0` model license and sets
`safety.review_required: false`.
