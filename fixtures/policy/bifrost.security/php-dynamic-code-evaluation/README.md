# PHP dynamic code evaluation fixture

Qualifies `bifrost.security.php.dynamic-code-evaluation` for
BrokkAi/bifrost-packs#506 (CWE-95). The rule reports `eval` and the global
`create_function` when the code is not a constant string. `create_function` was
removed in PHP 8.0; it evaluates both its parameter list and its body, so the
rule checks both arguments.

This is a separate rule and not a PHP part of
`bifrost.correctness.dynamic-evaluation`. That rule also reports constant code,
and an undecided PHP call would make its JavaScript and Python results
inconclusive.

Each case directory is its own workspace with the policy. There is no
`.php-version` file and no semantic model, because the rule needs neither.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive` | `eval` of a variable, a concatenation, `"$x"` and `"{$x['k']}"` interpolation, also after a literal `$`, an interpolated heredoc, a property with `@`, a file's content, a conditional, and at file scope; `create_function` with a dynamic body, parameter list, interpolated body, named `code:`, or `...` inside a string or an inner call, at file scope, and in a closure that uses `$this` | 18 definite (`Expression.php` 11, 16, 21, 26, 31, 38, 43, 48, 53; `legacy.php` 3, 5, 9, 14, 19, 24, 29, 34, 44), `complete` |
| `near-miss` | constant strings, also joined, in parentheses, with escaped `\$` and literal dollar signs (`$6`, `$$`), with `PHP_EOL`, with numbers; a nowdoc; a heredoc without interpolation; methods named `eval` and `create_function`; callables in `$eval` and `$create_function`; constant `create_function` code, at file scope too | 0, `complete` |
| `unknown-code` | a class constant, also joined to a string; a nowdoc joined to a string; a named constant; unpacked arguments, also after a first argument; `Create_Function`; `EVAL`; a named constant at file scope, also joined to a number | 0, `inconclusive`: a gap on each of the 10 calls (`app.php` 11, 16, 21, 29, 34, 39, 44, 49, 52, 53) |
| `unknown-same-name` | a `create_function` polyfill and calls to it | 2 findings that may be wrong (`polyfill.php` 12, 15), `inconclusive`: a gap on the declaration (line 4) |

`unknown-same-name` pins a limit: the rule can't tell a polyfill from the
builtin, so it reports the calls and says the run is inconclusive. See
[`php-unserialize-without-allowed-classes`](../php-unserialize-without-allowed-classes/README.md#cases)
for why the exact forms are not used. `eval` is a reserved word and has no such
limit.

## Validation

Same engine, bundle and settings as
[`php-unserialize-without-allowed-classes`](../php-unserialize-without-allowed-classes/README.md#validation).
Every case matches the table. `positive` gives the same result without any
semantic pack, and a workspace with only JavaScript is `complete` with 0.

Real projects, compared with a list of calls from PHP's own tokenizer. None of
them calls `create_function`:

| Project | `eval` calls | Reported (outside tests) | Undecided | Run |
| --- | --- | --- | --- | --- |
| mantisbt `88b9731` | 3 | 3 (1) | 0 | `complete` |
| WordPress `e9b95eb` | 0 | 0 (0) | 0 | `inconclusive`: `formatting.php` is over the size budget |
| laravel/framework `c3c65df` | 18 | 14 (1) | 0 | `complete` |
| symfony `4adfb2f4` | 176 | 141 (6) | 0 | `inconclusive`: one file refused for an overlong line and one only partly parsed |

Each remaining call has constant code. No call was missed and no finding was
wrong. The rule runs by default, because outside tests it reports 8 calls in the
four projects and each one does run generated code.

## Known limits

- `PHP_EOL` is taken as the builtin, also where a namespace defines a constant
  with that name.
- A local variable that only ever holds constant code is reported.
- When a file mixes undecided spellings such as `EVAL` with other undecided
  calls, the engine can also list a gap on decided calls in that file. Findings
  are not affected.
- `Eval`, `EVAL`, `Create_Function`, `Create_function`, `create_Function` and
  `CREATE_FUNCTION` are undecided. Any other mixed-case spelling is silent. None
  of the 197 `eval` calls in the four projects uses one.
- `'create_function'` as a callback string, `include` of a generated file,
  `assert` with a string and `preg_replace` with the `e` modifier are not
  covered.
