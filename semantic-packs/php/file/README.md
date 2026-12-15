# PHP file summaries

`bifrost.php-file-summaries` 0.1.0 holds reviewed procedure summaries for the PHP
builtins on the path from a request value to a file that PHP opens, writes,
moves or deletes. The `request-value-to-file-path` security policy reads it
(BrokkAi/bifrost-packs#514). The declarations come from the `bifrost.php-builtin`
native pack, which has no summaries.

The pack is native: job `php-file-summaries`, spec
`semantic-packs/php/php-file-summaries.spec.json`.

## Reviewed claims

The claims follow the PHP manual page of each function. Each supported argument
count has its own summary.

| Function | Arguments | Transfer | Network |
| --- | --- | --- | --- |
| `basename` | 1, 2 | path to the result | no |
| `realpath` | 1 | path to the result | no |
| `readfile` | 1 to 3 | none | possible |
| `file` | 1 to 3 | file name to the result | possible |
| `copy` | 2, 3 | none | possible |
| `move_uploaded_file` | 2 | none | no |

- `basename` returns the last element of its path, and `realpath` the resolved
  path, so both return a value made from the argument. A policy decides that a
  `basename` result can't leave the directory; the summary doesn't.
- `file` returns the lines of the file. They carry the file name, because
  whoever chooses the file chooses its content. `bifrost.php-xml-summaries`
  models `file_get_contents` and `bifrost.php-network-summaries` models `fopen`
  the same way.
- `readfile` writes the file to the output and returns a byte count, and `copy`
  returns a boolean, so neither result carries the path.
- `readfile`, `file` and `copy` accept stream wrappers such as `http://`, so
  their summaries declare a `possible` `bifrost.network_io` effect, like `fopen`.
  `move_uploaded_file` takes only a local upload and a local destination.

## Not covered

- `unlink`, `rename` and `file_put_contents` are modeled by the result-use pack
  (`bifrost.php.result-use-obligations`), and `fopen` and `file_get_contents`
  by the packs above, so this pack does not repeat them.
- `dirname`, `pathinfo`, `glob`, `scandir` and the directory functions have no
  summary. A call leaves a taint run inconclusive.
- The call forms with more arguments than listed are invalid PHP.

The pack has the repository's `Apache-2.0` model license and sets
`safety.review_required: false`.
