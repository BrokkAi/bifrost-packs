# PHP single-pass traversal removal fixture

Qualifies `bifrost.security.php.single-pass-traversal-removal` for
BrokkAi/bifrost-packs#523 (CWE-22, CWE-184). The rule reports a `str_replace`,
`str_ireplace` or `preg_replace` that removes `../` or `..\` from a text once. The
functions don't look at their own result, so `....//` becomes `../`.

Each case directory is its own workspace with the policy. There is no
`.php-version` file and no semantic model, because the rule needs neither.

## Which removals can be bypassed

Checked with PHP 8.5.9 by running each removal on every short text of dots, slashes
and the other characters in its pattern.

| Can leave `../` (reported) | Can't leave `../` (near miss) |
| --- | --- |
| `'../'`, `'..\'`, `'/../'`, `'/..'`, `'../../'` | `'..'` |
| `['../', '..\']`, `['../', './']` | an array with `'.'`, with both `'/'` and `'\\'`, or with `'..'` followed only by texts that start or end with a dot |
| `/\.\.\//`, `#(\.\./)+#`, `~\.\.[/\\]~` | `/\.{2,}\//`, `/\.\.+/`, `/\.\.\/?/` |

`basename` around the call is safe too. It leaves no slash, and #523 lists a plain
`basename($_GET['file'])` as safe.
It can return `..`, but the plain input `..` does that too, and so would a filter
that repeats until stable. The single pass gives an attacker nothing more there.

The issue text expects a `+` in the pattern to help. It doesn't: `(\.\./)+` also
turns `....//` into `../`. An array that removes `'..'` and then `'*'` can build `..`
again from `.*./`, so it is undecided. So is an array with `'/'` but not `'\\'`: on
Windows, `['../', '..', '/']` turns `././\secret` into `..\secret`.

## Cases

| Case | Code | Expected |
| --- | --- | --- |
| `positive` | the three functions with literals, literal arrays, an empty replacement array, `'..' . DIRECTORY_SEPARATOR`, all or some arguments named, four patterns, and, at file scope, `basename` around only a part of the path; in `foreach`, in an arrow function and in a `while` loop over rows, which don't repeat the removal; at file scope and in a `<?= ?>` template | 20 definite (`Files.php` 11, 17, 18, 23, 24, 29, 34, 39, 44, 45, 46, 47, 53, 55, 61, 67, 68; `template.php` 2, 5, 6), `complete` |
| `near-miss` | the safe removals above, a comparison of the result, `basename` around the call or its subject, other texts such as `'../images/'` and `'...'`, the replacement `'/assets/'`, `str_replace($root, '', $path)`, a method named `str_replace` | 0, `complete` |
| `unknown-guard` | the same function also calls `realpath` or `basename`, or searches for `..`; a `do`, `while` or `for` loop that repeats until the text or its length stops changing, or while the text has `..`; a loop on the replacement count; `while (true)`; a loop that compares two other variables | 0, `inconclusive`: 13 gaps, on the function (`Files.php` 9, 15, 22, 28, 56) or the loop (40, 47, 58, 61, 71, 80, 89, 98) |
| `unknown-pattern` | a pattern in `$search`, `$pattern` or the constant `FORBIDDEN`, or any variable on a `$_GET` value; a variable inside the array; `'*'` after `'..'`; an anchored pattern; a safe pattern with a limit of 1 or `null`, which PHP reads as 0; a literal array of `preg_replace` patterns; `'/'` removed but not `'\'`, with `'../'`, `'..\'` or `'\..'`; a computed pattern, an array or an unreported `preg_replace` pattern in a call with named arguments; `Str_Replace` | 0, `inconclusive`: a gap on each of the 20 calls (`app.php` 7 to 12, 17, 22, 23, 28, 33, 38, 39, 44 to 47, 52, 53, 58) |
| `unknown-same-name` | a function `App\Support\str_replace` that repeats until the text is stable | 1 finding that is wrong (`functions.php` 15), `inconclusive`: a gap on the declaration (5) |

`notConfined` and `otherLoop` in `unknown-guard` show why these are undecided and not
safe: the `realpath` call checks another value, and the loop compares two unrelated
variables. The `until…` loops are correct, and the rule doesn't report them.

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
| Dolibarr `c74827d4` | 5,187 | 1, in vendored PhpSpreadsheet, `Writer/Xls/Worksheet.php` 1127 | 10 |
| symfony `4adfb2f4` | 1,400 | 0 | 0 |
| WordPress `e9b95eb` | 1,165 | 0 | 3 |
| Matomo `7469167` | 564 | 0 | 0 |
| laravel/framework `c3c65df` | 358 | 0 | 0 |
| OpenCart `68eab19` | 323 | 0 | 0 |
| mantisbt `88b9731` | 86 | 0 | 0 |

"Undecided" counts calls with a gap. Dolibarr was run without the font tables of
its vendored TCPDF, because those 31 oversized files fill the report's list of gaps.

The one finding is not a path guard: it removes the `..\` parts of a directory name
after counting them. Dolibarr's own filter repeats a removal of `'../'` until the text
stops changing (`functions.lib.php` 1533 and 1553). It is undecided, not reported. None of the
other calls removes a literal `../` with an empty replacement. One finding in 9,083
calls is quiet, so the rule runs by default.

These projects have no vulnerable filter, so the rule also ran on the first 40 files
that a GitHub code search found for `str_replace('../', ''` in PHP on 2026-12-14. It
reports 38 of them, most often a `$_GET['file']` or `$filename` that is cleaned
before a file is opened. In the other two the call is undecided, because the function
also confines the path, or commented out.

An earlier draft also marked every computed pattern on a path-like value as undecided.
That gave 55 gaps in WordPress, laravel/framework, mantisbt and Matomo, and nearly all
of them only shorten a path (`str_replace(ABSPATH, '', $file)`). The rule now marks a
computed pattern only when its name looks like a filter, or when the subject is a
request value.

## Known limits

- Comments inside a call aren't parsed. `str_replace /* … */ (…)` is silent,
  and a comment next to a key, `=>` or an argument can hide what the rule looks for
  there, so the result can be wrong either way.
- A loop that repeats the removal until the text stops changing is correct, but
  undecided. The query language can't compare names between two places, so the rule
  can't prove that the loop's test uses the cleaned text.
- The rule doesn't check where the text comes from or whether it becomes a path.
- A replacement with `'/'` is silent, although `'../'` to `'/'` can also be bypassed.
- A computed pattern with another name, such as `$prefix`, is silent. So are `strtr`,
  `mb_ereg_replace`, `preg_replace_callback` and encoded forms such as `%2e%2e/`.
- A check in another function or at file scope isn't seen, so the removal there is
  still reported. So is a removal in a function that calls itself until the text is
  stable.
- An imported function with the same name is reported without a gap when its
  declaration is not in the workspace. `Safe\preg_replace` behaves like the builtin.
