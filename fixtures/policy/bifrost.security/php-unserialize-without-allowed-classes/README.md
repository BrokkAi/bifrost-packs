# PHP unserialize without allowed_classes fixture

Qualifies `bifrost.security.php.unserialize-without-allowed-classes` for
BrokkAi/bifrost-packs#503 (CWE-502). The rule reports a call to the global
`unserialize` that allows objects of every class: no options argument, or a
literal options array that leaves `allowed_classes` out or sets it to `true`. It
is a hardening check. It does not look at where the data comes from.

Each case directory is its own workspace with the policy. There is no
`.php-version` file and no semantic model, because the rule needs neither.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive` | in a namespaced class: plain, `\unserialize`, named `data:`, with `@`, in an arrow function, `allowed_classes` true in short, long and named arrays, `[]`, `max_depth` only, in a closure that uses `$this`. At file scope: plain, in an `if`, in a `<?= ?>` template, and in a namespaced script with `use function unserialize` | 16 definite (`Cache.php` 13, 18, 23, 28, 33, 38, 43, 48, 53, 58, 64; `legacy.php` 3, 6, 11, 14; `namespaced-script.php` 7), `complete` |
| `near-miss` | `allowed_classes` false or a class list, in short, long, named and multi-line arrays, at file scope too; methods and static methods named `unserialize`; a callable in `$unserialize`; the name in a string | 0, `complete` |
| `unknown-options` | options in a variable or constant, a class list in a variable, an array with `...$extra`, a misspelled key, a comment inside the array, an unpacked argument, also after a comment, `UnSerialize`, `unserialize(...)` as a callable, variable options at file scope | 0, `inconclusive`: a gap on each of the 11 calls (`app.php` 7, 12, 17, 22, 27, 32, 37, 42, 47, 52, 55) |
| `unknown-same-name` | a function `App\Support\unserialize`, an import of it, and an alias `native_unserialize` of the builtin | 3 findings that are wrong (`functions.php` 12, `imports.php` 10, `script.php` 7), `inconclusive`: gaps on the declaration (`functions.php` 5) and both imports (`imports.php` 5, 6) |

`unknown-same-name` pins a limit, not wanted behavior. The rule can't tell the
project's own function from the builtin, so it reports the calls and says the run
is inconclusive. The exact forms lose real findings on 0.16.0: `dispatch-targets`
returns no row in a file with a closure that uses `$this` (bifrost-dev#21606) and
none at file scope (bifrost-dev#21540), and an anti-join on the declarations is
withheld whole when one file is too large to read or only partly parsed. A first
draft with `dispatch-targets` reported 46 of the 110 unprotected calls in
laravel/framework. The call through the alias is not reported; the gap on the
import stands for it.

## Validation

Released Bifrost 0.16.0 (`bifrost-v0.16.0-aarch64-apple-darwin`, archive SHA-256
`2324cf6d8a5c1b0967d8c3c0cfc53b82185ce0493df541a0017c14c621061412`, build identity
`e9c1103f2e2af93cd645de4d832b74bd80131016`) with `--no-builtin-policies
--no-incremental` and the native bundle of `packs/v0.23.0`. Every case matches the
table. `positive` gives the same result without any semantic pack.

Real projects, compared with a list of calls from PHP's own tokenizer:

| Project | Calls to the global function | Reported (outside tests) | Undecided | Run |
| --- | --- | --- | --- | --- |
| mantisbt `88b9731` | 3 | 0 (0) | 1 | `inconclusive` |
| WordPress `e9b95eb` | 13 | 13 (13) | 0 | `inconclusive`: `formatting.php` is over the size budget |
| laravel/framework `c3c65df` | 123 | 110 (31) | 6 | `inconclusive` |
| symfony `4adfb2f4` | 277 | 248 (21) | 1 | `inconclusive`: also one file refused for an overlong line and one only partly parsed |

Each remaining call passes `false` or a class list. No call was missed and no
finding was wrong. The rule is opt-in because most of these calls read data the
application wrote itself, and it has no evidence about the source.

## Known limits

- Spellings other than `unserialize`, `Unserialize`, `UnSerialize`,
  `unSerialize` and `UNSERIALIZE` are silent, in calls and in declarations. None
  of the 416 calls in the four projects uses one. The engine can only use its name index for exact
  names; a case-insensitive pattern ran out of budget on laravel/framework and
  lost findings there.
- The name as a callback string, such as `array_map('unserialize', $rows)`, is
  silent. So are wrappers such as `maybe_unserialize` and other functions that
  unserialize data.
- Option arrays are read as source text, because PHP array literals have no
  keyed elements in the engine yet (bifrost-dev#21012). Unexpected forms stay
  undecided.
- A class list is accepted as it is. The rule doesn't check whether a listed
  class is dangerous.
