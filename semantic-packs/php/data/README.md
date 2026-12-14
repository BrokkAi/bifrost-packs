# PHP data summaries

`bifrost.php-data-summaries` 0.1.0 holds reviewed procedure summaries for PHP
builtins that decode a string. The declarations come from
the `bifrost.php-builtin` native pack, which has no summaries. The
`request-value-to-unserialize` security policy reads it
(BrokkAi/bifrost-packs#502).

The pack is native: job `php-data-summaries`, spec
`semantic-packs/php/php-data-summaries.spec.json`.

## Reviewed claims

The claims follow the PHP manual page of each function. Each one returns a value
made from its first argument, so the first argument flows to the result. The
options don't.

| Function | Arguments |
| --- | --- |
| `base64_decode` | 1, 2 |
| `urldecode`, `rawurldecode`, `stripslashes`, `hex2bin` | 1 |
| `json_decode` | 1 to 4 |

None of them can reach the network.

## Not covered

- `unserialize` has no summary on purpose. It can pass the data to `__wakeup`,
  `__unserialize` and `__destruct` methods of the project. A complete summary would
  let a taint run end clean although such a method runs a command. The
  `request-value-to-unserialize` policy models the call for itself only.
- `gzuncompress`, `gzinflate` and `gzdecode` have no declaration in
  `bifrost.php-builtin`. A call leaves a taint run inconclusive.
- The call forms with more arguments than listed are invalid PHP.

The pack has the repository's `Apache-2.0` model license and sets
`safety.review_required: false`.
